import pytest
from pydantic import ValidationError
from src.schemas import RequirementItem


def _base(**kwargs) -> dict:
    """Minimum valid fields, overridable via kwargs."""
    return {
        "requirement_text": "Offerors shall submit in 12-point font.",
        "category": "Submission / Formatting",
        "page_number": 1,
        **kwargs,
    }


class TestPriorityCoercion:
    def test_valid_high(self):
        r = RequirementItem(**_base(priority="High"))
        assert r.priority == "High"

    def test_valid_medium(self):
        r = RequirementItem(**_base(priority="Medium"))
        assert r.priority == "Medium"

    def test_valid_low(self):
        r = RequirementItem(**_base(priority="Low"))
        assert r.priority == "Low"

    def test_invalid_priority_coerces_to_medium(self):
        # LLM may return "CRITICAL", "Urgent", etc. - must not raise.
        r = RequirementItem(**_base(priority="CRITICAL"))
        assert r.priority == "Medium"

    def test_empty_priority_coerces_to_medium(self):
        r = RequirementItem(**_base(priority=""))
        assert r.priority == "Medium"


class TestCategoryCoercion:
    def test_valid_category_passes_through(self):
        r = RequirementItem(**_base(category="Technical"))
        assert r.category == "Technical"

    def test_unknown_category_coerces_to_other(self):
        r = RequirementItem(**_base(category="Weird LLM Output"))
        assert r.category == "Other"

    def test_all_allowed_categories_accepted(self):
        from src.schemas import ALLOWED_CATEGORIES
        for cat in ALLOWED_CATEGORIES:
            r = RequirementItem(**_base(category=cat))
            assert r.category == cat


class TestDefaults:
    def test_default_status_is_not_started(self):
        r = RequirementItem(**_base())
        assert r.status == "Not Started"

    def test_default_is_high_risk_is_false(self):
        r = RequirementItem(**_base())
        assert r.is_high_risk is False

    def test_default_requirement_id_is_empty(self):
        r = RequirementItem(**_base())
        assert r.requirement_id == ""

    def test_default_section_label_is_unknown(self):
        r = RequirementItem(**_base())
        assert r.section_label == "Unknown"

    def test_owner_defaults_to_none(self):
        r = RequirementItem(**_base())
        assert r.owner is None


class TestConfidenceValidation:
    def test_confidence_within_range(self):
        r = RequirementItem(**_base(confidence=0.75))
        assert r.confidence == 0.75

    def test_confidence_below_zero_raises(self):
        with pytest.raises(ValidationError):
            RequirementItem(**_base(confidence=-0.1))

    def test_confidence_above_one_raises(self):
        with pytest.raises(ValidationError):
            RequirementItem(**_base(confidence=1.1))
