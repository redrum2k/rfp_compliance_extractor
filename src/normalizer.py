from rapidfuzz import fuzz

from src.schemas import RequirementItem

DEDUPE_THRESHOLD = 88
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}


def deduplicate(items: list[RequirementItem]) -> list[RequirementItem]:
    """
    Remove near-duplicate requirements using RapidFuzz token_sort_ratio.
    Keep the first occurrence when similarity >= DEDUPE_THRESHOLD.
    """
    kept: list[RequirementItem] = []
    for candidate in items:
        is_dup = False
        for existing in kept:
            score = fuzz.token_sort_ratio(
                candidate.requirement_text,
                existing.requirement_text,
            )
            if score >= DEDUPE_THRESHOLD:
                is_dup = True
                break
        if not is_dup:
            kept.append(candidate)
    return kept


def assign_ids(items: list[RequirementItem]) -> list[RequirementItem]:
    """Assign REQ-001, REQ-002, ... after sorting."""
    for i, item in enumerate(items):
        item.requirement_id = f"REQ-{i + 1:03d}"
    return items


def sort_items(items: list[RequirementItem]) -> list[RequirementItem]:
    """Sort: High priority first, then by page_number, then by category."""
    return sorted(
        items,
        key=lambda r: (
            PRIORITY_ORDER.get(r.priority, 1),
            r.page_number,
            r.category,
        ),
    )


def normalize(items: list[RequirementItem]) -> list[RequirementItem]:
    """Full normalization pipeline: dedupe → sort → assign IDs."""
    items = deduplicate(items)
    items = sort_items(items)
    items = assign_ids(items)
    return items
