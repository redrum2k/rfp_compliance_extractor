import json
import pytest
import anthropic
from unittest.mock import MagicMock, patch
from src.extractor import extract_chunk


SAMPLE_CHUNK = {
    "section_label": "Section L",
    "start_page": 1,
    "end_page": 2,
    "text": "Offerors shall submit proposals in 12-point Times New Roman font with 1-inch margins.",
}

VALID_API_RESPONSE = json.dumps([
    {
        "requirement_text": "Submit proposals in 12-point Times New Roman font",
        "category": "Submission / Formatting",
        "page_number": 1,
        "evidence_snippet": "Offerors shall submit proposals in 12-point Times New Roman font",
        "priority": "High",
        "confidence": 0.95,
        "response_action": "Use 12-point Times New Roman font throughout the proposal",
        "owner": "Proposal Manager",
    }
])


def _mock_client(response_text: str):
    """Return a patched Anthropic client that yields response_text."""
    mock_message = MagicMock()
    mock_message.content = [MagicMock(text=response_text)]
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_message
    return mock_client


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------

class TestExtractChunkSuccess:
    def test_returns_list_of_dicts(self):
        with patch("src.extractor._client", _mock_client(VALID_API_RESPONSE)):
            result = extract_chunk(SAMPLE_CHUNK)
        assert isinstance(result, list)
        assert len(result) == 1

    def test_injects_section_label_from_chunk(self):
        """Regression: Claude never returns section_label - extractor must inject it."""
        with patch("src.extractor._client", _mock_client(VALID_API_RESPONSE)):
            result = extract_chunk(SAMPLE_CHUNK)
        assert result[0]["section_label"] == "Section L"

    def test_section_label_overrides_any_llm_value(self):
        """Even if Claude somehow returns section_label, chunk metadata wins."""
        response_with_label = json.dumps([
            {**json.loads(VALID_API_RESPONSE)[0], "section_label": "Wrong Label"}
        ])
        with patch("src.extractor._client", _mock_client(response_with_label)):
            result = extract_chunk(SAMPLE_CHUNK)
        assert result[0]["section_label"] == "Section L"

    def test_strips_markdown_fences_before_parsing(self):
        fenced = f"```json\n{VALID_API_RESPONSE}\n```"
        with patch("src.extractor._client", _mock_client(fenced)):
            result = extract_chunk(SAMPLE_CHUNK)
        assert len(result) == 1

    def test_returns_empty_list_when_no_requirements_found(self):
        with patch("src.extractor._client", _mock_client("[]")):
            result = extract_chunk(SAMPLE_CHUNK)
        assert result == []


# ---------------------------------------------------------------------------
# Error handling
# ---------------------------------------------------------------------------

class TestExtractChunkErrors:
    def test_skips_non_objects_and_keeps_surrounding_requirements(self):
        first = json.loads(VALID_API_RESPONSE)[0]
        second = {**first, "requirement_text": "Include a cover letter"}
        response = json.dumps([first, None, "unexpected text", [], second])
        with patch("src.extractor._client", _mock_client(response)):
            result = extract_chunk(SAMPLE_CHUNK)
        assert result == [
            {**first, "section_label": SAMPLE_CHUNK["section_label"]},
            {**second, "section_label": SAMPLE_CHUNK["section_label"]},
        ]

    def test_returns_empty_list_on_json_decode_error(self):
        with patch("src.extractor._client", _mock_client("not valid json at all")):
            result = extract_chunk(SAMPLE_CHUNK)
        assert result == []

    def test_returns_empty_list_when_response_is_object_not_array(self):
        with patch("src.extractor._client", _mock_client('{"key": "value"}')):
            result = extract_chunk(SAMPLE_CHUNK)
        assert result == []

    def test_returns_empty_list_on_api_error(self):
        mock_client = MagicMock()
        mock_client.messages.create.side_effect = anthropic.APIError(
            message="Internal server error", request=MagicMock(), body=None
        )
        with patch("src.extractor._client", mock_client):
            result = extract_chunk(SAMPLE_CHUNK)
        assert result == []

    def test_retries_on_rate_limit_then_returns_empty(self):
        """RateLimitError triggers exponential backoff; after max_retries, returns []."""
        mock_client = MagicMock()
        mock_client.messages.create.side_effect = anthropic.RateLimitError(
            message="Rate limited", response=MagicMock(), body=None
        )
        with patch("src.extractor._client", mock_client), patch("time.sleep"):
            result = extract_chunk(SAMPLE_CHUNK, max_retries=1)
        assert result == []
        assert mock_client.messages.create.call_count == 2  # 1 attempt + 1 retry

    def test_retries_succeed_on_second_attempt(self):
        """If the first call raises RateLimitError and the second succeeds, return results."""
        mock_client = MagicMock()
        mock_message = MagicMock()
        mock_message.content = [MagicMock(text=VALID_API_RESPONSE)]
        mock_client.messages.create.side_effect = [
            anthropic.RateLimitError(message="Rate limited", response=MagicMock(), body=None),
            mock_message,
        ]
        with patch("src.extractor._client", mock_client), patch("time.sleep"):
            result = extract_chunk(SAMPLE_CHUNK, max_retries=1)
        assert len(result) == 1
        assert mock_client.messages.create.call_count == 2
