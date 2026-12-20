---
title: "Orchestrator"
description: "This provides an overview of how the Orchestrator processes an excel file and performs the required validation rules as part of a validation pipeline."
sidebar:
  order: 3
---

This provides an overview of how the Orchestrator processes an excel file and performs the required validation rules as part of a validation pipeline.

## What is the Orchestrator

The orchestrator is the entry point for processing an excel file. It is responsible for overseeing  loading the correct dataset schema, loading the excel file, performing all the validation rules and returning the results as `ValidatorResponse`. It is included in `ValidationPipeline` and should be executed through the `run_all` method.

## Running the pipeline

Running the pipeline is fairly straightforward. It could look something like this:

```python
from orchestrator.validation_pipeline import ValidationPipeline

pipeline = ValidationPipeline()
results = pipeline.run_all(
    filepath="path/to/excel/file.xlsx",  # or bytes stream
    programme_type="whatever_programme_type",  # jmmi etc
    output_type="whatever_output_type",  # dataset, analysis
    locale="en",  # language for the validation messages, if supported
)
# do something with results
```

The pipeline `run_all` method has the following parameters

| Parameter | Description |
| --- | --- |
| `filepath` | The Excel file. Can be one of the following: `Path` | `str` | `BinaryIO` | `bytes` |
| `programme_type` | The type of programme for the excel file. Eg: jmmi, other |
| `output_type` | The type of output for the excel file. E.g: dataset, analysis |
| `locale` | The language requested for the validation messages. This only supports messages related to the specific validation rules. Admin related messages are currently not affected. If no message for the requested language is available it falls back to English. |

The method returns `PipelineResponse` and includes:

```json
"success": bool,
   "summary": {
         // counts of the severities of the validation results
      "error": int,
      "warning": int,
      "info": int,
      "passed": int,
      "admin_error": int,
      "admin_info": int,
   },
   // details of all the validator responses (ValidatorResponse)
   "error":       [...],  
   "warning":     [...],  
   "info":        [...],
   "passed":      [...],  
   "admin_error": [...],  
   "admin_info":  [...],  
   "metadata": {
      "programme_type": str,
      "output_type": str,
      "validation_date": datetime,
      "file_name": str
   },
```

See [validators](/jive/en/argus/guides/building-validation-rules/) for details on `ValidatorResponse`

## What the pipeline actually does

The pipeline follows a series of steps.

1. The dataset schema is loaded based on the `programme_type` and `output_type`. If a provided `programme_type` and `output_type` is not supported it falls back to the dynamic schema.
2. The schema is validated. This checks that the schema does not contain duplicate sheets or columns. If there are any errors the process ends and returns the errors. See [loading Excel files](/jive/en/argus/guides/loading-and-matching-excel-files/) for details on how dataset schemas are created.
3. The excel file is loaded. See this for more details on this process. If there are any errors the process ends and returns the errors.
4. If using a dynamically created schema, the process to create this is run.
5. Each of the validation rules for the dataset is run. All validation responses are accumulated.
6. The validation messages and some summary statistics are converted to `json` in `_compile_results` and returned.

```mermaid
%% Flowchart
graph TD

A[run_all] 
--> B[Load Dataset Schema] 
--> C[Validate Dataset Schema]
--> D[Load Excel File]
--> E{Supported Dataset?} 
E --> |Yes| F[Run Validators]
E --> |No| G[Dynamically Build Schema] 
G --> F
F --> H[Return Results]
B --> |Errors| H
C --> |Errors| H
D --> |Errors| H

```

## Making changes

If the parameters of `ValidationResult` or `ValidatorResponse`change then any applications that use the `Argus` validation process will also need to be updated.