from collections import Counter
from typing import Literal

from pydantic import BaseModel, Field, model_validator

class EvidenceExcerpt(BaseModel):
    source: Literal["jd", "resume"]
    source_id: str
    excerpt: str

    @model_validator(mode="after")
    def validate_excerpt(self) -> "EvidenceExcerpt":
        if not self.source_id.strip():
            raise ValueError("source_id must not be blank")
        if not self.excerpt.strip():
            raise ValueError("excerpt must not be blank")
        return self

class FeedbackDetail(BaseModel):
    feedback_text: str
    evidence_excerpts: list[EvidenceExcerpt] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_feedback_text(self) -> "FeedbackDetail":
        if not self.feedback_text.strip():
            raise ValueError("feedback_text must not be blank")
        return self

class Suggestion(BaseModel):
    suggestion_id: str
    reason: str = Field(description="Reason for the provided suggestion or clarification")
    candidate_suggestion: FeedbackDetail|None = Field(description="Improvement scope suggested to the candidate")
    recruiter_clarification: FeedbackDetail|None = Field(description="Clarification needed from the recruiter")
    possible_gap: FeedbackDetail|None = Field(description="Resume evidence gap or explicit JD-resume mismatch")

    @model_validator(mode="after")
    def validate_content(self) -> "Suggestion":
        if not self.suggestion_id.strip():
            raise ValueError("suggestion_id must not be blank")
        if not self.reason.strip():
            raise ValueError("reason must not be blank")

        destinations = (
            self.candidate_suggestion,
            self.recruiter_clarification,
            self.possible_gap,
        )
        populated = sum(value is not None for value in destinations)
        if populated != 1:
            raise ValueError("exactly one suggestion destination must be populated")
        return self

class Improvement(BaseModel):
    assessment_id: str
    improvement: list[Suggestion] = Field(description="Suggestions, recruiter clarifications, or possible gaps for this assessment")

    @model_validator(mode="after")
    def validate_content(self) -> "Improvement":
        if not self.assessment_id.strip():
            raise ValueError("assessment_id must not be blank")
        if not self.improvement:
            raise ValueError("improvement must contain at least one suggestion")
        return self

class Feedback(BaseModel):
    feedback: list[Improvement]

    @model_validator(mode="after")
    def validate_unique_ids(self) -> "Feedback":
        assessment_ids = [entry.assessment_id for entry in self.feedback]
        duplicate_assessment_ids = [
            value for value, count in Counter(assessment_ids).items() if count > 1
        ]
        if duplicate_assessment_ids:
            raise ValueError(f"feedback has duplicate assessment IDs: {duplicate_assessment_ids}")

        suggestion_ids = [
            suggestion.suggestion_id
            for entry in self.feedback
            for suggestion in entry.improvement
        ]
        duplicate_suggestion_ids = [
            value for value, count in Counter(suggestion_ids).items() if count > 1
        ]
        if duplicate_suggestion_ids:
            raise ValueError(f"feedback has duplicate suggestion IDs: {duplicate_suggestion_ids}")
        return self
