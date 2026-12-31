from .schemas import JDAnalysis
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

def validate_analysis(analysis: JDAnalysis) -> list[str]|None:
    duplicate_item_error_message = "Duplicate Analysis Entry found in JD analysis -> {}"
    error = []
    
    analyzed_items = [
        item
        for items in analysis.model_dump().values()
        if isinstance(items, list)
        for item in items
    ]

    analyzed_item_ids = [item["item_id"] for item in analyzed_items]

    if len(analyzed_item_ids) != len(set(analyzed_item_ids)) :
        duplicates = {
            item_id: count
            for item_id, count in Counter(analyzed_item_ids).items()
            if count > 1
        }
        error.append(duplicate_item_error_message.format(duplicates))

    return error if len(error) > 0 else None

def __is_reference_valid(self_id, reference_ids, analyzed_items) -> list[str]:
    item_integrity_error_message = "Invalid Reference in JD analysis : {} -> {}"
    item_reference_error_message = "Missing Reciprocal Reference in JD analysis : {} -> {}"
    error = []
    lookup = dict(analyzed_items)

    for ref_id in reference_ids:
        if ref_id not in lookup:
            error.append(item_integrity_error_message.format(self_id, ref_id))
            continue
        if self_id not in lookup[ref_id]:
            error.append(item_reference_error_message.format(ref_id, self_id))

    return error

def validate_reference(analysis: JDAnalysis) -> list[str]|None:
    selected_keys = ["responsibilities", "required", "preferred", "good_to_have", "experience_requirements", "uncertain_requirements"]

    analyzed_items = [
        (item.item_id, item.related_item_ids)
        for key in selected_keys
        if hasattr(analysis, key)
        for item in getattr(analysis, key)
    ]

    results = [
        __is_reference_valid(self_id, reference_ids, analyzed_items)
        for self_id, reference_ids in analyzed_items
    ]

    conclusion = [
        item
        for sublist in results
        for item in sublist
    ]

    return conclusion if len(conclusion) > 0 else None

def __is_excerpt_found(analyzed_items: list[tuple[str, str]], source_jd: str) -> list[str]:
    empty_excerpt_error_message = "Evidence not found for record with id -> {}"
    mismatch_excerpt_error_message = "Evidence mismatch found for record with id -> {}"
    lookup = dict(analyzed_items)
    error = []

    for item_id in lookup:
        if lookup[item_id].strip() == "":
            error.append(empty_excerpt_error_message.format(item_id))
        elif __normalize_excerpt_text(lookup[item_id]) not in __normalize_excerpt_text(source_jd):
            error.append(mismatch_excerpt_error_message.format(item_id))

    return error


def validate_excerpt(source_jd: str, analysis: JDAnalysis) -> list[str]|None:
    selected_keys = ["responsibilities", "required", "preferred", "good_to_have", "experience_requirements", "uncertain_requirements"]
    
    analyzed_items = [
        (item.item_id, item.jd_excerpt)
        for key in selected_keys
        if hasattr(analysis, key)
        for item in getattr(analysis, key)
    ]

    result = __is_excerpt_found(analyzed_items, source_jd)

    return result if len(result) > 0 else None


def validate_or_raise(analysis: JDAnalysis, source_jd: str) -> None:
    logger = logging.getLogger(__name__)

    analysis_errors = validate_analysis(analysis)
    if analysis_errors is not None:
        logger.error(analysis_errors)
        raise ValueError("JD analysis validation failed")
    
    reference_errors = validate_reference(analysis)
    if reference_errors is not None:
        logger.error(reference_errors)
        raise ValueError("JD reference validation failed")

    excerpt_errors = validate_excerpt(source_jd, analysis)
    if excerpt_errors is not None:
        logger.error(excerpt_errors)
        raise ValueError("JD excerpt validation failed")
    
    return
