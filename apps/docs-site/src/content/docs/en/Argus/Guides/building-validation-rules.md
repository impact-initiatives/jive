---
title: "Building Validation Rules"
description: "This provides an overview on how individual validation rules are built, structured and integrate with the Argus framework."
---

This provides an overview on how individual validation rules are built, structured and integrate with the `Argus` framework.

## Base Structure

### Base validator class

All validators follow a similar structure and logical workflow. To begin with, each validator inherits from the `BaseValidator` class to ensure that the required methods are implemented and that they can be integrated into the wider `Argus` framework. This base class has the following methods.

| Method | Description |
| --- | --- |
| `name` | Name of the validator. Used as part of validation messages. |
| `validate` | Used to run the validation process. Returns a list of validation results |
| `localise` | Method to link the language service. Used to build a message in the required language, if available.  |
| `_validation` | A context manager used for controlling the response of the validator |

### Validator Response

Each validator returns a response with a set structure. This is managed in the `ValidatorResponse` class. This ensures that any tools that integrate with `Argus`get results in a consistent way. This class includes the following:

| Parameter | Description |
| --- | --- |
| `name` | Name of the validator. |
| `details` | A list of validation rule results (`ValidationResult`) |
| `result` | The overall result of the validator. |

The `result` will be one of the options stored in `ValidatorResult`. This includes the following options:

| Parameter | Description |
| --- | --- |
| `ORCHESTRATOR_ERROR` | There was an application specific error. I.e, a python error, issues loading the file or schema. |
| `VALIDATOR_ERROR` | There was a critical error with a validation rule that prevents it from completing. I.e, a python error |
| `MISSING_COMPONENTS` | The validator cannot find components required to run the validation process. I.e, missing a sheet or column |
| `RUN_SUCCESSFULLY` | The validator completed successfully but contains `warnings` or `errors`. |
| `PASSED` | The validator completed successfully without and `warnings` or `errors`.  |
| `PENDING` | Default value. This should not actually be returned. |


### Validation Rules

All validators can return validation details. Details are all based on the class `ValidationResult`. This class includes the following:

| Parameter | Description  |
| --- | --- |
| `message` | Validation message. If this is a user specific message then this should utilise the _ method above |
| `severity` | The severity of the result. This is based on the `SeverityLevel` class to ensure all messages use the same severity.  |
| `sheet_name` | The excel or schema sheet related to the validation result, if relevant |
| `column_name` | The excel or schema sheet column related to the validation result, if relevant |
| `details` | Additional details in a structured format. This could include records that failed a validation result, for example. |

The severity of messages can be defined as one of the options in `SeverityLevel`. This currently has the following options:

| Severity | Description |
| --- | --- |
| `INFO` | Information related to a process. For example, if a column was fuzzy matched |
| `WARNING` | A non critical warning that users should check. For example, possible PII data or multiple cleaning log records for the same uuid and question |
| `ERROR` | A critical error that users should address. For example, differences between clean and raw data not found in the cleaning log. |
| `ADMIN_INFO` | Info intended for GDT that could be useful for monitoring or debugging a process |
| `ADMIN_ERROR` | Errors related to the validation framework. Eg, python related errors. |

### Validation Messages

Validation messages should be specified in the translation files. For details on creating and managing these check the [i18n documentation](https://github.com/impact-initiatives/jive/blob/main/common/jive_i18n/README.md).

## Building a New Validator

New validators should be stored in `validators` under either `common_validators`  for non-programme specific validators or `data_validators` or `"programme_type"` for programme specific validators like `jmmi`.  

A new validator will have a structure similar to this:

```python
from ...validators.base import BaseValidator, SeverityLevel, ValidationResult
from ...models.base_dataset import BaseDatasetSchema
# other relevant imports
class NewValidator(BaseValidator):

    @property
    @override
    def name(self) -> str:
        return "NewValidator"

    def __init__(self, schema: BaseDatasetSchema):
        self.schema: BaseDatasetSchema = schema
        # other paramaters

		@override
    def validate(self, data: ExcelLoaderData) -> ValidatorResponse:
		    with self._validation() as response:
			    results: list[ValidationResult] = []
			    # check required sheets/columns etc exists
				    # return validation errors if required items are not found
			    # perform actual validation logic
				    # return validation errors as appropriate
				    
				   response.details.extend(results)
        return response
```

### init Parameters

To allow rules to be run by different datasets it may be useful to specify parameters in the `init` function. This could include, sheet names, column names or other required parameters. For example, the `RawToCleanToLog` validator, which checks that all the required values are in a cleaning log and that all cleaning log values are reflected in the clean data sheet, has the following parameters:

```python
schema: BaseDatasetSchema,
clean_data_sheet: str = "clean_data",
raw_data_sheet: str = "raw_data",
cleaning_log_sheet: str | None = "cleaning_log",
cleaning_log_new_value_column: str = "new_value",
cleaning_log_old_value_column: str = "old_value",
cleaning_log_question_column: str = "question",
cleaning_log_change_type_column: str = "change_type"
```

This allows the same validator to be used when items are named differently between datasets or sheets. For example, when there are loops with multiple cleaning logs, clean data sheets and raw data sheets.

### Validate Method

The validate method will generally follow a similar workflow. Initially, the process will check if the required sheets and columns can be found. This could include checking for linkable Id columns. If any of the required items are not found a validation error is generated and the process will end.

To help with this step a number of helper functions exist in `validators/data_helpers.py` and `validators/schema_helpers.py`. These include functions for loading required schema or data sheets and columns, finding linkable id columns, getting process value maps etc. These functions also return validation errors when something is not found which helps to standardise some of the error messages. This also simplifies the creation of new validation rules and reduces the code in each validator making it more readable.

Once all the required sheets, columns etc have been checked/loaded then the actual validation process logic can begin. Generally, if there are any validation errors in this process a validation result will be created. This could include row level specific details. Depending on the validator, multiple validation results with different severities could be returned. 

At the end of the process, or whenever the process returns, a list of `ValidationResult` will be returned containing all the results generated by the process.

## Using the New Validator

To make the validator available to datasets, some reference files need to be updated. 

First, update the relevant `__init__.py` file to import the validator.

```python
# src/argus/validators/common_validators/__init__.py
from .new_validator import (
    NewValidator,  # noqa: F401  # pyright: ignore[reportUnusedImport]
)

...
__all__ = ["NewValidator", ...]
```

This first step isn’t mandatory but it helps to keep other files cleaner by reducing the length of the imports.

Then, the registry needs to be updated. A list of accepted validators is maintained in `models/resolver.py` in `VALIDATOR_REGISTRY`. Any new validation rules need to be imported and then added to this list.

```python
VALIDATOR_REGISTRY = {
    "CleaningLogToCleanCheck": CleaningLogToCleanCheck,
    "ConsentCheck": ConsentCheck,
    "NewValidator": NewValidator
    ...}
```

Where `"NewValidator"` is the name that will be referenced in the `yaml` file.

Validators can then be linked to any relevant dataset. This is covered in Argus: Datasets and Schemas in `Specfying Validation Rules.`

### Add an Ovierview Document
All validators have user focused documentation listing its purpose, checks and related severities. These are used by `Hermes` and the documenation site. Add a file in the project to `apps/docs-site/src/content/docs/{en/fr}/Guides/Validators` in the appropriate section. It must have the same name as the name property in the validator:
```python
def name(self) -> str:
    return "NewValidator"  # file must have this name.
```