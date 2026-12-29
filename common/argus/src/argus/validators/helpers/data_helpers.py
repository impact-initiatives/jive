"""Functions for interacting with the loaded excel data."""

import polars as pl

from argus.i18n import localise

from ...common.list_matching import get_set_overlap, match_sheet_columns, match_sheet_columns_ids
from ...common.schema_matching import get_matching_unique_columns
from ...config import settings
from ...loaders.base import DataColumnMap, DataSheetMap
from ...loaders.base_excel_loader import ExcelLoaderData
from ...models.base_dataset_schemas import BaseDatasetSchema
from ..base import SeverityLevel, ValidationResult
from .schema_helpers import consolidate_messages, get_schema_loaded_sheet


def get_data_loaded_sheet(
    data: ExcelLoaderData, sheet_name: str, check_data: bool = True
) -> DataSheetMap | ValidationResult:
    """Gets a data loaded sheet if it exists and (optionally) has data.

    Returns the loaded sheet, or a ValidationResult if it is missing or empty.
    """
    loaded_sheet = data.get_loaded_sheet(sheet_name=sheet_name)

    if loaded_sheet is None:
        return ValidationResult(
            message=localise("helpers.get_loaded_sheet", sheet=sheet_name, sheet_type="data"),
            severity=SeverityLevel.ERROR,
            sheet_name=sheet_name,
        )

    if check_data:
        result = check_data_exists(loaded_sheet.data, sheet_name)
        if result is not None:
            return result

    return loaded_sheet


def get_data_loaded_sheets(
    data: ExcelLoaderData, sheet_names: list[str], check_data: bool = True
) -> tuple[ValidationResult | None, dict[str, DataSheetMap]]:
    results: list[ValidationResult] = []
    loaded_sheets: dict[str, DataSheetMap] = {}

    for sheet in sheet_names:
        found = get_data_loaded_sheet(data, sheet, check_data)
        if isinstance(found, ValidationResult):
            results.append(found)
        else:
            loaded_sheets[sheet] = found

    final_result = consolidate_messages(results, "sheets", "excel")

    return final_result, loaded_sheets


def get_data_loaded_column(
    loaded_sheet: DataSheetMap, column_name: str
) -> DataColumnMap | ValidationResult:
    """Gets a data loaded column if found, otherwise a ValidationResult."""
    column = loaded_sheet.get_column_map(column_name)
    if column is None:
        return ValidationResult(
            message=localise(
                "helpers.get_loaded_column",
                column=column_name,
                sheet=loaded_sheet.data_sheet_name,
                sheet_type="data",
            ),
            severity=SeverityLevel.ERROR,
            sheet_name=loaded_sheet.data_sheet_name,
            column_name=column_name,
        )

    return column


def get_data_loaded_columns(
    data: dict[str, DataSheetMap],
) -> tuple[ValidationResult | None, dict[str, DataColumnMap]]:
    results: list[ValidationResult] = []
    loaded_columns: dict[str, DataColumnMap] = {}

    for column, loaded_sheet in data.items():
        found = get_data_loaded_column(loaded_sheet, column)
        if isinstance(found, ValidationResult):
            results.append(found)
        else:
            loaded_columns[column] = found

    final_result = consolidate_messages(results, "columns", "excel")

    return final_result, loaded_columns


def get_data_sheet_id(
    sheet_name: str,
    schema: BaseDatasetSchema,
    loaded_sheet: DataSheetMap,
    expected: int = 1,
) -> list[DataColumnMap] | ValidationResult:
    """Gets unique columns for a schema sheet and loaded sheet.

    Returns the matching columns, or a ValidationResult if the count of
    matches does not equal `expected`.
    """
    ids = get_matching_unique_columns(schema, loaded_sheet, sheet_name)

    if not ids:
        return ValidationResult(
            message=localise(
                "helpers.number_unique_columns", sheet=loaded_sheet.data_sheet_name, count=0
            ),
            severity=SeverityLevel.ERROR,
            sheet_name=loaded_sheet.data_sheet_name,
        )

    if len(ids) != expected:
        return ValidationResult(
            message=localise(
                "data_helpers.get_data_sheet_id.count_invalid",
                count=expected,
                sheet=sheet_name,
                excel_sheet=loaded_sheet.data_sheet_name,
            ),
            severity=SeverityLevel.ERROR,
            sheet_name=sheet_name,
        )

    return ids


def get_data_sheet_ids(
    schema: BaseDatasetSchema,
    data: dict[str, DataSheetMap],
    expected: int = 1,
) -> tuple[list[ValidationResult], dict[str, list[DataColumnMap]]]:
    results: list[ValidationResult] = []
    loaded_columns: dict[str, list[DataColumnMap]] = {}

    for sheet, loaded_sheet in data.items():
        found = get_data_sheet_id(sheet, schema, loaded_sheet, expected)
        if isinstance(found, ValidationResult):
            results.append(found)
        else:
            loaded_columns[sheet] = found

    return results, loaded_columns


def get_matching_columns(
    source: list[DataColumnMap],
    source_sheet: str,
    target: list[DataColumnMap],
    target_sheet: str,
) -> list[tuple[DataColumnMap, DataColumnMap]] | ValidationResult:
    matching_columns = match_sheet_columns(source, target)
    # should only be one matching id column between the sheets.
    if len(matching_columns) != 1:
        return ValidationResult(
            message=localise(
                "data_helpers.get_matching_columns",
                source_sheet=source_sheet,
                target_sheet=target_sheet,
                count=len(matching_columns),
            ),
            severity=SeverityLevel.ERROR,
        )

    return matching_columns


def get_matching_columns_alt(
    source: list[DataColumnMap],
    source_sheet: str,
    target: list[DataColumnMap],
    target_sheet: str,
) -> tuple[list[DataColumnMap], list[DataColumnMap]] | ValidationResult:
    source_columns, target_columns = match_sheet_columns_ids(source, target)
    if len(source_columns) != 1 or len(target_columns) != 1:
        return ValidationResult(
            message=localise(
                "data_helpers.get_matching_columns_alt",
                source_sheet=source_sheet,
                target_sheet=target_sheet,
                source_count=len(source_columns),
                target_count=len(target_columns),
            ),
            severity=SeverityLevel.ERROR,
        )

    return source_columns, target_columns


def get_id_linking_columns(
    schema: BaseDatasetSchema,
    data_loaded_sheets: dict[str, DataSheetMap],
    source_sheet: str,
    target_sheet: str,
    min_overlap: float = settings.MIN_COLUMN_MATCHING_OVERLAP,
    exclude_id_values: list[str] | None = None,
) -> (
    tuple[list[ValidationResult], None, None]
    | tuple[list[ValidationResult], DataColumnMap, DataColumnMap]
):
    """<docstring unchanged>"""
    results: list[ValidationResult] = []
    exclude_id_values = [] if exclude_id_values is None else exclude_id_values

    found_child_sheet = get_schema_loaded_sheet(schema, source_sheet)
    if isinstance(found_child_sheet, ValidationResult):
        results.append(found_child_sheet)
        return results, None, None
    child_schema_loaded_sheet = found_child_sheet

    source_candidates: list[DataColumnMap]
    source_id_error: bool

    if (
        child_schema_loaded_sheet.parent_linking_column is not None
        and child_schema_loaded_sheet.parent_sheet == target_sheet
    ):
        # if checking parent-child links
        found_source = get_data_loaded_column(
            data_loaded_sheets[source_sheet], child_schema_loaded_sheet.parent_linking_column
        )
        if isinstance(found_source, ValidationResult):
            results.append(found_source)
            return results, None, None
        source_candidates = [found_source]
        source_id_error = False
    else:
        # check if there is an id column
        found_source = get_data_sheet_id(
            schema=schema,
            sheet_name=source_sheet,
            loaded_sheet=data_loaded_sheets[source_sheet],
            expected=1,
        )
        if isinstance(found_source, ValidationResult):
            source_candidates = data_loaded_sheets[source_sheet].column_map
            source_id_error = True
        else:
            source_candidates = found_source
            source_id_error = False

    found_target = get_data_sheet_id(
        schema=schema,
        sheet_name=target_sheet,
        loaded_sheet=data_loaded_sheets[target_sheet],
        expected=1,
    )
    if isinstance(found_target, ValidationResult):
        target_candidates = data_loaded_sheets[target_sheet].column_map
        target_id_error = True
    else:
        target_candidates = found_target
        target_id_error = False

    if source_id_error or target_id_error:
        # one of the sheets has no usable unique column, so try exact then
        # alternate name matching against the full column maps
        matched = get_matching_columns(
            source=source_candidates,
            source_sheet=source_sheet,
            target=target_candidates,
            target_sheet=target_sheet,
        )
        if isinstance(matched, ValidationResult):
            matched_alt = get_matching_columns_alt(
                source=source_candidates,
                source_sheet=source_sheet,
                target=target_candidates,
                target_sheet=target_sheet,
            )
            if isinstance(matched_alt, ValidationResult):
                results.append(
                    ValidationResult(
                        message=localise(
                            "data_helpers.get_id_linking_columns.no_columns",
                            source_sheet=source_sheet,
                            target_sheet=target_sheet,
                        ),
                        severity=SeverityLevel.ERROR,
                    )
                )
                return results, None, None
            source_columns, target_columns = matched_alt
            source_column = source_columns[0]
            target_column = target_columns[0]
        else:
            source_column, target_column = matched[0]
    else:
        source_column = source_candidates[0]
        target_column = target_candidates[0]

    result_overlap = check_id_column_overlap(
        source_column=source_column.data_column_name,
        source_sheet=source_sheet,
        target_column=target_column.data_column_name,
        target_sheet=target_sheet,
        data_loaded_sheets=data_loaded_sheets,
        min_overlap=min_overlap,
        exclude_id_values=exclude_id_values,
    )

    if result_overlap is not None:
        results.append(result_overlap)
        return results, None, None

    results.append(
        ValidationResult(
            message=localise(
                "data_helpers.get_id_linking_columns.linked_columns",
                source_sheet=source_sheet,
                source_column=source_column.data_column_name,
                target_sheet=target_sheet,
                target_column=target_column.data_column_name,
            ),
            severity=SeverityLevel.INFO,
        )
    )

    return results, source_column, target_column


def check_id_column_overlap(
    source_column: str,
    source_sheet: str,
    target_column: str,
    target_sheet: str,
    data_loaded_sheets: dict[str, DataSheetMap],
    min_overlap: float = settings.MIN_COLUMN_MATCHING_OVERLAP,
    exclude_id_values: list[str] | None = None,
) -> ValidationResult | None:
    """Compares the intersection of two columns and calculates their overlap.
    Useful for verifying that id columns that have been matched through their
    names are actually linkable.

    Note: if a sheet is empty then this will return an error. If necessary,
    an option to return a match if one sheet is empty could be added.

    Args:
        source_column (str): name of the source column
        source_data (DataFrame): dataframe of the source dataset
        source_sheet (str): name of the source sheet
        target_column (str): name of the target column
        target_dataframe (DataFrame): dataframe of the target dataset
        target_sheet (str): name of the target sheet

        min_overlap (float, optional): minimum overlap required to be considered linkable columns.
            Defaults to 0.9.
        exclude_id_values (list[str]): remove these items from the sets being compared. eg: 'all'
            from cleaning_log

    Returns:
        validation error if overlap is too low. otherwise None
    """
    exclude_id_values = [] if exclude_id_values is None else exclude_id_values
    result = None
    source_set = set(
        data_loaded_sheets[source_sheet]
        .data.select(pl.col(source_column).cast(pl.String))
        .to_series()
        .unique()
        .to_list()
    )
    source_set.difference_update(exclude_id_values)
    target_set = set(
        data_loaded_sheets[target_sheet]
        .data.select(pl.col(target_column).cast(pl.String))
        .to_series()
        .unique()
        .to_list()
    )
    target_set.difference_update(exclude_id_values)
    overlap = get_set_overlap(source_set, target_set)

    if overlap < min_overlap:
        result = ValidationResult(
            message=localise(
                "data_helpers.check_id_column_overlap",
                source_sheet=source_sheet,
                source_column=source_column,
                target_sheet=target_sheet,
                target_column=target_column,
                overlap=round(overlap, 2),
                min_overlap=min_overlap,
            ),
            severity=SeverityLevel.ERROR,
        )

    return result


def check_data_exists(data: pl.DataFrame, sheet: str) -> ValidationResult | None:
    """Checks that a dataframe has data. If no data is found an error is returned.

    Args:
        data (pl.DataFrame): Dataframe to check
        sheet (str): Name of excel sheet


    Returns:
        validation error if no data in dataframe, else None
    """
    if data.height < 1:
        return ValidationResult(
            message=localise(
                "data_helpers.check_data_exists",
                sheet=sheet,
            ),
            severity=SeverityLevel.ERROR,
        )
