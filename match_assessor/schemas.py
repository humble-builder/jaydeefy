from pydantic import BaseModel, Field
from typing import Literal

class RequirementAssessment(BaseModel):
    assessment_id: str
    requirement_ids: list[str]
    evidence_ids:list[str]
    assessment_label: Literal[
        "demonstrated",
        "partially_demonstrated",
        "clarification_needed",
        "not_demonstrated",
        "explicit_mismatch",
    ]
    reason: str = Field(description="Explains the label using the requirement and evidence")
    uncertainty_level: Literal["low", "medium", "high"]
    clarification_question: str|None
    clarification_recipient: Literal["candidate","recruiter"]|None

class MatchAnalysis(BaseModel):
    assessments: list[RequirementAssessment]
