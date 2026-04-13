import pytest
from src.sectionizer import infer_section, label_pages


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def page(num: int, text: str) -> dict:
    return {"page_num": num, "text": text}


def heading_page(num: int, heading: str, body: str = "Some body text here.") -> dict:
    """Simulate a PDF page: page-number header, then heading, then body."""
    return page(num, f"\xa0\n{num}\xa0|\xa0P a g e \xa0\n\xa0\n\xa0\n{heading}\n{body}")


# ---------------------------------------------------------------------------
# infer_section — heading detection
# ---------------------------------------------------------------------------

class TestInferSection:
    def test_detects_scope_of_work_heading(self):
        p = heading_page(5, "SCOPE OF WORK")
        assert infer_section(p["text"]) == "SOW"

    def test_detects_statement_of_work(self):
        p = heading_page(5, "STATEMENT OF WORK")
        assert infer_section(p["text"]) == "SOW"

    def test_detects_budget_heading(self):
        p = heading_page(9, "BUDGET & TERM")
        assert infer_section(p["text"]) == "Pricing / Contract Admin"

    def test_detects_proposal_evaluation_scorecard(self):
        p = heading_page(14, "B. PROPOSAL EVALUATION SCORECARD")
        assert infer_section(p["text"]) == "Evaluation Criteria"

    def test_detects_appendix(self):
        p = heading_page(13, "APPENDIX")
        assert infer_section(p["text"]) == "Attachments / Certifications"

    def test_detects_section_l(self):
        p = heading_page(3, "Section L — Instructions to Offerors")
        assert infer_section(p["text"]) == "Section L"

    def test_detects_section_m(self):
        p = heading_page(4, "Section M — Evaluation Factors")
        assert infer_section(p["text"]) == "Section M"

    def test_returns_unknown_for_intro_page(self):
        # Page with no recognisable section heading
        p = heading_page(1, "REQUEST FOR PROPOSAL (RFP)")
        assert infer_section(p["text"]) == "Unknown"

    # --- Regression: body-text false positives ---

    def test_body_mention_of_scope_of_work_does_not_trigger(self):
        """
        Regression: page 1 of the MCCVB RFP contains 'Scope of Work' at
        character position 935 (body text), not as a heading.  The heading
        zone (first 200 chars) must not include it.
        """
        body_with_sow = "x" * 300 + "\nScope of Work contained within this RFP will be approximately July 26, 2021 to June 30, 2022."
        p = page(1, f"\xa0\n1\xa0|\xa0P a g e \xa0\nREQUEST FOR PROPOSAL (RFP)\n{body_with_sow}")
        assert infer_section(p["text"]) == "Unknown"

    def test_budget_in_body_text_does_not_trigger(self):
        """
        Regression: pages 6-7 of the MCCVB RFP mention 'budget' in SOW body
        text ('Provide clear budgets and plans...').  Must not flip to Pricing.
        """
        body = "x" * 250 + "\nProvide clear budgets and plans outlining when payment is due."
        p = page(6, f"\xa0\n6\xa0|\xa0P a g e \xa0\nContinuation of scope content.\n{body}")
        assert infer_section(p["text"]) == "Unknown"

    def test_scope_of_work_table_row_does_not_trigger(self):
        """
        Regression: page 14 scorecard table has a row labelled 'Scope of Work'.
        That row is 500+ chars into the page and must not override the heading.
        """
        scorecard_body = "x" * 400 + "\nScope of Work\nQuality of proposal details..."
        p = page(14, f"\xa0\n14\xa0|\xa0P a g e \xa0\nB. PROPOSAL EVALUATION SCORECARD\n{scorecard_body}")
        # Heading is 'PROPOSAL EVALUATION SCORECARD' → Evaluation Criteria
        assert infer_section(p["text"]) == "Evaluation Criteria"

    def test_selection_process_in_body_does_not_trigger_section_l(self):
        """
        Regression: MCCVB PDF page 11 body text contains 'selection process'
        at position 139–156 within the 200-char heading zone. Must not fire
        the Section L pattern — there is no Section L in this document.
        """
        # Mirrors the actual page 11 heading zone text
        text = (
            "\xa0\n17\xa0|\xa0P a g e \xa0\n\xa0\n\xa0\n"
            "Notifications will be made by Wednesday, June 30 to let agencies know \n"
            "whether there is a desire to move forward in the selection process with \n"
            "presentations. MCCVB will make best e"
        )
        assert infer_section(text) == "Unknown"

    def test_notification_in_body_does_not_trigger_section_l(self):
        """
        Regression: 'notification' was a sub-pattern in the Section L compound
        regex. Body text starting with 'Notifications will be made...' must not
        be classified as Section L.
        """
        text = (
            "\xa0\n11\xa0|\xa0P a g e \xa0\n\xa0\n\xa0\n"
            "Notifications will be sent to all registered vendors by email."
        )
        assert infer_section(text) == "Unknown"


# ---------------------------------------------------------------------------
# label_pages — carry-forward logic
# ---------------------------------------------------------------------------

class TestLabelPages:
    def test_carry_forward_from_previous_page(self):
        pages = [
            heading_page(1, "SCOPE OF WORK"),
            heading_page(2, "Continuation with no heading match here at all"),
        ]
        result = label_pages(pages)
        assert result[0]["section_label"] == "SOW"
        assert result[1]["section_label"] == "SOW"  # carried forward

    def test_new_heading_resets_label(self):
        pages = [
            heading_page(1, "SCOPE OF WORK"),
            heading_page(2, "Some body without heading"),
            heading_page(3, "BUDGET & TERM"),
        ]
        result = label_pages(pages)
        assert result[0]["section_label"] == "SOW"
        assert result[1]["section_label"] == "SOW"
        assert result[2]["section_label"] == "Pricing / Contract Admin"

    def test_first_page_unknown_when_no_heading(self):
        pages = [
            heading_page(1, "REQUEST FOR PROPOSAL (RFP)"),
            heading_page(2, "ABOUT US"),
        ]
        result = label_pages(pages)
        assert result[0]["section_label"] == "Unknown"
        assert result[1]["section_label"] == "Unknown"

    def test_original_page_dict_is_preserved(self):
        pages = [heading_page(1, "SCOPE OF WORK")]
        result = label_pages(pages)
        assert result[0]["page_num"] == 1
        assert "text" in result[0]

    def test_empty_pages_returns_empty(self):
        assert label_pages([]) == []
