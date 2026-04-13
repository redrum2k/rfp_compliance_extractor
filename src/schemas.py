from typing import Optional, Literal
from pydantic import BaseModel, Field, field_validator


ALLOWED_CATEGORIES = [
    "Submission / Formatting",
    "Technical",
    "Management / Staffing",
    "Past Performance",
    "Security / Compliance",
    "Pricing / Contract Admin",
    "Evaluation Criteria",
    "Deliverables / Schedule",
    "Attachments / Certifications",
    "Other",
]

ALLOWED_PRIORITIES = ["High", "Medium", "Low"]


class RequirementItem(BaseModel):
    requirement_id: str = ""
    requirement_text: str
    category: str
    section_label: str = "Unknown"
    page_number: int
    evidence_snippet: str = ""
    priority: Literal["High", "Medium", "Low"] = "Medium"
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    response_action: str = ""
    owner: Optional[str] = None
    status: str = "Not Started"
    is_high_risk: bool = False

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        if v not in ALLOWED_CATEGORIES:
            return "Other"
        return v

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, v: str) -> str:
        if v not in ALLOWED_PRIORITIES:
            return "Medium"
        return v
