import logging

from google.adk.agents.callback_context import CallbackContext
from jd_analyst.schemas import JDAnalysis
from resume_analyst.schemas import ResumeAnalysis
from .schemas import MatchAnalysis
from .validator import validate_or_raise


logger = logging.getLogger(__name__)


def validate_match_output(callback_context: CallbackContext) -> None:
    """Validate against the exact analyst results supplied to the assessor."""
    state = callback_context.state
    jd_analysis = JDAnalysis.model_validate(state["validated_jd_analysis"])
    resume_analysis = ResumeAnalysis.model_validate(state["validated_resume_analysis"])

    raw_output = state.get("match_assessment")
    if raw_output is None:
        raise ValueError("Match assessment is not generated !!")

    assessment = MatchAnalysis.model_validate(raw_output)

    validate_or_raise(assessment, jd_analysis, resume_analysis)
    state["validated_match_assessment"] = assessment.model_dump()
    logger.info("Match assessment validation passed")
