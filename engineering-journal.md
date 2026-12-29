# jaydeefy — engineering journal

> Interview Assist · Prototype implementation and design notes
>
> Aim → compare a JD with resume evidence, explain the findings, and help the candidate improve the resume with a readable downloadable report.
> Target role → AI / GenAI engineer.

## The big picture

```text
Job description → JD Analyst ───────┐
                                  ├→ Match Assessor → requirement-level findings
Resume ────────→ Resume Analyst ────┘
```

→ First two agents work independently, in parallel.
→ They communicate through structured outputs.
→ Current endpoint returns structured match findings.
→ The next product step is an Improvement Agent that gives evidence-grounded, honest resume suggestions and a downloadable report.
→ Clarification questions stay in the report; this prototype does not add an interactive follow-up UI.

**Remember:** assess what the resume demonstrates. Missing evidence ≠ missing ability.

---

## 01 / Job Description Analyst

**Job →** extract what the employer actually asks for.

### Six buckets

1. **Responsibilities** → what the person will do.
2. **Required** → explicit must-haves.
3. **Preferred** → explicitly preferred qualifications.
4. **Good to have** → “a plus”, “a bonus”, optional extras.
5. **Experience requirements** → years + associated skill/domain + required/optional status.
6. **Uncertain requirements** → unclear wording, importance, or thresholds.

### Each extracted item carries

- `item_id` → unique reference.
- `description` → concise interpretation.
- `jd_excerpt` → exact source text.
- `related_item_ids` → links to related/overlapping entries.
- `uncertainty` → level + reason + clarification question when needed.

Experience entries also preserve the stated duration and what it applies to.

### Margin notes ✎

→ Don't invent requirements from the job title.
→ Empty category = “not explicitly specified”.
→ Preferred and good-to-have stay separate to preserve the JD wording.
→ A duration can belong to a required skill: link the entries, don't count twice.
→ Keep known information even when another part is unclear.

**Example:** “Strong Python skills required.”

- Required → Python skills.
- Uncertain → what does “strong” mean?
- Link both entries to the same underlying requirement.

---

## 02 / Resume Analyst

**Job →** extract supported experience, including personal projects and learning.

### Six fields per extract

1. `evidence_id`
   → unique reference.
2. `resume_excerpt`
   → exact supporting text.
3. `depth_of_involvement`
   → evidence-backed description of involvement + context.
4. `technical_skills`
   → skills related to this excerpt; distinguish explicit mentions from inference.
5. `duration`
   → stated/calculated duration + supporting dates + scope: role, project, or skill.
6. `uncertainty`
   → level + reason + clarification question when needed.

### Depth of involvement — examples

- Studied RAG through coursework.
- Followed a guided RAG implementation.
- Independently built a personal RAG application.
- Maintained a production RAG service professionally.

**Design choice:** context and depth mean different things, but we keep them together in one descriptive field.

### Duration — easy trap!

> Two years in a role mentioning Python ≠ proof of two years using Python.

→ Calculate only what the dates actually support.
→ Role duration and skill duration must stay distinguishable.
→ Personal projects can have durations too, if dates are available.
→ Unknown duration ≠ zero experience.
→ One dated job does not establish total career experience with a skill.

### Margin notes ✎

→ Personal learning is valid evidence.
→ Don't assume independent implementation from “built a chatbot”.
→ Don't assume deployed = production, or professional = production ownership.
→ If context or depth isn't stated, preserve that uncertainty.

---

## Shared note / uncertainty

**Low** → explicit support; little ambiguity.

**Medium** → core information is clear; an important detail is missing or ambiguous.

**High** → interpretation depends heavily on assumptions or conflicting statements.

**What it measures:** uncertainty in interpreting the text.

**What it does not measure:** candidate competence or whether a claim has been independently verified.

JD distinction:

- Uncertain requirements = a bucket for ambiguous requirements.
- Uncertainty metadata = can appear on any extracted item.

---

## 03 / Match Assessor

**Job →** compare one JD requirement against relevant resume evidence.

### Final six fields ✓

1. `requirement_ids` → one or more JD `item_id` references; equivalent JD items can be grouped.
2. `evidence_ids` → references resume evidence; zero, one, or many IDs.
3. `assessment_label` → result for this requirement.
4. `reason` → short justification for assigning that label.
5. `uncertainty_level` → low / medium / high.
6. `clarification_question` → decision-relevant question; otherwise empty.

The schema does not yet identify whether a clarification is for the candidate or recruiter. Add an explicit optional recipient field before building the Improvement Agent, so it can separate JD questions from resume improvements.

### Why references?

→ IDs act like foreign keys.
→ Don't duplicate the original excerpts.
→ Python must check that referenced IDs exist.
→ Empty evidence list is valid when no evidence is found.

**Reason example:** “Python use is supported, but the required three-year duration is not established.”

### Five assessment labels

**Demonstrated**
→ Evidence supports the requirement.

**Partially demonstrated**
→ Some components are supported; others aren't demonstrated.

**Clarification needed**
→ A missing or ambiguous detail prevents a decision.

**Not demonstrated**
→ No relevant evidence appears in the resume.

**Explicit mismatch**
→ Explicit evidence conflicts with a stated condition or threshold.

### Choosing the label

→ Compare depth with the depth actually requested.
→ Consider duration when the requirement makes it relevant.
→ If ambiguity could change the result, ask for clarification.
→ A high uncertainty level alone doesn't determine the question.
→ Missing preferred experience isn't automatically a mandatory eligibility gap.
→ Split independently testable criteria where possible.

**Partial vs clarification:**

- Partial → identifiable components have different evidence coverage.
- Clarification → a missing detail blocks a decision on a criterion.
- For a combined requirement, keep its component findings visible.

---

## Quick test cards

### A / Python duration

JD → three years of Python required.
Resume → Python projects, no dates.
Result → **Clarification needed**.
Ask → how long have you used Python, and in what capacity?

### B / Personal RAG project

JD → hands-on RAG experience.
Resume → independently implemented personal RAG project.
Result → can be **Demonstrated**, if the details support it.
Remember → personal does not mean irrelevant.

### C / Build + operate

JD → building and operating RAG systems.
Resume → implementation supported; operations not demonstrated.
Result → **Partially demonstrated** for the combined requirement.
Remember → identify the missing operational component.

### D / No vector database evidence

JD → vector database experience required.
Resume → no relevant evidence.
Result → **Not demonstrated**, not proof of no ability.

### E / Explicit duration conflict

JD → three years of Python required.
Resume → explicitly states one year of total Python experience.
Result → **Explicit mismatch**.

### F / Optional extra

JD → vector databases are “a plus”.
Bucket → **Good to have**.
Remember → absence alone should not block an application.

---

## Implementation status

- [x] JD Analyst output agreed.
- [x] Resume Analyst output agreed.
- [x] Match Assessor six fields agreed.
- [x] Assessment labels and evidence rules recorded.
- [x] Implement the analysts and validate their outputs.
- [x] Build the ADK workflow: JD and Resume Analysts in parallel, then Match Assessor.
- [x] Add the FastAPI `/assess` endpoint and normalize inputs to `AssessmentRequest`.
- [x] Replace Docling with `pypdf` and `python-docx` for PDF/DOCX text extraction.
- [x] Accept Gemini BYOK through the `X-Google-API-Key` request header; keep `ADK_MODEL` in `api/.env`.
- [ ] Add an explicit clarification recipient (`candidate` or `recruiter`) to each assessment.
- [ ] Add an Improvement Agent for evidence-grounded resume suggestions.
- [ ] Generate a readable downloadable DOCX report from the assessment and suggestions.

## Recent API and upload notes

- JD input is either pasted text or a PDF/DOCX upload; the resume upload is required.
- The API keeps the ADK workflow input text-only after document extraction.
- `pypdf` extracts text from PDFs; scanned/image-only PDFs without embedded text are unsupported.
- `python-docx` walks paragraphs and tables in document order. Table formatting is reduced to row text.
- `api/.env` is local-only and ignored by Git. It contains `ADK_MODEL`; callers provide their Gemini API key in `X-Google-API-Key`.
- The API currently returns `MatchAnalysis` JSON. The Improvement Agent and downloadable DOCX report are planned, not implemented.

**Revision cue → Extract → reference → compare → explain → clarify → suggest → report.**
