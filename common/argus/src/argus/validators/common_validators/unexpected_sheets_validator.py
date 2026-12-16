from typing import override

from ...loaders.base_excel_loader import ExcelLoaderData
from ..base import (
    BaseValidator,
    SeverityLevel,
    ValidationResult,
    ValidatorResponse,
)


class UnexpectedSheetsCheck(BaseValidator):
    """Checks to see if there are any unexpected sheets
    across a dataset.

    Docs Site Reference
    ----------
    Individual validator checks and severities:
        `/Argus/Validators/Common/UnexpectedSheetsCheck.md`

    Args
    ----------
    schema (BaseDatasetSchema):
        schema for the dataset

    """

    @property
    @override
    def name(self) -> str:
        return "UnexpectedSheetsCheck"

    @override
    def validate(self, data: ExcelLoaderData, **kwargs: str | int | float) -> ValidatorResponse:
        """Run the validation against the loaded data.

        Returns:
            List[ValidatorResponse]: List of validation errors.

        Parameters
        ----------
        data (ExcelLoaderData): data to be validated
        """
        with self._validation() as response:
            results: list[ValidationResult] = []

            if data.unexpected_sheets:
                results.append(
                    ValidationResult(
                        message=self.localise(
                            "unexpected_sheets_validator.unexpected_sheets",
                            count=len(data.unexpected_sheets),
                        ),
                        severity=SeverityLevel.WARNING,
                        details={"unexpected_sheets": data.unexpected_sheets},
                    )
                )

            if data.hidden_sheets:
                results.append(
                    ValidationResult(
                        message=self.localise(
                            "unexpected_sheets_validator.hidden_sheets",
                            count=len(data.hidden_sheets),
                        ),
                        severity=SeverityLevel.ERROR,
                        details={"hidden_sheets": data.hidden_sheets},
                    )
                )

            response.details.extend(results)
        return response
