import re
from src.schemas import RequirementItem

HIGH_RISK_TERMS = [
    r"\bshall\b",
    r"\bmust\b",
    r"\brequired\b",
    r"\bdeadline\b",
    r"\bpage\s+limit\b",
    r"\bfont\b",
    r"\bmargin\b",
    r"\bsecurity\s+clearance\b",
    r"\bcertification\b",
    r"\bkey\s+personnel\b",
    r"\bdue\s+date\b",
    r"\bsubmission\s+date\b",
    r"\bno\s+later\s+than\b",
    r"\bby\s+\d{1,2}/\d{1,2}",
    r"\bwithin\s+\d+\s+days?\b",
]

_PATTERN = re.compile("|".join(HIGH_RISK_TERMS), re.IGNORECASE)


def is_high_risk(item: RequirementItem) -> bool:
    """Return True if the requirement text or evidence snippet matches any high-risk term."""
    combined = f"{item.requirement_text} {item.evidence_snippet}"
    return bool(_PATTERN.search(combined))


def flag_high_risk(items: list[RequirementItem]) -> list[RequirementItem]:
    """Mutate each item's is_high_risk field in-place and return the list."""
    for item in items:
        item.is_high_risk = is_high_risk(item)
    return items
