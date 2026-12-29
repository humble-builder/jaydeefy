from google.adk.agents.callback_context import CallbackContext
from .schemas import ResumeAnalysis
from .validator import validate_or_raise
import logging

def validate_resume_output(callback_context: CallbackContext) -> None:
    logger = logging.getLogger(__name__)
    # content = callback_context.user_content
    source_resume = callback_context.state["resume_text"]

    if source_resume is None or not source_resume:
        raise ValueError("Source Resume content is missing !!")

    # for part in content.parts:
    #     if part.text:
    #         source_resume += part.text

    if not source_resume.strip():
        raise ValueError("Source Resume text is missing !!")

    raw_output = callback_context.state.get("resume_analysis")

    if raw_output is None:
        raise ValueError("Resume analysis is not generated !!")

    analysis = ResumeAnalysis.model_validate(raw_output)
    
    validate_or_raise(analysis, source_resume)
    logger.info("Resume output validation passed")

    callback_context.state["validated_resume_analysis"] = analysis.model_dump()

    return