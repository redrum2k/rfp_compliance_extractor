import re

# Each tuple: (compiled pattern, label)
# Ordered most-specific first. All use IGNORECASE.
# Covers formats like: "Section L", "SECTION L:", "L. Instructions", "L -", "SOW", etc.
SECTION_PATTERNS = [
    # "Section L" / "Section L:" / "SECTION L -" / "Sec. L"
    (re.compile(r"\bsec(?:tion|\.)\s*l\b", re.IGNORECASE), "Section L"),
    (re.compile(r"\bsec(?:tion|\.)\s*m\b", re.IGNORECASE), "Section M"),
    (re.compile(r"\bsec(?:tion|\.)\s*c\b", re.IGNORECASE), "Section C"),
    (re.compile(r"\bsec(?:tion|\.)\s*h\b", re.IGNORECASE), "Section H"),
    (re.compile(r"\bsec(?:tion|\.)\s*j\b", re.IGNORECASE), "Section J"),
    # Standalone "L." / "L -" / "L )" at start of a line (common in FAR-based RFPs)
    # Allow optional spaces before the separator: "L.", "L -", "L -", "L)"
    (re.compile(r"(?m)^\s*l\s*[\.\-\)]\s+\w", re.IGNORECASE), "Section L"),
    (re.compile(r"(?m)^\s*m\s*[\.\-\)]\s+\w", re.IGNORECASE), "Section M"),
    (re.compile(r"(?m)^\s*c\s*[\.\-\)]\s+\w", re.IGNORECASE), "Section C"),
    (re.compile(r"(?m)^\s*h\s*[\.\-\)]\s+\w", re.IGNORECASE), "Section H"),
    (re.compile(r"(?m)^\s*j\s*[\.\-\)]\s+\w", re.IGNORECASE), "Section J"),
    # SOW / PWS
    (re.compile(r"\bstatement\s+of\s+work\b|\bSOW\b", re.IGNORECASE), "SOW"),
    (re.compile(r"\bperformance\s+work\s+statement\b|\bPWS\b", re.IGNORECASE), "PWS"),
    # Evaluation / Past Performance / Pricing
    (re.compile(r"\bevaluation\s+(criteria|factors)\b", re.IGNORECASE), "Evaluation Criteria"),
    (re.compile(r"\bpast\s+performance\b", re.IGNORECASE), "Past Performance"),
    (re.compile(r"\bpricing\b|\bprice\s+volume\b|\bcost\s+volume\b", re.IGNORECASE), "Pricing"),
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
    Uses carry-forward: once a section is detected it persists until a new one appears.
    """
    current_label = "Unknown"
    labeled = []
    for page in pages:
        detected = infer_section(page["text"])
        if detected != "Unknown":
            current_label = detected
        labeled.append({**page, "section_label": current_label})
    return labeled
