from src.config import CHUNK_SIZE


def chunk_pages(pages: list[dict], chunk_size: int = CHUNK_SIZE) -> list[dict]:
    """
    Group pages into chunks of `chunk_size` pages.
    Each chunk: {section_label: str, start_page: int, end_page: int, text: str}
    section_label is 'Unknown' — sectionizer fills this in Phase 3.
    """
    chunks = []
    for i in range(0, len(pages), chunk_size):
        group = pages[i : i + chunk_size]
        combined_text = "\n\n".join(p["text"] for p in group)
        chunks.append({
            "section_label": "Unknown",
            "start_page": group[0]["page_num"],
            "end_page": group[-1]["page_num"],
            "text": combined_text,
        })
    return chunks
