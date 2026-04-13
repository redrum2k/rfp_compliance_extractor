import re

# Ordered list: more specific patterns first
SECTION_PATTERNS = [
    (re.compile(r"\bsection\s+l\b", re.IGNORECASE), "Section L"),
    (re.compile(r"\bsection\s+m\b", re.IGNORECASE), "Section M"),
    (re.compile(r"\bsection\s+c\b", re.IGNORECASE), "Section C"),
    (re.compile(r"\bsection\s+h\b", re.IGNORECASE), "Section H"),
    (re.compile(r"\bsection\s+j\b", re.IGNORECASE), "Section J"),
    (re.compile(r"\bstatement\s+of\s+work\b|\bSOW\b", re.IGNORECASE), "SOW"),
    (re.compile(r"\bperformance\s+work\s+statement\b|\bPWS\b", re.IGNORECASE), "PWS"),
    (re.compile(r"\bevaluation\s+(criteria|factors)\b", re.IGNORECASE), "Evaluation Criteria"),
    (re.compile(r"\bpast\s+performance\b", re.IGNORECASE), "Past Performance"),
    (re.compile(r"\bprice\b|\bpricing\b|\bcost\b", re.IGNORECASE), "Pricing"),
]


def infer_section(page_text: str) -> str:
    """Return the first matching section label for a page's text, or 'Unknown'."""
    for pattern, label in SECTION_PATTERNS:
        if pattern.search(page_text):
            return label
    return "Unknown"


def label_pages(pages: list[dict]) -> list[dict]:
    """
    Annotate each page dict with a 'section_label' key.
    Uses a carry-forward strategy: once a section is detected, it persists
    until a new section is detected.
    """
    current_label = "Unknown"
    labeled = []
    for page in pages:
        detected = infer_section(page["text"])
        if detected != "Unknown":
            current_label = detected
        labeled.append({**page, "section_label": current_label})
    return labeled
