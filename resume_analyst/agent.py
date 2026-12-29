from google.adk.models.google_llm import Gemini
from google.adk.agents import Agent
from .instructions import RESUME_ANALYST_INSTRUCTION
from .schemas import ResumeAnalysis
from .callbacks import validate_resume_output


def create_resume_agent(model: Gemini):
    return Agent(
        name="resume_analyst",
        model=model,
        description="Analyzes resume and extracts experiences and skills into structured output.",
        instruction=RESUME_ANALYST_INSTRUCTION + "\nResume to analyze :\n{resume_text}",
        include_contents="none",
        output_schema=ResumeAnalysis,
        output_key="resume_analysis",
        after_agent_callback=validate_resume_output
    )
