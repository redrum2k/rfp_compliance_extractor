import pytest
from src.schemas import RequirementItem
from src.risk_rules import is_high_risk, flag_high_risk


def req(text: str, snippet: str = "") -> RequirementItem:
    return RequirementItem(
        requirement_text=text,
        evidence_snippet=snippet,
        category="Other",
        page_number=1,
    )


# ---------------------------------------------------------------------------
# is_high_risk - individual keyword families
# ---------------------------------------------------------------------------

class TestIsHighRisk:
    @pytest.mark.parametrize("text", [
        "Offerors shall submit the proposal in 12-point font",
        "The proposal must include a management plan",
        "Certification is required prior to contract award",
        "Submissions are due no later than 5:00 PM EST",
        "Key personnel must hold active clearances",
        "Security clearance is required for all staff",
        "The page limit for the technical volume is 25 pages",
        "Proposals must be received by 03/15",
        "Deliverables are due within 30 days of award",
        "The submission date is June 25",
        "The deadline for questions is June 17",
    ])
    def test_high_risk_keyword_triggers(self, text):
        assert is_high_risk(req(text)) is True

    def test_neutral_text_is_not_high_risk(self):
        assert is_high_risk(req("Include a brief company description")) is False

    def test_neutral_boilerplate_is_not_high_risk(self):
        assert is_high_risk(req("Proposals will be reviewed by the evaluation team")) is False

    def test_scans_evidence_snippet_as_well(self):
        # requirement_text is neutral but snippet contains a trigger
        r = req(
            text="The proposal should address past experience.",
            snippet="Offerors shall include three references",
        )
        assert is_high_risk(r) is True

    def test_case_insensitive(self):
        assert is_high_risk(req("OFFERORS SHALL submit by the DUE DATE")) is True


# ---------------------------------------------------------------------------
# flag_high_risk - list mutation
# ---------------------------------------------------------------------------

class TestFlagHighRisk:
    def test_sets_is_high_risk_true_for_matching_items(self):
        items = [req("Offerors shall submit in 12-point font")]
        flag_high_risk(items)
        assert items[0].is_high_risk is True

    def test_sets_is_high_risk_false_for_neutral_items(self):
        items = [req("Include a brief company overview")]
        flag_high_risk(items)
        assert items[0].is_high_risk is False

    def test_flags_mixed_list_correctly(self):
        items = [
            req("Shall submit in 12-point font"),
            req("Include a company description"),
            req("Must provide past performance references"),
        ]
        flag_high_risk(items)
        assert items[0].is_high_risk is True
        assert items[1].is_high_risk is False
        assert items[2].is_high_risk is True

    def test_returns_same_list_object(self):
        items = [req("Some requirement")]
        result = flag_high_risk(items)
        assert result is items

    def test_empty_list(self):
        assert flag_high_risk([]) == []
