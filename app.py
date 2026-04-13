import streamlit as st
import pandas as pd

from src.pdf_parser import parse_pdf
from src.chunker import chunk_pages
from src.extractor import extract_chunk
from src.schemas import RequirementItem
from src.normalizer import normalize

st.set_page_config(page_title="RFP Compliance Extractor", layout="wide")
st.title("RFP Compliance Extractor")

uploaded_file = st.file_uploader("Upload an RFP/Solicitation PDF", type=["pdf"])

if uploaded_file and st.button("Extract Compliance Matrix"):
    with st.spinner("Parsing PDF and extracting requirements..."):
        file_bytes = uploaded_file.read()
        pages = parse_pdf(file_bytes)
        chunks = chunk_pages(pages)

        raw_items: list[dict] = []
        for chunk in chunks:
            raw_items.extend(extract_chunk(chunk))

        validated: list[RequirementItem] = []
        for item in raw_items:
            try:
                validated.append(RequirementItem(**item))
            except Exception:
                continue

        final_items = normalize(validated)

    if final_items:
        st.success(f"Extracted {len(final_items)} requirements")
        df = pd.DataFrame([r.model_dump() for r in final_items])
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("No requirements found.")
