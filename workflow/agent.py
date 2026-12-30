from google.adk.workflow import Workflow, JoinNode, START
from jd_analyst.agent import create_jd_agent
from resume_analyst.agent import create_resume_agent
from match_assessor.agent import create_match_assessor
from improvement_agent.agent import create_improvement_agent
from google.adk.models.google_llm import Gemini

analysis_ready = JoinNode(
    name="analysis_ready",
    description="Manages flow of data and control between agents."
)

def create_workflow(model: Gemini):
    jd_analyst = create_jd_agent(model)
    resume_analyst = create_resume_agent(model) 
    match_assessor = create_match_assessor(model)
    improvement_agent = create_improvement_agent(model)
    
    return Workflow(
        name="interview_assist",
        edges=[
            (START, (jd_analyst, resume_analyst)),
            ((jd_analyst, resume_analyst), analysis_ready, match_assessor),
            (match_assessor, improvement_agent)
        ]
    )
