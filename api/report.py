from io import BytesIO

from docx import Document
from docx.document import Document as DocumentClass
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

from improvement_agent.schemas import Feedback, FeedbackDetail, Suggestion


SECTIONS = (
    ("Candidate Suggestions (from resume)", "candidate_suggestion", "Suggestion", False),
    ("Recruiter Clarifications (from job description)", "recruiter_clarification", "Clarification", False),
    ("Possible Gaps", "possible_gap", "Possible gap", True),
)


def _add_section_divider(document: DocumentClass) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(8)
    paragraph.paragraph_format.line_spacing = Pt(1)
    paragraph.add_run(" ").font.size = Pt(1)

    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "A6A6A6")
    borders.append(bottom)
    paragraph._p.get_or_add_pPr().append(borders)


def _write_item(
    document: DocumentClass,
    number: int,
    suggestion: Suggestion,
    detail: FeedbackDetail,
    content_label: str,
    show_excerpt_source: bool,
) -> None:
    for excerpt_index, evidence in enumerate(detail.evidence_excerpts):
        excerpt_paragraph = document.add_paragraph()
        excerpt_paragraph.paragraph_format.left_indent = Inches(0.3)
        if excerpt_index == 0:
            number_run = excerpt_paragraph.add_run(f"{number}. ")
            number_run.bold = True
        excerpt_run = excerpt_paragraph.add_run(f"“{evidence.excerpt}”")
        excerpt_run.italic = True
        if show_excerpt_source:
            source_label = "Job description" if evidence.source == "jd" else "Resume evidence"
            excerpt_paragraph.add_run(f" — {source_label}")

    reason_paragraph = document.add_paragraph()
    reason_paragraph.add_run("Reason: ").bold = True
    reason_paragraph.add_run(suggestion.reason)

    content_paragraph = document.add_paragraph()
    content_paragraph.add_run(f"{content_label}: ").bold = True
    content_paragraph.add_run(detail.feedback_text)


def build_feedback_report(feedback: Feedback) -> BytesIO:
    """Build the grouped, downloadable DOCX report from agent feedback."""
    document = Document()
    document.add_heading("Improvement Suggestions", level=0)

    for section_index, (section_title, field_name, content_label, show_source) in enumerate(SECTIONS):
        document.add_heading(section_title, level=1)
        items = [
            (suggestion, getattr(suggestion, field_name))
            for assessment in feedback.feedback
            for suggestion in assessment.improvement
            if getattr(suggestion, field_name) is not None
        ]

        if not items:
            empty_message = {
                "candidate_suggestion": "No candidate suggestions were identified.",
                "recruiter_clarification": "No recruiter clarifications were identified.",
                "possible_gap": "No possible gaps were identified.",
            }[field_name]
            document.add_paragraph(empty_message)
        else:
            for number, (suggestion, detail) in enumerate(items, start=1):
                _write_item(
                    document,
                    number,
                    suggestion,
                    detail,
                    content_label,
                    show_source,
                )

        if section_index < len(SECTIONS) - 1:
            _add_section_divider(document)

    buffer = BytesIO()
    document.save(buffer)
    buffer.seek(0)
    return buffer
