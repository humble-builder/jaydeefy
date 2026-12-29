import asyncio, logging
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional
from fastapi import FastAPI, HTTPException, Form, File, UploadFile
from .schemas import AssessmentRequest
from .service import assess as run_assessment
from match_assessor.schemas import MatchAnalysis
from .helper import DocumentParser

app = FastAPI(title="jaydeefy")
parser = DocumentParser()
logger = logging.getLogger(__name__)
load_dotenv(Path(__file__).resolve().parents[1] / "api" / ".env")

@app.post(
    "/assess",
    summary="Assess resume against JD",
    description="Evaluates how well a candidate's resume demonstrates the requirements in a job description.",
    response_model=MatchAnalysis
)
async def assess_endpoint(
    jd_text: str = Form("", description="Job description as raw text"),
    jd_file: UploadFile=File(None, description="PDF or DOCX file for the JD if available"),
    resume_file: UploadFile=File(description="PDF or DOCX file for your resume")
) -> MatchAnalysis:

    has_jd_text = bool(jd_text and jd_text.strip())
    has_jd_file = bool(jd_file and jd_file.filename)
    job_description = ""
    user_resume = ""

    if not has_jd_text and not has_jd_file:
        raise HTTPException(status_code=400, detail="Require job description to proceed further")
    if has_jd_text and has_jd_file:
        raise HTTPException(status_code=400, detail="Please provide only one; either a text or a file")
    if jd_file:
        job_description = await parser.parse_document(jd_file)
    elif jd_text:
        job_description = jd_text
    user_resume = await parser.parse_document(resume_file)

    try:
        request = AssessmentRequest(jd_text=job_description, resume_text=user_resume)
        async with asyncio.timeout(120):
            result = await run_assessment(request)

    except TimeoutError as exc:
        raise HTTPException(status_code=504, detail="Assessment timed out!! Please try again.")
    except Exception as exc:
        status = getattr(exc, "status_code", None)
        if status is None:
            status = getattr(exc, "code", None)
        if status == 503 or status == 429:
            logger.warning("Model service unavailable; provider_status=%s", status)
            raise HTTPException(status_code=503, detail="Model service temporarily unavailable!! Please try again after sometime.")
        else:
            logger.exception("Assessment execution failed")
            raise HTTPException(status_code=500, detail="Assessment could not be completed!!")
    else:
        return result
