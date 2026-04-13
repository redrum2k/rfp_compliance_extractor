import pytest
from src.chunker import chunk_pages


def labeled_page(num: int, label: str) -> dict:
    return {"page_num": num, "text": f"page {num} content", "section_label": label}


def unlabeled_page(num: int) -> dict:
    return {"page_num": num, "text": f"page {num} content", "section_label": "Unknown"}


class TestChunkLabel:
    def test_first_page_has_label_uses_it(self):
        pages = [
            labeled_page(1, "SOW"),
            labeled_page(2, "SOW"),
        ]
        chunks = chunk_pages(pages, chunk_size=5)
        assert chunks[0]["section_label"] == "SOW"

    def test_first_pages_unknown_uses_first_recognised_label(self):
        """
        Regression: chunk 0 of MCCVB PDF had pages 1-4 as 'Unknown' and page 5
        as 'SOW'. Chunk was incorrectly labelled 'Unknown' because it took
        group[0]. Must now take the first non-Unknown label in the group.
        """
        pages = [
            unlabeled_page(1),
            unlabeled_page(2),
            unlabeled_page(3),
            unlabeled_page(4),
            labeled_page(5, "SOW"),
        ]
        chunks = chunk_pages(pages, chunk_size=5)
        assert chunks[0]["section_label"] == "SOW"

    def test_all_unknown_pages_gives_unknown_chunk(self):
        pages = [unlabeled_page(i) for i in range(1, 4)]
        chunks = chunk_pages(pages, chunk_size=5)
        assert chunks[0]["section_label"] == "Unknown"

    def test_first_recognised_label_wins_not_last(self):
        """When multiple labels exist in a group, the first non-Unknown is used."""
        pages = [
            unlabeled_page(1),
            labeled_page(2, "SOW"),
            labeled_page(3, "Pricing / Contract Admin"),
        ]
        chunks = chunk_pages(pages, chunk_size=5)
        assert chunks[0]["section_label"] == "SOW"

    def test_chunk_boundaries_are_correct(self):
        pages = [labeled_page(i, "SOW") for i in range(1, 12)]
        chunks = chunk_pages(pages, chunk_size=5)
        assert len(chunks) == 3
        assert chunks[0]["start_page"] == 1
        assert chunks[0]["end_page"] == 5
        assert chunks[2]["end_page"] == 11

    def test_chunk_text_joins_all_pages(self):
        pages = [labeled_page(i, "SOW") for i in range(1, 3)]
        chunks = chunk_pages(pages, chunk_size=5)
        assert "page 1 content" in chunks[0]["text"]
        assert "page 2 content" in chunks[0]["text"]
