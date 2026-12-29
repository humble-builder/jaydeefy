# jaydeefy

Prototype for comparing a job description with resume evidence. Two ADK agents analyze the inputs in parallel, then a match assessor produces requirement-level findings.

## Current workflow

```text
JD text or file → JD Analyst ───────┐
                                    ├→ JoinNode → Match Assessor → MatchAnalysis
Resume file → Resume Analyst ───────┘
```

The JD Analyst and Resume Analyst validate their structured outputs before publishing validated state. The Match Assessor references JD item IDs and resume evidence IDs; its validator checks those references and the assessment labels.

## Local setup

From the project root, create a virtual environment and install the runtime packages:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install google-adk fastapi uvicorn python-multipart docling python-dotenv
```

Create the local environment file from the example:

```powershell
Copy-Item api\.env.example api\.env
```

Edit `api/.env` and replace `GOOGLE_API_KEY` with your key. Keep `api/.env` private; it is ignored by Git. The current model is configured through `ADK_MODEL`.

Start the API from the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn api.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to try `POST /assess`.

## Assessment inputs

`POST /assess` accepts `multipart/form-data`:

- `resume_file` is required and must be PDF or DOCX.
- Provide exactly one JD input: `jd_text` or `jd_file`.
- `jd_file`, when used, must be PDF or DOCX.
- Docling extracts document text before the request is normalized to `AssessmentRequest` and sent to the ADK workflow.

The endpoint returns a `MatchAnalysis`. Unsupported file types are rejected. The prototype uses an in-memory ADK session service and does not yet implement user-specific BYOK credentials.

## Project layout

- `jd_analyst/` — JD extraction schemas, instructions, callbacks, and validation.
- `resume_analyst/` — resume evidence schemas, instructions, callbacks, and validation.
- `match_assessor/` — comparison schema, instructions, callbacks, and validation.
- `workflow/` — parallel analysis, join, then assessment.
- `api/` — FastAPI endpoint, text normalization, and document parsing.
- `engineering-journal.md` — design decisions and implementation notes.
