import logging

from google.adk.agents.callback_context import CallbackContext
from jd_analyst.schemas import JDAnalysis
from match_assessor.schemas import MatchAnalysis
from resume_analyst.schemas import ResumeAnalysis
from .schemas import Feedback
from .validator import validate_or_raise


logger = logging.getLogger(__name__)


def validate_improvement_output(callback_context: CallbackContext) -> None:
    """Validate improvement feedback against the validated match assessment."""
    state = callback_context.state
    raw_match = state.get("validated_match_assessment")
    if raw_match is None:
        raise ValueError("Validated match assessment is missing")

    raw_jd = state.get("validated_jd_analysis")
    if raw_jd is None:
        raise ValueError("Validated JD analysis is missing")

    raw_resume = state.get("validated_resume_analysis")
    if raw_resume is None:
        raise ValueError("Validated resume analysis is missing")

    raw_feedback = state.get("improvement_feedback")
    if raw_feedback is None:
        raise ValueError("Improvement feedback is not generated")

    match_analysis = MatchAnalysis.model_validate(raw_match)
    jd_analysis = JDAnalysis.model_validate(raw_jd)
    resume_analysis = ResumeAnalysis.model_validate(raw_resume)
    feedback = Feedback.model_validate(raw_feedback)
    validate_or_raise(feedback, match_analysis, jd_analysis, resume_analysis)

    state["validated_improvement_feedback"] = feedback.model_dump()
    logger.info("Improvement feedback validation passed")
