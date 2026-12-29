from google.adk.agents.callback_context import CallbackContext
from .schemas import JDAnalysis
from .validator import validate_or_raise
import logging

def validate_jd_output(callback_context: CallbackContext) -> None:
    logger = logging.getLogger(__name__)
    # content = callback_context.user_content
    source_jd = callback_context.state["jd_text"]

    if source_jd is None or not source_jd:
        raise ValueError("Source JD content is missing !!")

    # for part in content.parts:
    #     if part.text:
    #         source_jd += part.text

    if not source_jd.strip():
        raise ValueError("Source JD text is missing !!")

    raw_output = callback_context.state["jd_analysis"]
    analysis = JDAnalysis.model_validate(raw_output)

    validate_or_raise(analysis, source_jd)
    logger.info("JD output validation passed")

    callback_context.state["validated_jd_analysis"] = analysis.model_dump()

    return