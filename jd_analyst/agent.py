import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / "api" / ".env")

from google.adk.agents import Agent
from .instructions import JD_ANALYST_INSTRUCTION
from .schemas import JDAnalysis
from .callbacks import validate_jd_output

root_agent = Agent(
    name="jd_analyst",
    model=os.environ["ADK_MODEL"],
    description="Analyzes job descriptions and extracts requirements into structured output.",
    instruction=JD_ANALYST_INSTRUCTION + "\nJD to analyze :\n{jd_text}",
    include_contents="none",
    output_schema=JDAnalysis,
    output_key="jd_analysis",
    after_agent_callback=validate_jd_output
)
