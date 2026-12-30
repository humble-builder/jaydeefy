from collections import Counter
import logging

from jd_analyst.schemas import JDAnalysis
from resume_analyst.schemas import ResumeAnalysis
from .schemas import MatchAnalysis


logger = logging.getLogger(__name__)
JD_CATEGORIES = (
    "responsibilities", "required", "preferred", "good_to_have",
    "experience_requirements", "uncertain_requirements",
)


def validate_match(
    analysis: MatchAnalysis,
    jd_analysis: JDAnalysis,
    resume_analysis: ResumeAnalysis,
) -> list[str] | None:
    """Check references and structural consistency, not semantic correctness."""
    errors = []

    assessment_ids = [assessment.assessment_id for assessment in analysis.assessments ]
    if len(assessment_ids) != len(set(assessment_ids)):
        duplicates = [assessment_id for assessment_id, count in Counter(assessment_ids).items() if count > 1]
        if duplicates:
            errors.append(f"Duplicate assessment IDs: {duplicates}")
    for assessment_id in assessment_ids:
        if not assessment_id.strip():
            errors.append("Blank assessment ids detected")
            break
    if errors:
        return errors

    jd_ids = [
        item.item_id
        for category in JD_CATEGORIES
        for item in getattr(jd_analysis, category)
    ]
    resume_ids = [item.evidence_id for item in resume_analysis.evidence]
    for label, ids in (("JD", jd_ids), ("resume", resume_ids)):
        duplicates = [key for key, count in Counter(ids).items() if count > 1]
        if duplicates:
            errors.append(f"Duplicate {label} input IDs: {duplicates}")
    if errors:
        return errors

    known_requirements = set(jd_ids)
    known_evidence = set(resume_ids)
    assessed_ids = []
    evidence_required_labels = {
        "demonstrated", "partially_demonstrated", "explicit_mismatch",
    }

    for index, assessment in enumerate(analysis.assessments, start=1):
        location = f"Assessment {index} ({assessment.requirement_ids})"
        if not assessment.requirement_ids:
            errors.append(f"{location}: requirement_ids must not be empty")
        assessed_ids.extend(assessment.requirement_ids)

        unknown = set(assessment.requirement_ids) - known_requirements
        if unknown:
            errors.append(f"{location}: unknown JD IDs {sorted(unknown)}")
        unknown = set(assessment.evidence_ids) - known_evidence
        if unknown:
            errors.append(f"{location}: unknown evidence IDs {sorted(unknown)}")
        if len(assessment.evidence_ids) != len(set(assessment.evidence_ids)):
            errors.append(f"{location}: duplicate evidence references")

        if not assessment.reason.strip():
            errors.append(f"{location}: reason must not be blank")

        question = assessment.clarification_question
        target = assessment.clarification_recipient
        has_question = question is not None and bool(question.strip())

        if question is not None and not question.strip():
            errors.append(f"{location}: question must be nonblank or null")
        if has_question != (target is not None):
            errors.append(f"{location}: question and recipient must both be present or both be null")

        if assessment.assessment_label == "clarification_needed" and not has_question:
            errors.append(f"{location}: clarification_needed requires a nonblank question and recipient")
        if assessment.assessment_label in evidence_required_labels and not assessment.evidence_ids:
            errors.append(f"{location}: this label requires evidence references")
        if assessment.assessment_label == "not_demonstrated" and assessment.evidence_ids:
            errors.append(f"{location}: not_demonstrated requires an empty evidence list")

    missing = known_requirements - set(assessed_ids)
    if missing:
        errors.append(f"Unassessed JD IDs: {sorted(missing)}")
    repeated = [key for key, count in Counter(assessed_ids).items() if count > 1]
    if repeated:
        errors.append(f"JD IDs must occur exactly once across all groups: {repeated}")
    return errors or None


def validate_or_raise(
    analysis: MatchAnalysis,
    jd_analysis: JDAnalysis,
    resume_analysis: ResumeAnalysis,
) -> None:
    errors = validate_match(analysis, jd_analysis, resume_analysis)
    if errors is not None:
        logger.error("%s", errors)
        raise ValueError("Match assessment validation failed")
