from typing import Literal
from pydantic import BaseModel, Field
from shared.schemas import Uncertainty

class JDItem(BaseModel):
    item_id: str
    description: str
    jd_excerpt: str = Field(description="Exact supporting text copied from the job description")
    related_item_ids: list[str] = Field(default_factory=list)
    uncertainty: Uncertainty

class ExperienceRequirement(JDItem):
    duration_text: str
    applies_to: str
    importance: Literal["required", "preferred", "good_to_have", "unspecified"]

class JDAnalysis(BaseModel):
    job_title: str|None
    responsibilities: list[JDItem]
    required: list[JDItem]
    preferred: list[JDItem]
    good_to_have: list[JDItem]
    experience_requirements: list[ExperienceRequirement]
    uncertain_requirements: list[JDItem]

