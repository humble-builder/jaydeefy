from typing import Literal
from pydantic import BaseModel, Field
from shared.schemas import Uncertainty

class SkillEvidence(BaseModel):
    name: str = Field(description="Name of the skill")
    evidence_type: Literal["explicit", "inferred"]
    reason: str

class ExperienceDuration(BaseModel):
    applies_to: str
    stated_duration: str
    source_text: str

class InvolvementDepth(BaseModel):
    context: Literal["professional", "personal_project", "coursework", "open_source", "unspecified"] = Field(description="Where the experience came from")
    environment: Literal["local", "development", "testing_staging", "production", "unspecified"] = Field(description="Where the work ran")
    project_stage: Literal["conceptual_learning", "poc", "prototype", "operational", "unspecified"] = Field(description="Maturity of the work")
    reason: str

class ResumeEvidence(BaseModel):
    evidence_id: str
    resume_excerpt: str = Field(description="Exact supporting text copied from the resume")
    depth_of_involvement: InvolvementDepth
    technical_skills: list[SkillEvidence]
    duration: list[ExperienceDuration]
    uncertainty: Uncertainty

class ResumeAnalysis(BaseModel):
    evidence: list[ResumeEvidence]