---
title: "Datasets and Schemas"
description: "This guide provides an overview on how to create and manage datasets and schemas used as part of the Argus data validation process."
sidebar:
  order: 1
---

This guide provides an overview on how to create and manage datasets and schemas used as part of the Argus data validation process.

## What is in a dataset schema?

Every dataset will have a structure, or schema, which defines what sheets and columns it contains as well as some metadata required for the matching and validation processes. This structure is defined by inheriting from `BaseDatasetSchema` and includes the following:

| Variable | Description |
| --- | --- |
| `programme_type` | Type of the programme. eg: jmmi, msna. This is referenced in other parts of the code to get the correct schema. |
| `output_type` | Type of output being validated. eg: dataset, analysis. This is referenced in other parts of the code to get the correct schema. |
| `schema_loaded_sheets` | A list of dataset excel sheets that will be loaded |
| `schema_unloaded_sheets` | A list of dataset excel sheets that will be expected but not loaded |

Each of the sheets in `schema_loaded_sheets` and `schema_unloaded_sheets` allows some sheet specific properties to be specified. This is defined in `SchemaSheetMap` and includes the following:
| Variable | Description |
| --- | --- |
| `standard_name` | A standardised name for the sheet. This is often referenced as part of data validation rules and the schema and excel sheet matching process. |
| `alternate_names` | A list of accepted alternate names. These are used for matching the schema sheet and excel sheet |
| `columns` | A list of columns expected in the sheet |
| `parent_sheet` | The name of the parent sheet. This could be:<br>• `raw_data` sheet linked to a `deletion_log` sheet<br>• `clean_data` sheet linked to a `cleaning_log` sheet<br>• repeat group sheet linked to a parent sheet<br>These are used to dynamically create validation rules. |
| `parent_linking_column` | The column that links the sheet to the `parent_sheet` (foreign key).  |
| `linked_sheet` | Linked sheet for `clean_data` and `raw_data` sheets. For example, a `clean_data` sheet might have a linked `raw_data` sheet and vice versa.<br>These are used to dynamically create validation rules. |
| `linked_log` | Log sheet linked to a `clean_data` or `raw_data` sheet. This would be:<br>• a `cleaning_log` sheet for a `clean_data` sheet<br>• a `deletion_log` sheet for a `raw_data` sheet<br>These are used to dynamically create validation rules. |
| `required` | If the sheet is mandatory. Defaults to `True` |
| `allow_fuzzy_matching` | Option to allow fuzzy matching when matching the sheet to an excel sheet. Defaults to `True`. |
| `matching_term` | A search term to match against excel sheets for when a schema sheet could have multiple excel sheets.<br><br>For example, the data analysis checklist requires a sheet for `analysis_table`. There could be multiple analysis tables so a `matching_term` can be set for the word `analysis` which would find sheets with the work `analysis` in it.<br><br>If setting this `allow_fuzzy_matching` is ignored. |
| `matching_term_ignore` | A list of terms.<br><br>When matching based on `matching_term`, if an excel sheet contains one of these terms when `matching_term` is found do not accept the match.<br><br>For example, if there is a sheet called `checklist_data_analysis` then this sheet should be ignored when matching against a `matching_term` of `analysis` so the term `checklist` can be added to `matching_term_ignore`. |
| `classification` | What type of sheet it is. Eg: raw_data_sheet. Must be an option from `SheetClassification`.<br><br>Currently used to filter out some sheets from validation rules like raw_data sheets from the unique column check.<br><br>Also used to dynamically build some validation rules when there is a defined schema. |

Note: some of these properties are ignored for `schema_unloaded_sheets` including `columns`.

Each of the columns in `columns` allows some properties to be specified. This is defined in `SchemaColumnMap`and includes the following:
| Variable | Description |
| --- | --- |
| `standard_name` | A standardised name for the column. This is often referenced as part of data validation rules and the schema and excel sheet matching process. |
| `alternate_names` | A list of accepted alternate names. These are used for matching the schema sheet columns and excel sheet columns |
| `is_unique` | If the column should contain unique values. Defaults to `False`. |
| `process_values` | Stores values that are used for specific validation rules are stored.  |
| `allow_fuzzy_matching` | Option to allow fuzzy matching when matching the column to an excel column. Defaults to `True`. |
| `required` | If the column is required. Defaults to `True`. |
| `allow_empty_values` | If the column allows values to be empty. Defaults to `True`. |

`process_values` allow the storage of specific properties used for validation rules. For example, it can store which values represent a survey participant giving consent in the `consent` column (eg, ‘yes’ or ‘oui’) or which values in the cleaning_log `change_type` column reflect that a change was made. This is defined in `ProcessValueMap` and allows the following properties to be specified:
| Variable | Description |
| --- | --- |
| `process_name` | Name of the process the values are used for. This is referenced in the relevant validation rules |
| `values` | The values needed/expected for the relevant process. |
### Updating Schema Parameters

If updating any of the schema parameters (name, default value etc) its likely that the schema files that reference these parameters in the [argus schemas repository](https://github.com/impact-initiatives/jive/tree/main/common/argus_schemas) will need to be updated too.

### Example Dataset Schema Components

A sheet that only has one expected column

```python
SchemaSheetMap(
    standard_name="deletion_log",
    parent_sheet="raw_data",
    alternate_names=[],
    columns=[
        SchemaColumnMap(standard_name="uuid", alternate_names=["_uuid"], is_unique=True)
    ],
)
```

A sheet that expects multiple columns  witch include process values

```python
SchemaSheetMap(
    standard_name="survey",
    alternate_names=["kobo_survey"],
    columns=[
        SchemaColumnMap(
            standard_name="type",
            process_values=[
                ProcessValueMap(
                    process_name="data_type_numeric_check",
                    values=["integer", "decimal"],
                ),
                ProcessValueMap(
                    process_name="data_type_temporal_check", values=["date"]
                ),
            ],
        ),
        SchemaColumnMap(standard_name="name"),
        SchemaColumnMap(standard_name="calculation"),
    ],
)
```

## Building a Schema

Schemas and (most of) their required validation rules are maintained as `yaml` files in a separate repository. This allows schemas to be created, maintained and deployed independently of Argus. Changing a schema does not require Jive or Argus to be re-deployed as long as the underlying functionality and naming conventions are used.

Check the `readme` for file naming and directory structure requirements.

### Component Structures

Components in `yaml` files have to be mapped back to their relevant classes (introduced above). As such the naming has to match. For example, the same survey component shown above will look something like this

```yaml
survey:
    standard_name: "survey"
    alternate_names: ["kobo_survey"]
    columns:
      - standard_name: "type"
        process_values:
          - process_name: "data_type_numeric_check"
            values: ["integer", "decimal"]
          - process_name: "data_type_temporal_check"
            values: ["date"]
      - standard_name: "name"
      - standard_name: "calculation"
```

### Shared Components

Many schemas have similar or identical components. To reduce duplicated code and to simplify the process of creating schemas many common components are stored in a `schema_defaults.yaml` file. For components shared between programmes, these should be stored in  `common/schema_defaults.yaml`. For programme specific shared components, these should be stored in `{programme}/config/schema_defaults.yaml`.

To use shared components you can specify some of the following in the schema file.

- `$use`: reference an existing component (column, list of columns, sheet)
- `overload`: replace a parameter of an existing component
- `$append_columns`:  update a parameter of an existing sheet component

For example:

```yaml
# reference an existing component using $use
raw_data:
    standard_name: "raw_data"
    allow_fuzzy_matching: false
    columns:
      - $use: uuid_column

  uuid_column:
    standard_name: "uuid"
    alternate_names: ["_uuid"]
    is_unique: true
    allow_fuzzy_matching: false
    
# replace a paramater of an exting component

- $use: raw_data
	override:
		allow_fuzzy_matching: true
		linked_sheet: "clean_data"
		
# update a paramater of an existing component
- $use: raw_data
    $append_columns:
      - $use: some_existing_column # default column
      - standard_name: "Some_new_column" # new column
        alternate_names: ["new_column"]
```

### Creating a new schema

Schema files are mapped back to classes in Argus and so need to contain the same properties mentioned above. These include:

```yaml
# if importing the shared components
_imports:
  - "../../../common/schema_defaults.yaml"
  - "../../config/schema_defaults.yaml" 
#set the dataset here. This should be a combination of
# the programme type and output type. eg jmmi dataset, msna analysis
programme_type: ""
output_type: ""

schema_loaded_sheets:
# list loaded sheets 
schema_unloaded_sheets:
# list unloaded sheets
```

Add the required sheets and columns

```yaml
_imports:
  - "../../../common/schema_defaults.yaml"
  - "../../config/schema_defaults.yaml" 

programme_type: "jmmi"
output_type: "dataset"

schema_loaded_sheets:
# reuse sheets from defaults.
  - $use: raw_data  
  - $use: clean_data
# or create new ones
	- standard_name: "choices"
	  allow_fuzzy_matching: false
	  columns:
	    - standard_name: "list_name"
	    - standard_name: "name"
# or modify one of the defaults
  - $use: deletion_log
	      $append_columns:
	          - $use: _id_column
```

### Schema Validation

Schemas are only partially validated. If a file specifies a parameter that does not exist on the class object an error will be generated. However if the ordering of `$append_columns` or `override` is incorrect the values may just be ignored. 

## Specifying Validation Rules

There are two places a validation rule can be specified for a schema. Some validation rules are built into the `argus` framework and created dynamically while others are manually specified in a dataset `yaml` file. The choice will depend on:

- Is it programme specific (eg, jmmi only)? Then use option 1.
- Is it generic and dependent on specific sheets or combinations of sheets and would it apply to all related datasets that have these sheets? Option 2 would allow this to be built dynamically for all relevant datasets - many common validation rules are currently created this way. Option 1 would require it be manually specified for each dataset.
- Is it generic and not dependent on specific sheets? Currently these are part of option 1 but they could also be part of option 2.

If building/managing a validator `yaml` file, check first what validation rules are handled dynamically so as to not duplicate what rules are run on a dataset.

### Option 1: adding to a `yaml` file

Rules that are programme specific or not related to specific schema sheets should be added to the relevant `yaml` files.

They are listed in the following format

```yaml
validators:
  - type: "MissingSheetsCheck"
    
  - type: "UnexpectedSheetsCheck"
```

The value of `type` must match the name of the `class` in `argus`.  If a match is not found then an error is returned. 

Parameters for validators can also be set and must match those in the class.

```yaml
 - type: "CrossSheetIdCheck"
    kwargs:
      master_sheet: "clean_data"
      child_sheets: 
        - "cleaning_log"
```

Many validators require the `schema` parameter. This does not need to be specified in the `yaml` file - it is handled internally by `argus`.

A list of accepted validators is maintained in `models/resolver.py` in `VALIDATOR_REGISTRY`. Any new validation rules need to be added to this list.

### Option 2: adding to dynamic validator creation process

Many of the common validation rules that depend on particular sheets (`clean_data`, `raw_data`, `deletion_log` or `cleaning_log`) are built dynamically based on the schema. This is handled in `models/base_dataset` in `build_validators`. If a new validation rule is generic (not programme specific) and has parameters for the sheets mentioned above then the validation rule should be added here.

## Using a new schema

Once the two files have been created a few simple steps need to be followed in order to use it

1. Commit the changes to the argus schemas repository
2. Create a new release for the argus schemas repository
3. When calling `run_all` in argus, pass in the relevant `programme_type` and `output_type`  parameters. 
