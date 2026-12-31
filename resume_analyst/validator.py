from .schemas import ResumeAnalysis, ExperienceDuration
from collections import Counter
import logging
import re


def __normalize_excerpt_text(text: str) -> str:
    text = re.sub(r"[\u2010-\u2015\u2212]", "-", text)
    text = re.sub(r"-[ \t]*\r?\n[ \t]*", "-", text)
    # Keep technical-token punctuation together when PDF extraction wraps a line.
    text = re.sub(r"(?<=\w)\.[ \t]*\r?\n[ \t]*(?=[a-z0-9])", ".", text)
    text = re.sub(r"(?<=\w)[ \t]*\r?\n[ \t]*(?=\+\+|[#/_&%])", "", text)
    text = re.sub(r"(?<=[+#/_&%])[ \t]*\r?\n[ \t]*(?=[\w+#])", "", text)
    text = re.sub(r"\s*[:：]\s*", " ", text)
    return " ".join(text.split())


def __has_unique_evidences(analysed_evidence_ids: list[str]) -> list[str]:
    duplicate_evidence_error_message = "Duplicate evidence found in resume analysis -> {}"
    error = []
    if len(analysed_evidence_ids) != len(set(analysed_evidence_ids)):
        duplicates = {
            evidence_id: count
            for evidence_id, count in Counter(analysed_evidence_ids).items()
            if count > 1
        }
        error.append(duplicate_evidence_error_message.format(duplicates))

    return error


def validate_duplicates(analysis: ResumeAnalysis) -> list[str]|None:
    analysed_evidence_ids = [
        evidence.evidence_id
        for evidence in analysis.evidence
    ]

    result = __has_unique_evidences(analysed_evidence_ids)

    return result if len(result) > 0 else None

def __is_duration_present(evidence_id: str, durations: list[ExperienceDuration], source_resume: str) -> list[str]:
    duration_missing_error_message = "Duration threshold missing for skill -> {} under evidence id -> {}"
    source_missing_error_message = "Duration is not backed by source for skill -> {} under evidence id -> {}"
    skill_missing_error_message = "Duration does not apply to a skill for evidence id -> {}"
    source_mismatch_error_message = "Duration source mistmatch for skill -> {} under evidence id -> {}"
    except_mismatch_error_message = "Duration resume mismatch for skill -> {} under evidence id -> {}"
    error = []

    for duration in durations:
        if duration.applies_to.strip() == "":
            error.append(skill_missing_error_message.format(evidence_id))
            continue
        if duration.source_text.strip() == "":
            error.append(source_missing_error_message.format(duration.applies_to, evidence_id))
            continue
        if duration.stated_duration.strip() == "":
            error.append(duration_missing_error_message.format(duration.applies_to, evidence_id))
            continue
        if duration.stated_duration not in duration.source_text:
            error.append(source_mismatch_error_message.format(duration.applies_to, evidence_id))
            continue
        if duration.source_text not in source_resume:
            error.append(except_mismatch_error_message.format(duration.applies_to, evidence_id))
    
    return error

def validate_duration(analysis: ResumeAnalysis, source_resume: str) -> list[str]|None:
    evidence_durations = [
        (evidence.evidence_id, evidence.duration)
        for evidence in analysis.evidence
        if len(evidence.duration) > 0
    ]
    lookup = dict(evidence_durations)
    result = [
        __is_duration_present(evidence_id, lookup[evidence_id], source_resume)
        for evidence_id in lookup
    ]

    flattened_result = [
        log
        for entry in result
        for log in entry
    ]

    return flattened_result if len(flattened_result) > 0 else None

def __is_excerpt_found(resume_excerpts: list[tuple[str, str]], source_resume: str) -> list[str]:
    empty_excerpt_error_message = "Evidence not found for record with id -> {}"
    mismatch_excerpt_error_message = "Evidence mismatch found for record with id -> {}"
    lookup = dict(resume_excerpts)
    error = []

    for evidence_id in lookup:
        if lookup[evidence_id].strip() == "":
            error.append(empty_excerpt_error_message.format(evidence_id))
        elif __normalize_excerpt_text(lookup[evidence_id]) not in __normalize_excerpt_text(source_resume):
            error.append(mismatch_excerpt_error_message.format(evidence_id))

    return error

def validate_excerpt(analysis: ResumeAnalysis, source_resume: str) -> list[str]|None:
    resume_excerpts = [
        (evidence.evidence_id, evidence.resume_excerpt)
        for evidence in analysis.evidence
    ]
    result = __is_excerpt_found(resume_excerpts, source_resume)

    return result if len(result) > 0 else None

def validate_or_raise(analysis: ResumeAnalysis, source_resume: str) -> None:
    logger = logging.getLogger(__name__)

    duplicate_errors = validate_duplicates(analysis)
    if duplicate_errors is not None:
        logger.error(duplicate_errors)
        raise ValueError("Resume evidence id validation failed")

    duration_errors = validate_duration(analysis, source_resume)
    if duration_errors is not None:
        for error in duration_errors:
            logger.error(error)
        raise ValueError("Resume duration validation failed")

    excerpt_errors = validate_excerpt(analysis, source_resume)
    if excerpt_errors is not None:
        logger.error(excerpt_errors)
        raise ValueError("Resume excerpt validation failed")

    return
