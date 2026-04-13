import io
import pandas as pd
from src.schemas import RequirementItem

# Column order for export — more readable than model_dump() default order
EXPORT_COLUMNS = [
    "requirement_id",
    "priority",
    "is_high_risk",
    "section_label",
    "page_number",
    "category",
    "requirement_text",
    "evidence_snippet",
    "confidence",
    "response_action",
    "owner",
    "status",
]


def to_csv(items: list[RequirementItem]) -> str:
    """Convert a list of RequirementItem to a CSV string."""
    records = [r.model_dump() for r in items]
    df = pd.DataFrame(records)
    # Reorder columns, include any extras not in EXPORT_COLUMNS at the end
    ordered_cols = [c for c in EXPORT_COLUMNS if c in df.columns]
    remaining = [c for c in df.columns if c not in ordered_cols]
    df = df[ordered_cols + remaining]
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    return buffer.getvalue()
