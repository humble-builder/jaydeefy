from __future__ import annotations
from pydantic import BaseModel, field_validator

class AssessmentRequest(BaseModel):
    jd_text: str
    resume_text: str

    @field_validator("jd_text", "resume_text")
    @classmethod
    def validate_emptiness(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text must not be empty or whitespace only")
        return value
    
    
