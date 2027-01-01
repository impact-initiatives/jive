import io
import uuid
from collections.abc import Generator
from typing import NamedTuple

import polars as pl
import streamlit as st
from argus.orchestrator.output_models import PipelineResponse
from argus.orchestrator.validation_pipeline import ValidationPipeline
from argus.reports.excel import (
    build_result_frame,
    get_validator_items,
)
from argus.reports.severity import ACTIONABLE_SEVERITY
from argus.validators.base import SeverityLevel, ValidationResult, ValidatorResponse

from hermes.common.severity import (
    SEVERITY_ORDER,
    build_severity_badge,
    sort_severities,
)

"""
Code for running argus, restructuring the results to support display and caching
"""


class ValidationData(NamedTuple):
    """Everything derived from one validated file, built once and reused."""

    response: PipelineResponse
    validators_frame: pl.DataFrame
    #: (validator position in the response, index within that validator's details), dataframe
    item_frames: dict[tuple[int, int], pl.DataFrame | None]
    run_id: str


VALIDATOR_SCHEMA = {
    "severity": pl.String,
    "rule": pl.String,
    "result": pl.String,
    "failed_checks": pl.Int64,
    "issues": pl.Int64,
    "messages": pl.String,
}

SESSION_KEY = "validation_results"


def build_validator_response_summary(response: PipelineResponse) -> pl.DataFrame:
    """Builds a summary of each validation response and its related checks."""
    rows = []
    for severity, validator_response in get_validator_items(response):
        if not validator_response.details:
            rows.append(
                {
                    "severity": severity.value,
                    "rule": validator_response.name,
                    "result": str(validator_response.result),
                    "failed_checks": 1,
                    "issues": 1,
                    "messages": "",
                }
            )
            continue
        rows.extend(
            {
                "severity": result.severity.value,
                "rule": validator_response.name,
                "result": str(validator_response.result),
                "failed_checks": 1,
                "issues": result.get_details_length(),
                "messages": result.message,
            }
            for result in validator_response.details
        )
    return pl.DataFrame(rows, schema=VALIDATOR_SCHEMA).with_columns(
        pl.col("severity").cast(pl.Enum([severity.value for severity in SEVERITY_ORDER]))
    )


@st.cache_data(show_spinner=False)
def run_pipeline(
    file_bytes: bytes, file_name: str, programme_type: str, output_type: str, locale: str
) -> ValidationData:
    """Runs the argus pipeline.
    Results are restructured and cached."""
    buffer = io.BytesIO(file_bytes)
    buffer.name = file_name
    response = ValidationPipeline().run_all(
        filepath=buffer, programme_type=programme_type, output_type=output_type, locale=locale
    )
    item_frames: dict[tuple[int, int], pl.DataFrame | None] = {}
    for validator_index, (_severity, validator) in enumerate(get_validator_items(response)):
        for result_index, result in enumerate(validator.details):
            item_frames[(validator_index, result_index)] = build_result_frame(result)
    return ValidationData(
        response,
        build_validator_response_summary(response),
        item_frames,
        run_id=uuid.uuid4().hex,
    )


def get_validator_index(data: ValidationData, validator: ValidatorResponse) -> int | None:
    """Position of ``validator`` in ``data.response``, matched by identity."""
    for index, (_severity, candidate) in enumerate(get_validator_items(data.response)):
        if candidate is validator:
            return index
    return None


def get_item_frame(
    data: ValidationData,
    validator: ValidatorResponse,
    result: ValidationResult,
    validator_index: int | None = None,
) -> pl.DataFrame | None:
    """The precomputed detail frame for one result, or None.

    Matches by identity: within a session the results page
    reads the objects stored under SESSION_KEY.
    """
    if validator_index is None:
        validator_index = get_validator_index(data, validator)
        if validator_index is None:
            return None
    for result_index, candidate in enumerate(validator.details):
        if candidate is result:
            return data.item_frames.get((validator_index, result_index))
    return None


def get_result_items(
    response: PipelineResponse,
) -> Generator[tuple[SeverityLevel, ValidatorResponse, ValidationResult]]:
    """Yield ``(severity, validator, result)`` per ValidationResult."""
    for _bucket, validator in get_validator_items(response):
        for result in validator.details:
            yield result.severity, validator, result


def get_validator_messages(
    validator: ValidatorResponse, severity_filter: list[SeverityLevel] | None = None
) -> list[str]:
    """Gets all validator response messages from details."""
    messages: list[str] = []
    for result in validator.details:
        if (
            result.message
            and result.message not in messages
            and (
                (severity_filter is not None and result.severity in severity_filter)
                or severity_filter is None
            )
        ):
            messages.append(result.message)
    return messages


def render_message_groups(
    message_groups: list[tuple[SeverityLevel, list[str]]], empty_caption: str
) -> None:
    """Messages grouped by severity. group labels shown only when a rule
    contains multiple severities, so a single-severity card doesn't repeat
    what its heading already states."""
    if not message_groups:
        _ = st.caption(empty_caption)
        return
    single_severity = len(message_groups) == 1
    for severity, messages in message_groups:
        if not single_severity:
            _ = st.markdown(f"{build_severity_badge(severity)}")
        if len(messages) == 1:
            _ = st.markdown(messages[0])
        else:
            _ = st.markdown("\n".join(f"- {message}" for message in messages))


def severity_message_groups(
    results: PipelineResponse, rule_name: str
) -> list[tuple[SeverityLevel, list[str]]]:
    """Deduplicated messages of one rule per ACTIONABLE severity,
    in SEVERITY_ORDER order; severities without messages are omitted."""
    groups: dict[SeverityLevel, list[str]] = {}
    for severity, validator, result in get_result_items(results):
        if validator.name != rule_name or severity not in ACTIONABLE_SEVERITY:
            continue
        messages = groups.setdefault(severity, [])
        if result.message and result.message not in messages:
            messages.append(result.message)
    return [(severity, groups[severity]) for severity in sort_severities(groups.keys())]


def load_session_results() -> ValidationData | None:
    """The validated data stored by the validation page, or None."""
    return st.session_state.get(SESSION_KEY)
