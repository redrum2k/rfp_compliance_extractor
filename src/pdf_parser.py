import fitz  # PyMuPDF


def parse_pdf(file_bytes: bytes) -> list[dict]:
    """
    Parse PDF bytes and return list of page dicts.
    Each dict: {page_num: int (1-based), text: str}
    Blank pages (fewer than 20 chars of text) are skipped.
    """
    pages = []
    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for i, page in enumerate(doc):
            text = page.get_text("text").strip()
            if len(text) < 20:
                continue
            pages.append({"page_num": i + 1, "text": text})
    return pages
