import os
import html as _html
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

# ── Page config (must come first) ──────────────────────────────────────────────
st.set_page_config(
    page_title="RFP Compliance Extractor",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@400;500;600;700;800&family=IBM+Plex+Sans:ital,wght@0,300;0,400;0,500;0,600;1,400&display=swap');

:root {
    --blue:        #1B40D6;
    --blue-dark:   #1230A0;
    --blue-hover:  #2851E8;
    --blue-tint:   #EEF2FF;
    --bg:          #F0F4FF;
    --white:       #FFFFFF;
    --gray-50:     #F8FAFC;
    --gray-100:    #F1F5F9;
    --gray-200:    #E2E8F0;
    --gray-300:    #CBD5E1;
    --gray-400:    #94A3B8;
    --gray-500:    #64748B;
    --gray-600:    #475569;
    --gray-900:    #0F172A;
    --red-bg:      #FEE2E2;
    --red-fg:      #991B1B;
    --amber-bg:    #FEF3C7;
    --amber-fg:    #92400E;
    --green-bg:    #DCFCE7;
    --green-fg:    #166534;
    --shadow-sm:   0 1px 3px rgba(15,23,42,0.06), 0 1px 2px rgba(15,23,42,0.04);
    --shadow:      0 4px 16px rgba(27,64,214,0.07), 0 2px 6px rgba(15,23,42,0.05);
    --shadow-lg:   0 10px 40px rgba(27,64,214,0.11), 0 4px 16px rgba(15,23,42,0.07);
    --radius:      12px;
}

/* === BASE ================================================================= */
*, *::before, *::after { box-sizing: border-box; margin: 0; }

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    font-family: 'IBM Plex Sans', -apple-system, sans-serif !important;
    background: var(--bg) !important;
    color: var(--gray-900);
}

/* Hide Streamlit chrome */
#MainMenu,
[data-testid="stHeader"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stToolbar"],
footer { display: none !important; visibility: hidden !important; }

/* Main content container */
.block-container {
    padding: 0 2.5rem 4rem 2.5rem !important;
    max-width: 1500px !important;
}

/* === HERO ================================================================= */
.rfp-hero {
    background: linear-gradient(138deg, #0A1E80 0%, #1B40D6 50%, #2E65E8 100%);
    border-radius: 16px;
    padding: 2.4rem 3rem 2.8rem;
    margin-bottom: 1.75rem;
    margin-top: 1.25rem;
    position: relative;
    overflow: hidden;
}

.rfp-hero::before {
    content: '';
    position: absolute;
    top: -80px; right: -80px;
    width: 420px; height: 420px;
    background: radial-gradient(circle, rgba(255,255,255,0.07) 0%, transparent 65%);
    border-radius: 50%;
    pointer-events: none;
}

.rfp-hero::after {
    content: '';
    position: absolute;
    bottom: -100px; left: 25%;
    width: 300px; height: 300px;
    background: radial-gradient(circle, rgba(255,255,255,0.05) 0%, transparent 70%);
    border-radius: 50%;
    pointer-events: none;
}

.rfp-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 2rem;
}

.rfp-logo {
    display: flex;
    align-items: center;
    gap: 0.55rem;
}

.rfp-logo-mark {
    width: 34px; height: 34px;
    background: rgba(255,255,255,0.15);
    border: 1.5px solid rgba(255,255,255,0.3);
    border-radius: 9px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
    backdrop-filter: blur(6px);
    flex-shrink: 0;
}

.rfp-logo-name {
    font-family: 'Sora', sans-serif;
    font-weight: 700;
    font-size: 1.05rem;
    color: #fff;
    letter-spacing: -0.025em;
}

.rfp-pill {
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: rgba(255,255,255,0.65);
    background: rgba(255,255,255,0.1);
    border: 1px solid rgba(255,255,255,0.2);
    padding: 0.22rem 0.8rem;
    border-radius: 20px;
}

.rfp-eyebrow {
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: rgba(255,255,255,0.55);
    margin-bottom: 0.65rem;
}

.rfp-headline {
    font-family: 'Sora', sans-serif;
    font-size: 2.75rem;
    font-weight: 800;
    color: #fff;
    line-height: 1.08;
    letter-spacing: -0.035em;
    margin-bottom: 0.8rem;
}

.rfp-headline span {
    color: rgba(255,255,255,0.55);
}

.rfp-sub {
    font-size: 0.95rem;
    line-height: 1.6;
    color: rgba(255,255,255,0.68);
    max-width: 540px;
}

/* === UPLOAD CARD ========================================================== */
.upload-card {
    background: var(--white);
    border-radius: var(--radius);
    padding: 1.75rem 2rem 1.5rem;
    box-shadow: var(--shadow);
    border: 1px solid rgba(27,64,214,0.07);
    margin-bottom: 1.5rem;
}

.upload-card-title {
    font-family: 'Sora', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: var(--gray-900);
    margin-bottom: 0.2rem;
    letter-spacing: -0.02em;
}

.upload-card-sub {
    font-size: 0.82rem;
    color: var(--gray-500);
    margin-bottom: 1.25rem;
}

/* Streamlit file uploader overrides */
[data-testid="stFileUploader"] > div {
    background: var(--gray-50) !important;
    border: 2px dashed var(--gray-200) !important;
    border-radius: 10px !important;
    transition: border-color 0.2s, background 0.2s !important;
}

[data-testid="stFileUploader"] > div:hover {
    border-color: var(--blue) !important;
    background: var(--blue-tint) !important;
}

[data-testid="stFileUploaderDropzoneInstructions"] p,
[data-testid="stFileUploaderDropzone"] p {
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: var(--gray-500) !important;
    font-size: 0.85rem !important;
}

/* === BUTTON =============================================================== */
.stButton > button {
    background: var(--blue) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    padding: 0.55rem 1.75rem !important;
    letter-spacing: 0.01em !important;
    box-shadow: 0 4px 14px rgba(27,64,214,0.28) !important;
    transition: background 0.15s, box-shadow 0.15s, transform 0.1s !important;
    cursor: pointer !important;
    height: auto !important;
    line-height: 1.5 !important;
}

.stButton > button:hover {
    background: var(--blue-hover) !important;
    box-shadow: 0 6px 20px rgba(27,64,214,0.38) !important;
    transform: translateY(-1px) !important;
}

.stButton > button:active {
    transform: translateY(0) !important;
    box-shadow: 0 2px 8px rgba(27,64,214,0.2) !important;
}

/* Download button — outlined variant */
.stDownloadButton > button {
    background: var(--white) !important;
    color: var(--blue) !important;
    border: 1.5px solid var(--blue) !important;
    border-radius: 8px !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
    padding: 0.45rem 1.25rem !important;
    box-shadow: none !important;
    letter-spacing: 0.01em !important;
}

.stDownloadButton > button:hover {
    background: var(--blue-tint) !important;
    border-color: var(--blue-hover) !important;
    transform: none !important;
}

/* === TABS ================================================================= */
.stTabs [data-baseweb="tab-list"] {
    gap: 0 !important;
    background: var(--white) !important;
    border-radius: 12px 12px 0 0 !important;
    border-bottom: 2px solid var(--gray-200) !important;
    padding: 0 1.25rem !important;
    margin-bottom: 0 !important;
}

.stTabs [data-baseweb="tab"] {
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    color: var(--gray-500) !important;
    padding: 0.8rem 1.2rem !important;
    border-bottom: 2.5px solid transparent !important;
    margin-bottom: -2px !important;
    background: transparent !important;
    border-radius: 0 !important;
    transition: color 0.15s !important;
}

.stTabs [aria-selected="true"] {
    color: var(--blue) !important;
    border-bottom-color: var(--blue) !important;
    font-weight: 600 !important;
}

.stTabs [data-baseweb="tab-panel"] {
    padding: 0 !important;
    background: var(--white) !important;
    border-radius: 0 0 12px 12px !important;
    border: 1px solid var(--gray-200) !important;
    border-top: none !important;
    box-shadow: var(--shadow) !important;
    overflow: hidden !important;
}

/* === STATUS / SPINNER ===================================================== */
[data-testid="stStatusWidget"],
div[data-testid="stExpander"],
.stStatus {
    background: var(--white) !important;
    border: 1px solid var(--gray-200) !important;
    border-radius: var(--radius) !important;
    box-shadow: var(--shadow-sm) !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
}

/* === METRICS ROW ========================================================== */
.metrics-row {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 1.25rem;
}

.metric-card {
    background: var(--white);
    border-radius: var(--radius);
    padding: 1.2rem 1.5rem;
    box-shadow: var(--shadow-sm);
    border: 1px solid var(--gray-100);
}

.metric-val {
    font-family: 'Sora', sans-serif;
    font-size: 2.1rem;
    font-weight: 800;
    line-height: 1;
    letter-spacing: -0.045em;
    margin-bottom: 0.3rem;
}

.c-blue   { color: var(--blue); }
.c-red    { color: #DC2626; }
.c-amber  { color: #D97706; }
.c-slate  { color: var(--gray-600); }

.metric-lbl {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--gray-400);
    text-transform: uppercase;
    letter-spacing: 0.07em;
}

/* === TABLE ================================================================ */
.table-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.85rem 1.25rem;
    border-bottom: 1px solid var(--gray-100);
    background: var(--white);
}

.table-info {
    font-size: 0.78rem;
    font-weight: 500;
    color: var(--gray-500);
}

.table-scroll {
    overflow-x: auto;
    overflow-y: auto;
    max-height: 560px;
}

table.ctable {
    width: 100%;
    border-collapse: collapse;
    font-family: 'IBM Plex Sans', sans-serif;
    font-size: 0.81rem;
}

.ctable thead tr {
    background: var(--gray-50);
    position: sticky;
    top: 0;
    z-index: 5;
}

.ctable thead th {
    padding: 0.65rem 1rem;
    text-align: left;
    font-size: 0.68rem;
    font-weight: 600;
    color: var(--gray-500);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    border-bottom: 1px solid var(--gray-200);
    white-space: nowrap;
}

.ctable tbody tr {
    border-bottom: 1px solid var(--gray-100);
    transition: background 0.1s;
}

.ctable tbody tr:hover    { background: #F5F8FF; }
.ctable tbody tr.tr-risk  { background: #FFFDF0; }
.ctable tbody tr.tr-risk:hover { background: #FEF9E0; }

.ctable td {
    padding: 0.8rem 1rem;
    vertical-align: top;
    color: var(--gray-600);
    line-height: 1.45;
}

.td-id {
    font-size: 0.7rem;
    font-weight: 600;
    color: var(--gray-300);
    letter-spacing: 0.05em;
    white-space: nowrap;
}

.td-text {
    max-width: 320px;
    color: var(--gray-900);
    font-size: 0.82rem;
}

.td-action {
    max-width: 220px;
    color: var(--gray-600);
    font-size: 0.8rem;
}

.td-cat {
    font-size: 0.72rem;
    color: var(--gray-500);
    max-width: 150px;
}

.td-pg {
    text-align: center;
    color: var(--gray-400);
    font-size: 0.78rem;
    white-space: nowrap;
}

/* Badges */
.badge {
    display: inline-flex;
    align-items: center;
    gap: 0.25rem;
    padding: 0.18rem 0.55rem;
    border-radius: 20px;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    white-space: nowrap;
    text-transform: uppercase;
}

.bg-high    { background: var(--red-bg);   color: var(--red-fg); }
.bg-medium  { background: var(--amber-bg); color: var(--amber-fg); }
.bg-low     { background: var(--green-bg); color: var(--green-fg); }
.bg-section { background: #E8ECFF; color: #3040B0;
              font-size: 0.66rem; font-weight: 500; text-transform: none; letter-spacing: 0; }

.risk-tag {
    display: inline-flex;
    align-items: center;
    gap: 0.2rem;
    font-size: 0.66rem;
    font-weight: 700;
    color: #DC2626;
    background: #FEE2E2;
    padding: 0.15rem 0.45rem;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    white-space: nowrap;
}

/* Empty-state */
.empty-state {
    padding: 3.5rem 2rem;
    text-align: center;
    color: var(--gray-400);
}

.empty-state .empty-icon { font-size: 2.5rem; margin-bottom: 0.75rem; }
.empty-state .empty-title {
    font-family: 'Sora', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: var(--gray-500);
    margin-bottom: 0.4rem;
}
.empty-state .empty-sub { font-size: 0.83rem; color: var(--gray-400); }

/* === ALERTS =============================================================== */
[data-testid="stAlert"] {
    border-radius: 10px !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-size: 0.85rem !important;
}

/* Success */
[data-testid="stAlert"][data-baseweb="notification"] {
    border-radius: 10px !important;
}

/* === MISC ================================================================= */
hr { border: none; border-top: 1px solid var(--gray-200); margin: 0; }

@media (max-width: 900px) {
    .rfp-headline   { font-size: 2rem; }
    .metrics-row    { grid-template-columns: repeat(2, 1fr); }
    .block-container { padding: 0 1.25rem 3rem !important; }
    .rfp-hero       { padding: 1.75rem 1.75rem 2.2rem; }
}
</style>
""", unsafe_allow_html=True)

# ── API key guard ──────────────────────────────────────────────────────────────
if not os.getenv("ANTHROPIC_API_KEY"):
    st.error("ANTHROPIC_API_KEY not set. Create a .env file from .env.example.")
    st.stop()

# ── Imports (after API key check so errors surface cleanly) ────────────────────
from src.pdf_parser import parse_pdf
from src.sectionizer import label_pages
from src.chunker import chunk_pages
from src.extractor import extract_chunk
from src.schemas import RequirementItem
from src.normalizer import normalize
from src.risk_rules import flag_high_risk
from src.exporter import to_csv

# ── Session state ──────────────────────────────────────────────────────────────
if "final_items" not in st.session_state:
    st.session_state.final_items = None

# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="rfp-hero">
  <div class="rfp-nav">
    <div class="rfp-logo">
      <div class="rfp-logo-mark">📋</div>
      <span class="rfp-logo-name">ComplianceIQ</span>
    </div>
    <span class="rfp-pill">Powered by Claude</span>
  </div>
  <div class="rfp-eyebrow">AI for Government Contracting</div>
  <h1 class="rfp-headline">Extract <span>&amp; manage</span><br>RFP compliance.</h1>
  <p class="rfp-sub">
    Upload any government solicitation PDF and get a structured compliance
    matrix — requirements prioritised, risks flagged, sections labelled —
    in seconds.
  </p>
</div>
""", unsafe_allow_html=True)

# ── Upload card ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="upload-card">
  <div class="upload-card-title">Upload solicitation document</div>
  <div class="upload-card-sub">Supports FAR-based RFPs, commercial solicitations, and SOW documents</div>
</div>
""", unsafe_allow_html=True)

# Streamlit widgets (rendered inside the visual card via CSS adjacency)
uploaded_file = st.file_uploader(
    label="Drop your PDF here",
    type=["pdf"],
    label_visibility="collapsed",
)

run_col, _ = st.columns([1, 5])
with run_col:
    run_btn = st.button("Extract Compliance Matrix", use_container_width=True)

# ── Extraction ─────────────────────────────────────────────────────────────────
if uploaded_file and run_btn:
    st.session_state.final_items = None          # clear previous results

    with st.status("Extracting compliance requirements…", expanded=True) as status:
        st.write("📄 Parsing PDF pages…")
        file_bytes = uploaded_file.read()
        pages = parse_pdf(file_bytes)
        pages = label_pages(pages)
        chunks = chunk_pages(pages)
        st.write(f"✓ {len(pages)} pages → {len(chunks)} chunks")

        raw_items: list[dict] = []
        for i, chunk in enumerate(chunks, 1):
            st.write(
                f"🔍 Chunk {i}/{len(chunks)} — "
                f"**{chunk['section_label']}** "
                f"(pages {chunk['start_page']}–{chunk['end_page']})"
            )
            raw_items.extend(extract_chunk(chunk))

        st.write("⚙️ Validating and deduplicating…")
        validated: list[RequirementItem] = []
        for item in raw_items:
            try:
                validated.append(RequirementItem(**item))
            except Exception:
                continue

        validated = flag_high_risk(validated)
        final_items = normalize(validated)
        st.session_state.final_items = final_items

        n = len(final_items)
        status.update(
            label=f"✓ Done — {n} requirement{'s' if n != 1 else ''} extracted",
            state="complete",
            expanded=False,
        )

# ── Results ────────────────────────────────────────────────────────────────────
final_items = st.session_state.final_items

if final_items is not None:
    if not final_items:
        st.warning("No requirements were found in the uploaded document.")
    else:
        # --- Metrics -------------------------------------------------------
        total      = len(final_items)
        high_risk  = sum(1 for r in final_items if r.is_high_risk)
        high_pri   = sum(1 for r in final_items if r.priority == "High")
        n_sections = len({r.section_label for r in final_items
                          if r.section_label != "Unknown"})

        st.markdown(f"""
        <div class="metrics-row">
          <div class="metric-card">
            <div class="metric-val c-blue">{total}</div>
            <div class="metric-lbl">Requirements</div>
          </div>
          <div class="metric-card">
            <div class="metric-val c-red">{high_risk}</div>
            <div class="metric-lbl">High Risk</div>
          </div>
          <div class="metric-card">
            <div class="metric-val c-amber">{high_pri}</div>
            <div class="metric-lbl">High Priority</div>
          </div>
          <div class="metric-card">
            <div class="metric-val c-slate">{n_sections}</div>
            <div class="metric-lbl">Sections</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # --- Tabs ----------------------------------------------------------
        tab_full, tab_risk = st.tabs([
            f"Full Matrix  ({total})",
            f"⚠ High-Risk  ({high_risk})",
        ])

        def _escape(s) -> str:
            return _html.escape(str(s)) if s else ""

        def build_table(items: list[RequirementItem]) -> str:
            PRI_CLS = {"High": "bg-high", "Medium": "bg-medium", "Low": "bg-low"}
            rows = []
            for r in items:
                pcls  = PRI_CLS.get(r.priority, "bg-medium")
                sec   = _escape(r.section_label) if r.section_label != "Unknown" else "—"
                risk  = '<span class="risk-tag">⚠ Risk</span>' if r.is_high_risk else ""
                trcls = "tr-risk" if r.is_high_risk else ""
                rows.append(f"""
                <tr class="{trcls}">
                  <td class="td-id">{_escape(r.requirement_id)}</td>
                  <td><span class="badge {pcls}">{_escape(r.priority)}</span></td>
                  <td>{risk}</td>
                  <td><span class="badge bg-section">{sec}</span></td>
                  <td class="td-pg">{r.page_number}</td>
                  <td class="td-text">{_escape(r.requirement_text)}</td>
                  <td class="td-action">{_escape(r.response_action) or '—'}</td>
                  <td class="td-cat">{_escape(r.category)}</td>
                </tr>""")
            return f"""
            <div class="table-toolbar">
              <span class="table-info">{len(items)} requirement{'s' if len(items) != 1 else ''}</span>
            </div>
            <div class="table-scroll">
              <table class="ctable">
                <thead><tr>
                  <th>ID</th><th>Priority</th><th>Risk</th><th>Section</th>
                  <th>Page</th><th>Requirement</th><th>Response Action</th><th>Category</th>
                </tr></thead>
                <tbody>{"".join(rows)}</tbody>
              </table>
            </div>"""

        EMPTY = """
        <div class="empty-state">
          <div class="empty-icon">✅</div>
          <div class="empty-title">No high-risk items</div>
          <div class="empty-sub">All extracted requirements passed the risk check.</div>
        </div>"""

        with tab_full:
            st.markdown(build_table(final_items), unsafe_allow_html=True)
            st.markdown("<div style='padding:0.85rem 1.25rem;border-top:1px solid var(--gray-100)'>",
                        unsafe_allow_html=True)
            st.download_button(
                label="⬇ Download CSV",
                data=to_csv(final_items),
                file_name="compliance_matrix.csv",
                mime="text/csv",
            )
            st.markdown("</div>", unsafe_allow_html=True)

        with tab_risk:
            hi = [r for r in final_items if r.is_high_risk]
            if hi:
                st.markdown(build_table(hi), unsafe_allow_html=True)
                st.markdown("<div style='padding:0.85rem 1.25rem;border-top:1px solid var(--gray-100)'>",
                            unsafe_allow_html=True)
                st.download_button(
                    label="⬇ Download High-Risk CSV",
                    data=to_csv(hi),
                    file_name="high_risk_requirements.csv",
                    mime="text/csv",
                    key="dl_risk",
                )
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.markdown(EMPTY, unsafe_allow_html=True)
