from google.adk.models.google_llm import Gemini
from google.adk.agents import Agent
from .instructions import MATCH_ASSESSOR_INSTRUCTION
from .schemas import MatchAnalysis
from .callbacks import validate_match_output

def create_match_assessor(model: Gemini):
    return Agent(
        name="match_assessor",
        model=model,
        description="Creates an assessment of the JD Items compared to the Resume Evidences.",
        instruction=MATCH_ASSESSOR_INSTRUCTION + "\nJD Analysis : \n{validated_jd_analysis} \n\n Resume Analysis : \n{validated_resume_analysis}",
        include_contents="none",
        output_schema=MatchAnalysis,
        output_key="match_assessment",
        after_agent_callback=validate_match_output,
    )
