from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / "api" / ".env")

from google.adk.workflow import Workflow, JoinNode, START
from jd_analyst.agent import root_agent as jd_analyst
from resume_analyst.agent import root_agent as resume_analyst
from match_assessor.agent import root_agent as match_assessor

analysis_ready = JoinNode(
    name="analysis_ready",
    description="Manages flow of data and control between agents."
)

root_agent = Workflow(
    name="interview_assist",
    edges=[
        (START, (jd_analyst, resume_analyst)),
        ((jd_analyst, resume_analyst), analysis_ready, match_assessor)
    ]
)
