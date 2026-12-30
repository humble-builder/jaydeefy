from collections import Counter
import logging

from jd_analyst.schemas import JDAnalysis
from match_assessor.schemas import MatchAnalysis
from resume_analyst.schemas import ResumeAnalysis
from .schemas import Feedback


logger = logging.getLogger(__name__)


def validate_feedback(
    feedback: Feedback,
    match_analysis: MatchAnalysis,
    jd_analysis: JDAnalysis,
    resume_analysis: ResumeAnalysis,
) -> list[str] | None:
    """Validate references, exact excerpts, and recipient routing."""
    errors = []

    jd_categories = (
        "responsibilities", "required", "preferred", "good_to_have",
        "experience_requirements", "uncertain_requirements",
    )
    jd_excerpts = {
        item.item_id: item.jd_excerpt
        for category in jd_categories
        for item in getattr(jd_analysis, category)
    }
    resume_excerpts = {
        item.evidence_id: item.resume_excerpt
        for item in resume_analysis.evidence
    }

    match_ids = [assessment.assessment_id for assessment in match_analysis.assessments]
    blank_match_ids = [assessment_id for assessment_id in match_ids if not assessment_id.strip()]
    if blank_match_ids:
        errors.append("Match assessment contains blank assessment IDs")
    duplicate_match_ids = [
        assessment_id
        for assessment_id, count in Counter(match_ids).items()
        if count > 1
    ]
    if duplicate_match_ids:
        errors.append(f"Match assessment contains duplicate assessment IDs: {duplicate_match_ids}")

    assessments_by_id = {
        assessment.assessment_id: assessment
        for assessment in match_analysis.assessments
    }
    known_assessment_ids = set(assessments_by_id)
    feedback_assessment_ids = [item.assessment_id for item in feedback.feedback]
    gap_feedback_ids = set()
    gap_labels = {"not_demonstrated", "explicit_mismatch"}
    for entry in feedback.feedback:
        assessment_id = entry.assessment_id
        if assessment_id not in known_assessment_ids:
            errors.append(f"Feedback references unknown assessment ID: {assessment_id!r}")

        assessment = assessments_by_id.get(assessment_id)
        for suggestion in entry.improvement:
            suggestion_id = suggestion.suggestion_id
            candidate_text = suggestion.candidate_suggestion
            recruiter_text = suggestion.recruiter_clarification
            gap_text = suggestion.possible_gap
            has_candidate_text = candidate_text is not None
            has_recruiter_text = recruiter_text is not None
            has_gap_text = gap_text is not None

            if assessment is None:
                continue

            detail_sources = {}
            details = (
                ("candidate suggestion", candidate_text),
                ("recruiter clarification", recruiter_text),
                ("possible gap", gap_text),
            )
            for detail_name, detail in details:
                if detail is None:
                    continue
                sources_used = set()
                seen_excerpts = set()
                for excerpt in detail.evidence_excerpts:
                    excerpt_key = (excerpt.source, excerpt.source_id)
                    if excerpt_key in seen_excerpts:
                        errors.append(
                            f"Suggestion {suggestion_id!r} repeats excerpt source {excerpt_key}"
                        )
                    seen_excerpts.add(excerpt_key)
                    sources_used.add(excerpt.source)

                    if excerpt.source == "jd":
                        allowed_ids = set(assessment.requirement_ids)
                        source_text = jd_excerpts.get(excerpt.source_id)
                    else:
                        allowed_ids = set(assessment.evidence_ids)
                        source_text = resume_excerpts.get(excerpt.source_id)

                    if excerpt.source_id not in allowed_ids:
                        errors.append(
                            f"Suggestion {suggestion_id!r} cites unrelated {excerpt.source} ID "
                            f"{excerpt.source_id!r}"
                        )
                    if source_text is None:
                        errors.append(
                            f"Suggestion {suggestion_id!r} cites unknown {excerpt.source} ID "
                            f"{excerpt.source_id!r}"
                        )
                    elif excerpt.excerpt.strip() != source_text.strip():
                        errors.append(
                            f"Suggestion {suggestion_id!r} excerpt does not exactly match "
                            f"{excerpt.source} source {excerpt.source_id!r}"
                        )
                detail_sources[detail_name] = sources_used

            if has_candidate_text and "resume" not in detail_sources["candidate suggestion"]:
                errors.append(
                    f"Suggestion {suggestion_id!r} needs a resume excerpt for its candidate suggestion"
                )
            if has_candidate_text and "jd" in detail_sources["candidate suggestion"]:
                errors.append(
                    f"Suggestion {suggestion_id!r} must use resume excerpts only for a candidate suggestion"
                )
            if has_recruiter_text and "jd" not in detail_sources["recruiter clarification"]:
                errors.append(
                    f"Suggestion {suggestion_id!r} needs a JD excerpt for its recruiter clarification"
                )
            if has_recruiter_text and "resume" in detail_sources["recruiter clarification"]:
                errors.append(
                    f"Suggestion {suggestion_id!r} must use JD excerpts only for a recruiter clarification"
                )

            if assessment.assessment_label in gap_labels:
                if not has_gap_text:
                    errors.append(
                        f"Assessment {assessment_id!r} requires a possible-gap entry"
                    )
                else:
                    gap_feedback_ids.add(assessment_id)
                if has_candidate_text or has_recruiter_text:
                    errors.append(
                        f"Assessment {assessment_id!r} must use possible_gap instead of a suggestion or clarification"
                    )
                if has_gap_text:
                    gap_sources = detail_sources["possible gap"]
                    if "jd" not in gap_sources:
                        errors.append(
                            f"Possible gap for assessment {assessment_id!r} needs a JD excerpt"
                        )
                    if assessment.assessment_label == "explicit_mismatch" and "resume" not in gap_sources:
                        errors.append(
                            f"Explicit mismatch for assessment {assessment_id!r} needs a resume excerpt"
                        )
            elif has_gap_text:
                errors.append(
                    f"Assessment {assessment_id!r} cannot use possible_gap for label "
                    f"{assessment.assessment_label!r}"
                )

            if assessment.clarification_recipient == "recruiter":
                if not has_recruiter_text:
                    errors.append(
                        f"Suggestion {suggestion_id!r} must route this clarification to the recruiter"
                    )
                elif recruiter_text is not None and assessment.clarification_question is not None and (
                    recruiter_text.feedback_text.strip() != assessment.clarification_question.strip()
                ):
                    errors.append(
                        f"Suggestion {suggestion_id!r} must preserve the Match Assessor's recruiter question"
                    )
            elif has_recruiter_text:
                errors.append(
                    f"Suggestion {suggestion_id!r} routes to the recruiter without a recruiter clarification"
                )

    required_recruiter_feedback = {
        assessment.assessment_id
        for assessment in match_analysis.assessments
        if assessment.clarification_recipient == "recruiter"
    }
    missing_recruiter_feedback = required_recruiter_feedback - set(feedback_assessment_ids)
    if missing_recruiter_feedback:
        errors.append(
            f"Missing recruiter clarification feedback for assessments: {sorted(missing_recruiter_feedback)}"
        )

    required_gap_feedback = {
        assessment.assessment_id
        for assessment in match_analysis.assessments
        if assessment.assessment_label in gap_labels
    }
    missing_gap_feedback = required_gap_feedback - gap_feedback_ids
    if missing_gap_feedback:
        errors.append(
            f"Missing possible-gap feedback for assessments: {sorted(missing_gap_feedback)}"
        )

    return errors or None


def validate_or_raise(
    feedback: Feedback,
    match_analysis: MatchAnalysis,
    jd_analysis: JDAnalysis,
    resume_analysis: ResumeAnalysis,
) -> None:
    errors = validate_feedback(feedback, match_analysis, jd_analysis, resume_analysis)
    if errors is not None:
        logger.error("%s", errors)
        raise ValueError("Improvement feedback validation failed")
