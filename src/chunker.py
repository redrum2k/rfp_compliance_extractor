from src.config import CHUNK_SIZE


def chunk_pages(pages: list[dict], chunk_size: int = CHUNK_SIZE) -> list[dict]:
    """
    Group pages into chunks of `chunk_size` pages.
    Each page dict may contain a 'section_label' key (from sectionizer).
    Chunk's section_label is taken from the first page in the group.
    Each chunk: {section_label: str, start_page: int, end_page: int, text: str}
    """
    chunks = []
    for i in range(0, len(pages), chunk_size):
        group = pages[i : i + chunk_size]
        combined_text = "\n\n".join(p["text"] for p in group)
        section_label = next(
            (p.get("section_label", "Unknown") for p in group
             if p.get("section_label", "Unknown") != "Unknown"),
            "Unknown",
        )
        chunks.append({
            "section_label": section_label,
            "start_page": group[0]["page_num"],
            "end_page": group[-1]["page_num"],
            "text": combined_text,
        })
    return chunks
