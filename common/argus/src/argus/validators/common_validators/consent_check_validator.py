from typing import override

import polars as pl

from ...loaders.base_excel_loader import ExcelLoaderData
from ...models.base_dataset_schemas import BaseDatasetSchema
from ..base import (
    BaseValidator,
    MissingComponentsError,
    SeverityLevel,
    ValidationResult,
    ValidatorResponse,
)
from ..helpers.data_helpers import (
    get_data_loaded_columns,
    get_data_loaded_sheets,
    get_data_sheet_ids,
)
from ..helpers.schema_helpers import (
    get_schema_loaded_column,
    get_schema_loaded_sheets,
    get_schema_process_value,
)


class ConsentCheck(BaseValidator):
    """Checks that records in raw_data that did not provide consent are
    not present in clean_data.

    Expects process_values to be present for the `raw_data_sheet` schema sheet
    in the `consent` column to store the values considered to be giving consent.

    Docs Site Reference:
        Individual validator checks and severities:
            `/Argus/Validators/Common/ConsentCheck.md`

    Args:
        schema (BaseDatasetSchema): dataset schema
        raw_data_sheet (str, optional):
            schema raw_data sheet name. Defaults to 'raw_data'.
        clean_data_sheet (str, optional):
            shema clean_data sheet name. Defaults to 'clean_data'.
        schema_consent_column (str, optional):
            column in raw_data that gives consent value. Defaults to 'consent'.
    """

    def __init__(
        self,
        schema: BaseDatasetSchema,
        raw_data_sheet: str = "raw_data",
        clean_data_sheet: str = "clean_data",
        schema_consent_column: str = "consent",
    ) -> None:
        self.raw_data_sheet: str = raw_data_sheet
        self.clean_data_sheet: str = clean_data_sheet
        self.schema: BaseDatasetSchema = schema
        self.schema_consent_column: str = schema_consent_column
        self.process_value_map_name: str = "consent_check_validation"

    @property
    @override
    def name(self) -> str:
        return "ConsentCheck"

    @override
    def validate(self, data: ExcelLoaderData, **kwargs: str | int | float) -> ValidatorResponse:
        """Run the validation against the loaded data.

        Args:
            data (ExcelLoaderData): data to be validated

        Returns:
            List of validation errors.

        """
        with self._validation() as response:
            results: list[ValidationResult] = []

            result, data_loaded_sheets = get_data_loaded_sheets(
                data=data,
                sheet_names=[self.clean_data_sheet, self.raw_data_sheet],
            )

            if result is not None:
                raise MissingComponentsError([result])

            result, data_loaded_columns = get_data_loaded_columns(
                data={self.schema_consent_column: data_loaded_sheets[self.raw_data_sheet]},
            )

            if result is not None:
                raise MissingComponentsError([result])

            result, schema_loaded_sheets = get_schema_loaded_sheets(
                schema=self.schema, sheet_names=[self.raw_data_sheet]
            )

            if result is not None:
                raise MissingComponentsError([result])

            schema_consent_column_result = get_schema_loaded_column(
                schema_loaded_sheets[self.raw_data_sheet],
                data_loaded_columns[self.schema_consent_column].schema_column_name,
            )
            if isinstance(schema_consent_column_result, ValidationResult):
                raise MissingComponentsError([schema_consent_column_result])
            schema_consent_column = schema_consent_column_result

            consent_values_result = get_schema_process_value(
                self.process_value_map_name,
                self.raw_data_sheet,
                schema_consent_column,
            )
            if isinstance(consent_values_result, ValidationResult):
                raise MissingComponentsError([consent_values_result])
            consent_values = consent_values_result

            result, data_sheet_ids = get_data_sheet_ids(
                schema=self.schema,
                data={
                    self.clean_data_sheet: data_loaded_sheets[self.clean_data_sheet],
                    self.raw_data_sheet: data_loaded_sheets[self.raw_data_sheet],
                },
            )

            if result:
                raise MissingComponentsError(result)

            raw_data_id_column = data_sheet_ids[self.raw_data_sheet][0]
            clean_data_id_column = data_sheet_ids[self.clean_data_sheet][0]

            # get records that have not provided consent
            raw_data_filter_df = (
                data_loaded_sheets[self.raw_data_sheet]
                .data.filter(
                    ~pl.col(data_loaded_columns[self.schema_consent_column].data_column_name)
                    .str.to_lowercase()
                    .is_in(consent_values.values)
                )
                .select(
                    [
                        raw_data_id_column.data_column_name,
                        data_loaded_columns[self.schema_consent_column].data_column_name,
                    ]
                )
            )

            if raw_data_filter_df.height > 0:
                # join to clean_data to see if clean_data contains any of the records
                clean_data_filter_df = data_loaded_sheets[self.clean_data_sheet].data.join(
                    other=raw_data_filter_df,
                    left_on=clean_data_id_column.data_column_name,
                    right_on=raw_data_id_column.data_column_name,
                    how="inner",
                )
                if clean_data_filter_df.height > 0:
                    results.append(
                        ValidationResult(
                            message=self.localise(
                                "consent_check_validator.consent_check",
                                count=clean_data_filter_df.height,
                                sheet=data_loaded_sheets[self.clean_data_sheet].data_sheet_name,
                            ),
                            severity=SeverityLevel.ERROR,
                            details=clean_data_filter_df.select(
                                [clean_data_id_column.data_column_name]
                            ).to_dict(as_series=False),
                        )
                    )

            response.details.extend(results)
        return response
