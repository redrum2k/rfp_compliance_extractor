import json
import time
import anthropic

from src.config import ANTHROPIC_API_KEY, MODEL_NAME
from src.utils import strip_fences


_client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """You are a government RFP compliance analyst. Extract every requirement, rule, deadline, and constraint from the provided text.

Return ONLY a valid JSON array. No explanation, no markdown, no preamble. Each element must be a JSON object with these exact keys:
- requirement_text: string - the exact or paraphrased requirement
- category: string - one of: "Submission / Formatting", "Technical", "Management / Staffing", "Past Performance", "Security / Compliance", "Pricing / Contract Admin", "Evaluation Criteria", "Deliverables / Schedule", "Attachments / Certifications", "Other"
- page_number: integer - page number where the requirement appears
- evidence_snippet: string - direct quote (≤150 chars) from the source text
- priority: string - "High", "Medium", or "Low"
- confidence: float - 0.0 to 1.0 representing your extraction confidence
- response_action: string - what the offeror must do to comply
- owner: string or null - suggested responsible party (e.g. "Technical Lead", "Contracts Officer") or null

If no requirements are found in the text, return an empty array: []"""


def extract_chunk(chunk: dict, max_retries: int = 2) -> list[dict]:
    """
    Send one chunk to Claude and return a list of raw requirement dicts.
    Retries up to max_retries times on RateLimitError.
    chunk keys: section_label, start_page, end_page, text
    """
    user_content = (
        f"Section: {chunk['section_label']}\n"
        f"Pages: {chunk['start_page']}–{chunk['end_page']}\n\n"
        f"{chunk['text']}"
    )

    for attempt in range(max_retries + 1):
        try:
            message = _client.messages.create(
                model=MODEL_NAME,
                max_tokens=4096,
                temperature=0,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_content}],
            )
            raw = message.content[0].text
            cleaned = strip_fences(raw)
            parsed = json.loads(cleaned)
            if not isinstance(parsed, list):
                return []
            # Stamp section_label from chunk metadata onto each item -
            # Claude doesn't return this field, so we inject it here.
            for req in parsed:
                req["section_label"] = chunk["section_label"]
            return parsed
        except anthropic.RateLimitError:
            if attempt < max_retries:
                time.sleep(2 ** attempt)
            else:
                return []
        except (anthropic.APIError, json.JSONDecodeError, IndexError):
            return []
    return []
