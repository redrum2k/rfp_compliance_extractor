import os
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

if not os.getenv("ANTHROPIC_API_KEY"):
    st.error("ANTHROPIC_API_KEY not set. Create a .env file from .env.example.")
    st.stop()

from src.pdf_parser import parse_pdf
from src.sectionizer import label_pages
from src.chunker import chunk_pages
from src.extractor import extract_chunk
from src.schemas import RequirementItem
from src.normalizer import normalize
from src.risk_rules import flag_high_risk
from src.exporter import to_csv

st.set_page_config(page_title="RFP Compliance Extractor", layout="wide")
st.title("RFP Compliance Extractor")

uploaded_file = st.file_uploader("Upload an RFP/Solicitation PDF", type=["pdf"])

if uploaded_file and st.button("Extract Compliance Matrix"):
    with st.spinner("Parsing PDF and extracting requirements..."):
        file_bytes = uploaded_file.read()
        pages = parse_pdf(file_bytes)
        pages = label_pages(pages)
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

        validated = flag_high_risk(validated)
        final_items = normalize(validated)

    if final_items:
        st.success(f"Extracted {len(final_items)} requirements")

        tab1, tab2 = st.tabs(["Full Matrix", "High-Risk Items"])

        full_df = pd.DataFrame([r.model_dump() for r in final_items])

        with tab1:
            st.dataframe(full_df, use_container_width=True)
            csv_data = to_csv(final_items)
            st.download_button(
                label="Download CSV",
                data=csv_data,
                file_name="compliance_matrix.csv",
                mime="text/csv",
            )

        with tab2:
            high_risk = [r for r in final_items if r.is_high_risk]
            if high_risk:
                hr_df = pd.DataFrame([r.model_dump() for r in high_risk])
                st.dataframe(hr_df, use_container_width=True)
            else:
                st.info("No high-risk items detected.")
    else:
        st.warning("No requirements found.")
