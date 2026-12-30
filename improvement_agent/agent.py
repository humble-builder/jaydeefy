from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini

from .callbacks import validate_improvement_output
from .instructions import IMPROVEMENT_AGENT_INSTRUCTION
from .schemas import Feedback


def create_improvement_agent(model: Gemini) -> Agent:
    return Agent(
        name="improvement_agent",
        model=model,
        description="Creates evidence-grounded resume suggestions, recruiter clarifications, and possible-gap notes.",
        instruction=(
            IMPROVEMENT_AGENT_INSTRUCTION
            + "\nValidated JD Analysis:\n{validated_jd_analysis}"
            + "\nValidated Resume Analysis:\n{validated_resume_analysis}"
            + "\nValidated Match Assessment:\n{validated_match_assessment}"
        ),
        include_contents="none",
        output_schema=Feedback,
        output_key="improvement_feedback",
        after_agent_callback=validate_improvement_output,
    )
