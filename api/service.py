import os
from pathlib import Path
from dotenv import load_dotenv
from match_assessor.schemas import MatchAnalysis
from .schemas import AssessmentRequest
from workflow.agent import create_workflow
from google.genai import types, Client
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.models.google_llm import Gemini

load_dotenv(Path(__file__).resolve().parents[1] / "api" / ".env")

async def assess(request: AssessmentRequest, gemini_api_key: str) -> MatchAnalysis:

    client = Client(api_key=gemini_api_key, enterprise=False)
    model = Gemini(model=os.environ["ADK_MODEL"], client=client)
    workflow = create_workflow(model)
    session_service = InMemorySessionService()

    runner = Runner(
        app_name="jaydeefy",
        node=workflow,
        session_service=session_service
    )

    session = await session_service.create_session(
        app_name="jaydeefy",
        user_id="local_user",
        state=request.model_dump()
    )

    message = types.Content(
        role="user",
        parts=[types.Part(text="Run the assessment")]
    )

    async for event in runner.run_async(
        user_id=session.user_id,
        session_id=session.id,
        new_message=message
    ):
        pass

    final_session = await session_service.get_session(
        app_name="jaydeefy",
        user_id=session.user_id,
        session_id=session.id
    )

    if final_session is None:
        raise ValueError(f"Session not found for user {session.user_id}")
    
    raw_output = final_session.state.get("validated_match_assessment")
    if raw_output is None:
        raise ValueError("Match assessment is not generated for given jd and resume")
    
    return MatchAnalysis.model_validate(raw_output)

