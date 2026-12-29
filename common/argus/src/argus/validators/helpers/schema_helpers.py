"""Functions for interacting with the loaded schema."""

from argus.i18n import localise

from ...models.base import ProcessValueMap, SchemaColumnMap, SchemaSheetMap
from ...models.base_dataset_schemas import BaseDatasetSchema
from ..base import SeverityLevel, ValidationResult


def get_schema_process_value(
    process_value_map_name: str,
    sheet_name: str,
    schema_column: SchemaColumnMap,
) -> ProcessValueMap | ValidationResult:
    """Gets schema process values if found.

    Returns the process value map, or a ValidationResult describing why it
    could not be found.
    """
    process_values = schema_column.get_process_values(process_value_map_name)

    if process_values is None or len(process_values.values) == 0:
        return ValidationResult(
            message=localise(
                "schema_helpers.get_schema_process_value",
                column=schema_column.standard_name,
                process=process_value_map_name,
            ),
            severity=SeverityLevel.ERROR,
            sheet_name=sheet_name,
            column_name=schema_column.standard_name,
        )

    return process_values


def get_schema_process_values(
    data: dict[str, dict[str, SchemaColumnMap]],
) -> tuple[list[ValidationResult], dict[str, ProcessValueMap]]:
    results: list[ValidationResult] = []
    process_values: dict[str, ProcessValueMap] = {}

    for sheet, item in data.items():
        for process, column in item.items():
            found = get_schema_process_value(process, sheet, column)
            if isinstance(found, ValidationResult):
                results.append(found)
            else:
                process_values[process] = found

    return results, process_values


def get_schema_loaded_column(
    loaded_sheet: SchemaSheetMap, column: str
) -> SchemaColumnMap | ValidationResult:
    """Gets a schema column if it exists, otherwise a ValidationResult."""
    schema_column = loaded_sheet.get_column(column)

    if schema_column is None:
        # should not actually happen as its already mapped above.
        return ValidationResult(
            message=localise(
                "helpers.get_loaded_column",
                column=column,
                sheet=loaded_sheet.standard_name,
                sheet_type="schema",
            ),
            severity=SeverityLevel.ERROR,
            sheet_name=loaded_sheet.standard_name,
            column_name=column,
        )

    return schema_column


def get_schema_loaded_columns(
    data: dict[str, SchemaSheetMap],
) -> tuple[ValidationResult | None, dict[str, SchemaColumnMap]]:
    results: list[ValidationResult] = []
    loaded_columns: dict[str, SchemaColumnMap] = {}

    for column, sheet in data.items():
        found = get_schema_loaded_column(sheet, column)
        if isinstance(found, ValidationResult):
            results.append(found)
        else:
            loaded_columns[column] = found

    final_result = consolidate_messages(results, "columns", "schema")

    return final_result, loaded_columns


def get_schema_loaded_sheet(
    schema: BaseDatasetSchema, sheet_name: str
) -> ValidationResult | SchemaSheetMap:
    """Gets a schema loaded sheet if it exists, otherwise a ValidationResult."""
    schema_sheet = schema.get_schema_loaded_sheet(sheet_name=sheet_name)

    if schema_sheet is None:
        return ValidationResult(
            message=localise("helpers.get_loaded_sheet", sheet=sheet_name, sheet_type="schema"),
            severity=SeverityLevel.ERROR,
            sheet_name=sheet_name,
        )

    return schema_sheet


def get_schema_loaded_sheets(
    schema: BaseDatasetSchema, sheet_names: list[str]
) -> tuple[ValidationResult | None, dict[str, SchemaSheetMap]]:
    results: list[ValidationResult] = []
    loaded_sheets: dict[str, SchemaSheetMap] = {}

    for sheet in sheet_names:
        found = get_schema_loaded_sheet(schema, sheet)
        if isinstance(found, ValidationResult):
            results.append(found)
        else:
            loaded_sheets[sheet] = found

    final_result = consolidate_messages(results, "sheets", "schema")

    return final_result, loaded_sheets


def consolidate_messages(
    results: list[ValidationResult], item_type: str, item_source: str
) -> ValidationResult | None:
    """Consolidates messages. Useful when the messages are the same except for
    different sheets or columns. eg: get_schema_loaded_sheets

    Args:
        results (list[ValidationResult]): list of validation results
        item_type (str): type of item being consolidated. 'sheets' or 'columns'
        item_source (str): source of item being consolidated. 'schema' or 'excel'
        rule (str): calling validation rule

    Returns:
        returns a consolidated result or None if no results
    """
    items: list[str] = []
    # column_items: dict[str, list[str]] = {}

    if len(results) > 1:
        for result in results:
            if result.column_name is not None and item_type == "columns":
                items.append(result.column_name)
                # if result.sheet_name is not None:
                #     if result.sheet_name in column_items:
                #         column_items[result.sheet_name].append(result.column_name)
                #     else:
                #         column_items[result.sheet_name] = [result.column_name]

            if result.sheet_name is not None and item_type == "sheets":
                items.append(result.sheet_name)

        result = ValidationResult(
            message=localise(
                "schema_helpers.missing_items",
                item_type=item_type,
                item_source=item_source,
                count=len(items),
            ),
            severity=SeverityLevel.ERROR,
            details={f"missing_{item_type}": items},  # if item_type == "sheets" else column_items},
        )
        return result
    elif len(results) == 1:
        return results[0]
    else:
        return None
