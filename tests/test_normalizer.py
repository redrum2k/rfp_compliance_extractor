import pytest
from src.schemas import RequirementItem
from src.normalizer import deduplicate, sort_items, assign_ids, normalize


def req(text: str, priority: str = "Medium", page: int = 1, category: str = "Other") -> RequirementItem:
    return RequirementItem(
        requirement_text=text,
        category=category,
        page_number=page,
        priority=priority,
    )


# ---------------------------------------------------------------------------
# deduplicate
# ---------------------------------------------------------------------------

class TestDeduplicate:
    def test_removes_near_duplicate(self):
        # token_sort_ratio score: 94.2 — well above the 88 threshold
        items = [
            req("Proposals shall be submitted in 12-point Times New Roman font"),
            req("Proposals must be submitted in 12-point Times New Roman font"),
        ]
        result = deduplicate(items)
        assert len(result) == 1

    def test_keeps_distinct_requirements(self):
        # token_sort_ratio score: 32.4 — well below the 88 threshold
        items = [
            req("Submit proposals in 12-point Times New Roman font"),
            req("All key personnel must hold an active security clearance"),
        ]
        result = deduplicate(items)
        assert len(result) == 2

    def test_keeps_first_occurrence(self):
        first = req("Proposals shall be submitted in 12-point font")
        second = req("Submit proposals in 12-point font please")
        result = deduplicate([first, second])
        assert result[0].requirement_text == first.requirement_text

    def test_empty_list(self):
        assert deduplicate([]) == []

    def test_single_item_unchanged(self):
        items = [req("Only one requirement here")]
        assert deduplicate(items) == items


# ---------------------------------------------------------------------------
# sort_items
# ---------------------------------------------------------------------------

class TestSortItems:
    def test_high_before_medium_before_low(self):
        items = [
            req("Low item", priority="Low", page=1),
            req("High item", priority="High", page=2),
            req("Medium item", priority="Medium", page=3),
        ]
        result = sort_items(items)
        assert [r.priority for r in result] == ["High", "Medium", "Low"]

    def test_same_priority_sorted_by_page(self):
        items = [
            req("Page 5", priority="High", page=5),
            req("Page 1", priority="High", page=1),
            req("Page 3", priority="High", page=3),
        ]
        result = sort_items(items)
        assert [r.page_number for r in result] == [1, 3, 5]

    def test_same_priority_and_page_sorted_by_category(self):
        items = [
            req("Technical req", priority="Medium", page=2, category="Technical"),
            req("Other req", priority="Medium", page=2, category="Other"),
        ]
        result = sort_items(items)
        assert result[0].category == "Other"
        assert result[1].category == "Technical"


# ---------------------------------------------------------------------------
# assign_ids
# ---------------------------------------------------------------------------

class TestAssignIds:
    def test_ids_are_sequential(self):
        items = [req(f"Req {i}") for i in range(3)]
        result = assign_ids(items)
        assert [r.requirement_id for r in result] == ["REQ-001", "REQ-002", "REQ-003"]

    def test_ids_zero_padded_to_three_digits(self):
        items = [req(f"Req {i}") for i in range(10)]
        result = assign_ids(items)
        assert result[9].requirement_id == "REQ-010"

    def test_mutates_in_place_and_returns_same_list(self):
        items = [req("Only req")]
        result = assign_ids(items)
        assert result is items
        assert items[0].requirement_id == "REQ-001"


# ---------------------------------------------------------------------------
# normalize (full pipeline)
# ---------------------------------------------------------------------------

class TestNormalize:
    def test_deduplicates_and_sorts_and_assigns_ids(self):
        # Use strings with a real similarity score ≥ 88 for the near-dup pair
        items = [
            req("Proposals shall be submitted in 12-point Times New Roman font", priority="Low", page=1),
            req("High priority item — security clearance required", priority="High", page=5),
            req("Proposals must be submitted in 12-point Times New Roman font", priority="Low", page=1),  # near-dup (score 94.2)
        ]
        result = normalize(items)
        assert len(result) == 2                        # deduped
        assert result[0].priority == "High"            # sorted High first
        assert result[0].requirement_id == "REQ-001"   # IDs assigned after sort
        assert result[1].requirement_id == "REQ-002"

    def test_empty_list(self):
        assert normalize([]) == []
