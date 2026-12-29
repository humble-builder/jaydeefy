import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / "api" / ".env")

from google.adk.agents import Agent
from .instructions import RESUME_ANALYST_INSTRUCTION
from .schemas import ResumeAnalysis
from .callbacks import validate_resume_output


root_agent = Agent(
    name="resume_analyst",
    model=os.environ["ADK_MODEL"],
    description="Analyzes resume and extracts experiences and skills into structured output.",
    instruction=RESUME_ANALYST_INSTRUCTION + "\nResume to analyze :\n{resume_text}",
    include_contents="none",
    output_schema=ResumeAnalysis,
    output_key="resume_analysis",
    after_agent_callback=validate_resume_output
)
