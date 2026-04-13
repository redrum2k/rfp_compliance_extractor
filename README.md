# RFP Compliance Extractor

Extracts structured compliance requirements from government RFP/solicitation PDFs using Claude (Anthropic API).

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## Run

```bash
streamlit run app.py
```

## Output columns

requirement_id, priority, is_high_risk, section_label, page_number, category, requirement_text, evidence_snippet, confidence, response_action, owner, status

## Configuration

Set in `.env`:
- `ANTHROPIC_API_KEY` — your Anthropic API key (required)
- `MODEL_NAME` — Claude model to use (default: claude-3-5-haiku-latest)
- `CHUNK_SIZE` — pages per extraction chunk (default: 5, reduce to 3 for very dense PDFs)
