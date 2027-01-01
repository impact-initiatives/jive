"""Shared Excel export for Argus validation results.

Both the Jira worker (JIVE) and the Streamlit review app (Hermes) build their
workbooks through this module so the two never drift apart.

Workbook layout (identical in both apps):

    1. read_me            (optional) run metadata
    2. Critical Issues    (optional) one row per critical message
    3. Validation Summary one row per ValidationResult
    4. Details - <Rule>   one sheet per rule, severity + detail columns
"""

from __future__ import annotations

import logging
import re
from collections.abc import Generator, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, BinaryIO

import polars as pl
import xlsxwriter

from argus.orchestrator.output_models import PipelineResponse
from argus.validators.base import (
    SeverityLevel,
    ValidationResult,
    ValidatorResponse,
    ValidatorResult,
)

logger = logging.getLogger("argus.reports.excel")

# --------------------------------------------------------------------------- #
# shared constants
# --------------------------------------------------------------------------- #

SEVERITY_ORDER: list[SeverityLevel] = [
    SeverityLevel.ADMIN_ERROR,
    SeverityLevel.ERROR,
    SeverityLevel.WARNING,
    SeverityLevel.INFO,
    SeverityLevel.ADMIN_INFO,
    SeverityLevel.PASSED,
]
SEVERITY_RANK: dict[str, int] = {
    severity.value: index for index, severity in enumerate(SEVERITY_ORDER)
}

RESULT_BUCKETS: list[tuple[SeverityLevel, str]] = [
    (SeverityLevel.ADMIN_ERROR, "admin_errors"),
    (SeverityLevel.ERROR, "errors"),
    (SeverityLevel.WARNING, "warnings"),
    (SeverityLevel.INFO, "info"),
    (SeverityLevel.ADMIN_INFO, "admin_info"),
    (SeverityLevel.PASSED, "passed"),
]

CRITICAL_RESULTS = [
    ValidatorResult.ORCHESTRATOR_ERROR,
    ValidatorResult.VALIDATOR_ERROR,
    ValidatorResult.MISSING_COMPONENTS,
]
CRITICAL_SEVERITIES = [SeverityLevel.ADMIN_ERROR, SeverityLevel.ERROR]

SUMMARY_COLUMNS: dict[str, type[pl.DataType]] = {
    "Severity": pl.String,
    "Rule": pl.String,
    "Sheet Name": pl.String,
    "Column Name": pl.String,
    "Message": pl.String,
}
CRITICAL_COLUMNS: dict[str, type[pl.DataType]] = {
    "Rule": pl.String,
    "Severity": pl.String,
    "Result": pl.String,
    "Message": pl.String,
}

SUMMARY_EXCLUDED_SEVERITIES: list[SeverityLevel] = [SeverityLevel.ADMIN_INFO]

SHEET_NAME_MAX = 31
_INVALID_SHEET_CHARS = re.compile(r"[\[\]:*?/\\]")
_HEADER_FORMAT: dict[str, Any] = {
    "bold": True,
    "text_wrap": True,
    "valign": "top",
    "bg_color": "#D3D3D3",
    "border": 1,
}


# --------------------------------------------------------------------------- #
# traversal helpers
# --------------------------------------------------------------------------- #
def ordered_results(
    response: PipelineResponse,
) -> list[tuple[SeverityLevel, ValidatorResponse, ValidationResult]]:
    """Every result, ordered by SEVERITY_RANK.

    The sort is stable and applied once to the flattened result list, so ties
    keep the traversal order (rule, then message within that rule). Rows stay
    grouped per rule and per message inside each severity tier, instead of a
    rule's findings being interleaved with another's.
    """
    items = list(iter_results(response))
    return sorted(
        items,
        key=lambda item: SEVERITY_RANK.get(item[0].value, len(SEVERITY_ORDER)),
    )


def get_validator_items(
    response: PipelineResponse,
) -> Generator[tuple[SeverityLevel, ValidatorResponse]]:
    """Yield ``(severity, validator)`` for every validator, in severity order."""
    for severity, attribute in RESULT_BUCKETS:
        for validator in getattr(response, attribute):
            yield severity, validator


def iter_results(
    response: PipelineResponse,
) -> Iterator[tuple[SeverityLevel, ValidatorResponse, ValidationResult]]:
    """Yield ``(severity, validator, result)`` per ValidationResult."""
    for bucket_severity, validator in get_validator_items(response):
        for result in validator.details or []:
            yield result.severity or bucket_severity, validator, result


# --------------------------------------------------------------------------- #
# critical issues
# --------------------------------------------------------------------------- #


@dataclass(slots=True)
class CriticalIssue:
    """Consolidated critical failure for one rule."""

    rule: str
    severities: list[SeverityLevel] = field(default_factory=list)
    results: list[ValidatorResult] = field(default_factory=list)
    messages: list[str] = field(default_factory=list)


def collect_critical_issues(response: PipelineResponse) -> list[CriticalIssue]:
    """One entry per rule whose ValidatorResult is a critical failure.

    Severities, results and messages are consolidated and de-duplicated, so a
    rule that fails several times still yields a single entry. Sorted by
    severity then by message count, matching the Streamlit summary page.
    """
    found: dict[str, CriticalIssue] = {}
    for severity, validator in get_validator_items(response):
        if validator.result not in CRITICAL_RESULTS:
            continue
        entry = found.setdefault(validator.name, CriticalIssue(rule=validator.name))
        if severity not in entry.severities:
            entry.severities.append(severity)
        if validator.result not in entry.results:
            entry.results.append(validator.result)
        for result in validator.details or []:
            if result.severity not in CRITICAL_SEVERITIES:
                continue
            if result.message and result.message not in entry.messages:
                entry.messages.append(result.message)

    return sorted(
        found.values(),
        key=lambda entry: (
            min(SEVERITY_RANK[severity.value] for severity in entry.severities),
            -len(entry.messages),
            entry.rule,
        ),
    )


def build_critical_issues_frame(response: PipelineResponse) -> pl.DataFrame | None:
    """Tidy table of critical issues, one row per message, or None if clean."""
    issues = collect_critical_issues(response)
    if not issues:
        return None

    rows: list[dict[str, str]] = []
    for issue in issues:
        severities = ", ".join(
            severity.value
            for severity in sorted(issue.severities, key=lambda s: SEVERITY_RANK[s.value])
        )
        results = " · ".join(str(result) for result in issue.results)
        rows.extend(
            [
                {
                    "Rule": issue.rule,
                    "Severity": severities,
                    "Result": results,
                    "Message": message,
                }
                for message in issue.messages or [""]
            ]
        )

    return pl.DataFrame(rows, schema=CRITICAL_COLUMNS)


# --------------------------------------------------------------------------- #
# detail frame expansion (moved out of hermes/common/data.py)
# --------------------------------------------------------------------------- #


def expand_details(details: dict[str, Any] | None) -> dict[str, list[str]]:
    """Turn one item's details dict into columns for a detail dataframe.

    Non-empty list values expand to one row per element; scalars, None and
    empty lists become a single cell. Columns may differ in length, which
    ``pad_columns`` evens out.
    """
    columns: dict[str, list[str]] = {}
    if not details:
        return columns
    for key, value in details.items():
        if isinstance(value, list) and value:
            columns[key] = [str(element) if element is not None else "" for element in value]
        else:
            columns[key] = [str(value)]
    return columns


def pad_columns(columns: dict[str, list[str]]) -> dict[str, list[str]]:
    """Pad all columns to the same height so they can form a DataFrame."""
    height = max(len(values) for values in columns.values())
    return {key: values + [""] * (height - len(values)) for key, values in columns.items()}


def drop_empty_columns(frame: pl.DataFrame) -> pl.DataFrame:
    """Drop columns whose every value is null or blank."""
    keep = [
        name
        for name in frame.columns
        if frame[name].null_count() + frame[name].eq("").sum() != frame.height
    ]
    return frame.select(keep) if keep else frame


def build_result_frame(item: ValidationResult) -> pl.DataFrame | None:
    """Expand one ValidationResult's details into a detail dataframe (or None)."""
    columns = expand_details(item.details)
    if not columns:
        return None
    frame = pl.DataFrame(pad_columns(columns)).with_columns(pl.all().cast(pl.String))
    return drop_empty_columns(frame)


def _detail_frame(item: ValidationResult, severity: SeverityLevel) -> pl.DataFrame | None:
    """Detail frame with a leading ``severity`` column, as written to Excel."""
    frame = build_result_frame(item)
    if frame is None:
        return None
    return frame.select(pl.lit(severity.value).alias("severity"), pl.all())


# --------------------------------------------------------------------------- #
# sheet name handling
# --------------------------------------------------------------------------- #


def _unique_sheet_name(base: str, used: set[str]) -> str:
    """Excel sheet names: max 31 chars, no []:*?/\\ , unique (case-insensitive)."""
    cleaned = _INVALID_SHEET_CHARS.sub("_", base)[:SHEET_NAME_MAX].strip().strip("'") or "Sheet"
    name = cleaned
    counter = 1
    while name.lower() in used:
        suffix = f"_{counter}"
        name = f"{cleaned[: SHEET_NAME_MAX - len(suffix)]}{suffix}"
        counter += 1
    used.add(name.lower())
    return name


# --------------------------------------------------------------------------- #
# readme
# --------------------------------------------------------------------------- #


def build_readme_text(
    response: PipelineResponse,
    *,
    output_path: Path | None = None,
    version: str | None = None,
) -> str:
    """Run metadata block written to the ``read_me`` sheet."""
    lines = ["Details", "=" * 37, ""]
    if output_path is not None:
        lines.append(f"File Name:  {output_path.name}")
    lines.append(f"Dataset file:  {response.metadata.file_name}")
    lines.append(f"Validation Date:   {response.metadata.validation_date}")
    if version:
        lines.append(f"Validator Version:   {version}")
    return "\n".join(lines) + "\n\n"


# --------------------------------------------------------------------------- #
# workbook building
# --------------------------------------------------------------------------- #


def _build_summary_rows(
    response: PipelineResponse,
    max_detail_rows: int | None,
) -> tuple[pl.DataFrame, dict[str, list[pl.DataFrame]], bool]:
    """Walk every result once, producing summary rows and per-rule detail frames."""
    summary_rows: list[dict[str, Any]] = []
    detail_frames: dict[str, list[pl.DataFrame]] = {}
    total_detail_rows = 0
    truncated = False

    for severity, validator, result in ordered_results(response):
        if severity in SUMMARY_EXCLUDED_SEVERITIES:
            continue
        summary_rows.append(
            {
                "Severity": severity.value,
                "Rule": validator.name,
                "Sheet Name": result.sheet_name or "",
                "Column Name": result.column_name or "",
                "Message": result.message,
            }
        )

        try:
            frame = _detail_frame(result, severity)
        except Exception as exc:
            logger.warning(
                "Failed to expand details for rule '%s' into a DataFrame — skipping. Error: %s",
                validator.name,
                exc,
            )
            continue

        if frame is None:
            continue

        if max_detail_rows is not None:
            if total_detail_rows >= max_detail_rows:
                truncated = True
                continue
            if total_detail_rows + frame.height > max_detail_rows:
                frame = frame.head(max_detail_rows - total_detail_rows)
                truncated = True

        detail_frames.setdefault(validator.name, []).append(frame)
        total_detail_rows += frame.height

    if not summary_rows:
        return pl.DataFrame(schema=SUMMARY_COLUMNS), detail_frames, truncated

    summary_rows.sort(key=lambda row: SEVERITY_RANK.get(row["Severity"], len(SEVERITY_ORDER)))

    if truncated and max_detail_rows is not None:
        summary_rows.insert(
            0,
            {
                "Severity": "warning",
                "Rule": "Export Truncated",
                "Sheet Name": "",
                "Column Name": "",
                "Message": "The dataset generated too many errors. Detailed findings have been "
                f"truncated to the first {max_detail_rows} rows to prevent memory exhaustion.",
            },
        )

    return pl.DataFrame(summary_rows, schema=SUMMARY_COLUMNS), detail_frames, truncated


def _write_readme_sheet(workbook: xlsxwriter.Workbook, readme_text: str) -> None:
    frame = pl.DataFrame({"read_me": [readme_text]})
    _ = frame.write_excel(
        workbook=workbook,
        worksheet="read_me",
        table_style=None,
        hide_gridlines=True,
        autofit=False,
        include_header=False,
        column_formats={
            "read_me": workbook.add_format({"text_wrap": True, "valign": "top", "font_size": 11})
        },
        column_widths={"read_me": 500},
        row_heights={0: 500},
    )


def _write_table(
    workbook: xlsxwriter.Workbook,
    frame: pl.DataFrame,
    sheet_name: str,
    header_format: dict[str, Any],
) -> None:
    _ = frame.write_excel(
        workbook=workbook,
        worksheet=sheet_name,
        header_format=header_format,
        autofit=True,
    )


def _concat_frames(rule: str, frames: list[pl.DataFrame]) -> pl.DataFrame | None:
    try:
        return pl.concat(frames, how="vertical")
    except Exception as exc:
        logger.warning(
            "Falling back to diagonal concat for rule %s due to schema mismatch: %s", rule, exc
        )
        try:
            return pl.concat(frames, how="diagonal")
        except Exception as fallback_exc:
            logger.error("Failed to concatenate details for rule %s: %s", rule, fallback_exc)
            return None


def export_response_to_excel(
    response: PipelineResponse,
    target: Path | BinaryIO,
    *,
    readme_text: str | None = None,
    max_detail_rows: int | None = None,
    include_critical_issues: bool = True,
) -> None:
    """Write a multi-sheet Excel workbook for a validation response.

    Args:
        response: the pipeline response to export.
        target: a filesystem path, or any binary file-like object (e.g. BytesIO).
        readme_text: text for the ``read_me`` sheet; omit to skip the sheet.
        max_detail_rows: cap on total detail rows; None means unlimited.
        include_critical_issues: write the ``Critical Issues`` sheet when the
            response contains critical validator failures.
    """
    destination: str | BinaryIO = str(target) if isinstance(target, Path) else target

    summary_frame, detail_frames, _truncated = _build_summary_rows(response, max_detail_rows)
    critical_frame = build_critical_issues_frame(response) if include_critical_issues else None

    with xlsxwriter.Workbook(destination) as workbook:
        used_sheet_names: set[str] = set()

        if readme_text:
            _write_readme_sheet(workbook, readme_text)
            used_sheet_names.add("read_me")

        if critical_frame is not None:
            _write_table(
                workbook,
                critical_frame,
                _unique_sheet_name("Critical Issues", used_sheet_names),
                _HEADER_FORMAT,
            )

        _write_table(
            workbook,
            summary_frame,
            _unique_sheet_name("Validation Summary", used_sheet_names),
            _HEADER_FORMAT,
        )

        if detail_frames:
            for rule, frames in detail_frames.items():
                combined = _concat_frames(rule, frames)
                if combined is None:
                    continue
                _write_table(
                    workbook,
                    combined,
                    _unique_sheet_name(f"Details - {rule}", used_sheet_names),
                    _HEADER_FORMAT,
                )
        else:
            notice = pl.DataFrame({"Notice": ["No detailed row-level findings generated."]})
            _write_table(
                workbook,
                notice,
                _unique_sheet_name("Detailed Findings", used_sheet_names),
                _HEADER_FORMAT,
            )
