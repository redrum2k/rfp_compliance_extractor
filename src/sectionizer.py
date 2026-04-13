import re

# Each tuple: (compiled pattern, label)
# Covers two RFP formats:
#   1. FAR-based: "Section L", "Section M", "L. Instructions", etc.
#   2. Numbered: "1.0. GENERAL INFORMATION", "3.0. SCOPE OF WORK", etc.
# More specific patterns come first.
SECTION_PATTERNS = [
    # --- FAR-based Section letters ---
    (re.compile(r"\bsec(?:tion|\.)\s*l\b", re.IGNORECASE), "Section L"),
    (re.compile(r"\bsec(?:tion|\.)\s*m\b", re.IGNORECASE), "Section M"),
    (re.compile(r"\bsec(?:tion|\.)\s*c\b", re.IGNORECASE), "Section C"),
    (re.compile(r"\bsec(?:tion|\.)\s*h\b", re.IGNORECASE), "Section H"),
    (re.compile(r"\bsec(?:tion|\.)\s*j\b", re.IGNORECASE), "Section J"),
    # Standalone letter at line start: "L.", "L -", "L)", optionally spaced
    (re.compile(r"(?m)^\s*l\s*[\.\-\)]\s+\w", re.IGNORECASE), "Section L"),
    (re.compile(r"(?m)^\s*m\s*[\.\-\)]\s+\w", re.IGNORECASE), "Section M"),
    (re.compile(r"(?m)^\s*c\s*[\.\-\)]\s+\w", re.IGNORECASE), "Section C"),
    (re.compile(r"(?m)^\s*h\s*[\.\-\)]\s+\w", re.IGNORECASE), "Section H"),
    (re.compile(r"(?m)^\s*j\s*[\.\-\)]\s+\w", re.IGNORECASE), "Section J"),

    # --- Scope / SOW ---
    (re.compile(r"\bscope\s+of\s+work\b|\bstatement\s+of\s+work\b|\bSOW\b", re.IGNORECASE), "SOW"),
    (re.compile(r"\bperformance\s+work\s+statement\b|\bPWS\b", re.IGNORECASE), "PWS"),

    # --- Submission / Instructions ---
    (re.compile(r"\binstructions?\s+to\s+offer(?:or|er)s?\b", re.IGNORECASE), "Section L"),
    (re.compile(r"\bpreparation\s+of\s+(?:response|proposal)\b", re.IGNORECASE), "Section L"),
    (re.compile(r"\bsubmission\s+(?:requirements?|instructions?|guidelines?)\b", re.IGNORECASE), "Section L"),
    (re.compile(r"\bproposal\s+(?:format|preparation|instructions?)\b", re.IGNORECASE), "Section L"),

    # --- Evaluation ---
    (re.compile(r"\bevaluation\s+(criteria|factors|methodology)\b", re.IGNORECASE), "Evaluation Criteria"),
    (re.compile(r"\bbasis\s+of\s+award\b|\baward\s+(criteria|factors)\b", re.IGNORECASE), "Evaluation Criteria"),

    # --- Past Performance ---
    (re.compile(r"\bpast\s+performance\b|\bcorporate\s+experience\b", re.IGNORECASE), "Past Performance"),

    # --- Pricing ---
    (re.compile(r"\bpric(?:ing|e)\s*(?:volume|schedule|proposal|section)?\b|\bcost\s+(?:volume|proposal)\b", re.IGNORECASE), "Pricing"),

    # --- Management / Staffing ---
    (re.compile(r"\bmanagement\s+(?:approach|plan|volume)\b|\bstaffing\s+plan\b|\bkey\s+personnel\b", re.IGNORECASE), "Management / Staffing"),

    # --- Technical ---
    (re.compile(r"\btechnical\s+(?:approach|volume|requirements?|proposal)\b", re.IGNORECASE), "Technical"),

    # --- Security ---
    (re.compile(r"\bsecurity\s+(?:requirements?|clearance|plan)\b|\bclassified\b", re.IGNORECASE), "Security / Compliance"),

    # --- Deliverables / Schedule ---
    (re.compile(r"\bdeliverables?\b|\bschedule\s+of\s+(?:deliverables?|milestones?)\b|\bperiod\s+of\s+performance\b", re.IGNORECASE), "Deliverables / Schedule"),

    # --- Attachments ---
    (re.compile(r"\bexhibit\b|\battachment\b|\bappendix\b|\bcertification\b", re.IGNORECASE), "Attachments / Certifications"),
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
