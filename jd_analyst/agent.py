from google.adk.models.google_llm import Gemini
from google.adk.agents import Agent
from .instructions import JD_ANALYST_INSTRUCTION
from .schemas import JDAnalysis
from .callbacks import validate_jd_output


def create_jd_agent(model: Gemini):
    return Agent(
        name="jd_analyst",
        model=model,
        description="Analyzes job descriptions and extracts requirements into structured output.",
        instruction=JD_ANALYST_INSTRUCTION + "\nJD to analyze :\n{jd_text}",
        include_contents="none",
        output_schema=JDAnalysis,
        output_key="jd_analysis",
        after_agent_callback=validate_jd_output
    )
