# jaydeefy

Prototype for comparing a job description with resume evidence. The JD Analyst and Resume Analyst run in parallel, then the Match Assessor and Improvement Agent produce grounded feedback in a downloadable report.

## Current workflow

```text
JD text or file → JD Analyst ─────┐
                                  ├→ JoinNode → Match Assessor → Improvement Agent → DOCX
Resume file → Resume Analyst ────┘
```

The JD Analyst and Resume Analyst validate their structured outputs before publishing them to workflow state. The Match Assessor compares that evidence; the Improvement Agent adds resume suggestions, recruiter clarifications, and possible gaps.

## Local setup

From the project root, create a virtual environment and install the pinned runtime packages:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create the local environment file from the example:

```powershell
Copy-Item api\.env.example api\.env
```

Set `ADK_MODEL` in `api/.env`. The Gemini API key is supplied per request through the `X-Google-API-Key` header; it is not read from the env file. Keep `api/.env` private; it is ignored by Git.

Start the API from the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to try `POST /assess`. In Swagger, use **Authorize** to provide your `X-Google-API-Key` header.

## Assessment inputs and output

`POST /assess` accepts `multipart/form-data`:

- `resume_file` is required and must be PDF or DOCX.
- Provide exactly one JD input: `jd_text` or `jd_file`.
- `jd_file`, when used, must be PDF or DOCX.
- `X-Google-API-Key` is required.

PDF text is extracted with `pypdf`; DOCX content is extracted with `python-docx`, including paragraphs and tables in document order. Scanned PDFs without extractable text are not supported. Unsupported file types and files with no extractable text are rejected.

The endpoint returns a downloadable DOCX report with three sections: **Candidate Suggestions (from resume)**, **Recruiter Clarifications (from job description)**, and **Possible Gaps**. Feedback items include exact cited excerpts with source IDs. The prototype uses an in-memory ADK session service.

## Project layout

- `jd_analyst/` — JD extraction schema, instructions, callbacks, and validation.
- `resume_analyst/` — resume evidence schema, instructions, callbacks, and validation.
- `match_assessor/` — comparison schema, instructions, callbacks, and validation.
- `improvement_agent/` — grounded feedback schema, instructions, callbacks, and validation.
- `workflow/` — parallel analysis, join, match assessment, then improvement feedback.
- `api/` — FastAPI endpoint, request service, document parsing, and DOCX report builder.
- `engineering-journal.md` — design decisions and implementation notes.
