import asyncio, logging, os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Form, File, UploadFile, Security
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from fastapi.security import APIKeyHeader
from .schemas import AssessmentRequest
from .service import assess as run_assessment
from .helper import DocumentParser
from .report import build_feedback_report

app = FastAPI(title="jaydeefy")
parser = DocumentParser()
logger = logging.getLogger(__name__)
load_dotenv(Path(__file__).resolve().parents[1] / "api" / ".env")
DOCX_MEDIA_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

google_api_key_header = APIKeyHeader(
    name="X-Google-API-Key",
    auto_error=False,
)

@app.post(
    "/assess",
    summary="Assess resume against JD",
    description="Assesses resume evidence against a job description and downloads grouped feedback.",
    tags=["assessment"],
    response_class=StreamingResponse,
    response_model=None,
    responses={
        200: {
            "content": {
                DOCX_MEDIA_TYPE: {
                    "schema": {"type": "string", "format": "binary"}
                }
            }
        }
    },
)
async def assess_endpoint(
    gemini_api_key: str | None = Security(google_api_key_header),
    jd_text: str = Form("", description="Job description as raw text"),
    jd_file: UploadFile=File(None, description="PDF or DOCX file for the JD if available"),
    resume_file: UploadFile=File(description="PDF or DOCX file for your resume")
) -> StreamingResponse:

    header_key = gemini_api_key if gemini_api_key and gemini_api_key.strip() else None
    env_key = os.getenv("GOOGLE_API_KEY")
    env_key = env_key if env_key and env_key.strip() else None

    logger.info(
        "Assessment request reached endpoint; header_key_present=%s; env_key_present=%s",
        bool(header_key),
        bool(env_key),
    )

    resolved_api_key = header_key or env_key
    if not resolved_api_key:
        raise HTTPException(status_code=403, detail="Please provide a gemini api key")

    logger.info("Gemini API key source selected: %s", "header" if header_key else "environment")

    has_jd_text = bool(jd_text and jd_text.strip())
    has_jd_file = bool(jd_file and jd_file.filename)
    job_description = ""
    user_resume = ""

    if not has_jd_text and not has_jd_file:
        raise HTTPException(status_code=400, detail="Please provide a job description to proceed further")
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
            result = await run_assessment(request, resolved_api_key)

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
        try:
            report = await run_in_threadpool(build_feedback_report, result)
        except Exception as exc:
            logger.exception("Feedback report generation failed")
            raise HTTPException(status_code=500, detail="Assessment report could not be generated.") from exc

        return StreamingResponse(
            report,
            media_type=DOCX_MEDIA_TYPE,
            headers={
                "Content-Disposition": 'attachment; filename="jaydeefy-improvement-suggestions.docx"'
            },
        )
