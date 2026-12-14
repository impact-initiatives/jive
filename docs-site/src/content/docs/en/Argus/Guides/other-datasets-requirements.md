---
title: "Requirements for \"Other\" Datasets"
description: "When Argus does not have a schema for a particular programme, it attempts to build one dynamically. For this to work the dataset must stil follow a set…"
---

When `Argus` does not have a schema for a particular programme, it attempts to build one dynamically. For this to work the dataset must stil follow a set of requirements around sheet and column names and what sheets and columns are required.

This is an extension of the minimum standards checklist. It lists additional requirements for datasets to help ensure that they can properly undergo all required validation steps in `Argus`.

**NOTE**: 
- Check the [schema files](https://github.com/impact-initiatives/jive/tree/main/common/argus_schemas/other) to get the exact current requirements for the base sheets.
- The code that implements this is [available here](https://github.com/impact-initiatives/jive/blob/main/common/argus/src/argus/models/dynamic_schema.py) with an explanation of the process [available here](dynamic-schema-generation.md).

## Quant Data Cleaning

Other datasets will require a base list of sheets to be present. The dataset is analysed to classify the other sheets. This includes checking if loops are present.

### Regarding Loops

#### Parent Sheets

If there are loops it is expected that there will be both a parent ‘raw’ data sheet and a parent ‘clean’ data sheet. Child sheets are expected to have a column that links to the parent sheet.

#### Cleaning Logs

The number of cleaning logs is flexible.

**One cleaning log:** If there is one cleaning log for the entire dataset it should contain ID columns for the parent clean data sheet and each of the child sheets (if present). This allows the validation process to determine which sheet the cleaning log record relates to. The ID column names should match the ID column names in the parent and child sheets.

**Multiple cleaning logs:** If there are individual cleaning logs for parents and children then only one ID column which links to the relevant clean data sheet is required. 

#### Deletion Logs

Same as for cleaning logs.

### Base Sheets

Sheet and column names listed below should be exact matches.

| **Sheet Name** | **Expected Columns** | **Notes** |
| --- | --- | --- |
| survey |   All survey columns exported from Kobo should be included  |  |
| choices |   All survey columns exported from Kobo should be included  |  |
| read_me |  |  |
| checklist_data_cleaning |  |  |
| variable_tracker | Columns in minimum standards checklist |  |
| sampling_info | Columns in minimum standards checklist | Mandatory when weights are added, otherwise optional |
| enumerator_performance_log |  | Optional |


### Other Sheets

For other sheets, there is some flexibility in their naming but each name must contain certain identifying information. The requirements differ slightly if there are parent-child relationships from loops.

#### Parent Sheets or No Loops

When there are parent sheets due to loops or if there are no loops the following sheets and naming conventions are required. 

The specific names for the sheets is flexible as long as the specified naming requirements are met. 

| **Sheet Type** | **Naming Requirements** | **Expected Columns** | **Notes** |
| --- | --- | --- | --- |
| raw_data | Name must include ‘raw_data’ |   • A unique ID column. Eg: uuid<br>• consent<br>• _id | _id is a kobo generated column |
| clean_data | Name must include ‘clean_data’ |   • A unique ID column. Eg: uuid<br>• _id | Stratum only required for weighted analysis though this is not currently being checked.<br><br>_id is a kobo generated column |
| cleaning_log<br>(if one sheet per dataset) | Name must include ‘cleaning_log’ |   • ID column/s for the Parent sheet and each of the child sheets (if there are loops).<br>• old_value<br>• new_value<br>• change_type<br>• variable | ID column names should match those of the parent and child sheets. |
| deletion_log<br>(if one sheet per dataset) | Name must include ‘deletion_log’ |   •  A unique ID column. Eg: uuid |  |
#### Child Sheets From Loops

The specific names for the sheets is flexible as long as the specified naming requirements are met. 

ID column names for child sheets is flexible but the name should be consistent between linked sheets.

| **Sheet Type** | **Naming Requirements** | **Expected Columns** | **Notes** |
| --- | --- | --- | --- |
| raw_data | Name must include ‘raw_data’ |   • ID column of the parent sheet<br>• A unique id column |  |
| clean_data | Name must include ‘clean_data’ |   • ID column of the parent sheet<br>  • A unique id column | _id is a kobo generated column |
| cleaning_log <br>(if one sheet for each parent and child sheet) | Name must include ‘cleaning_log’ |   • ID Column of the linked sheet<br>  • old_value <br>  • new_value <br>  • change_type <br>  • variable | ID column name should match that of the linked parent or child sheets. |
| deletion_log <br>(if one sheet for each parent and child sheet) | Name must include ‘deletion_log’ |  - ID Column of the linked sheet <br>  • reason_deletion | ID column name should match that of the linked parent or child sheets. |

## Quant Data Analysis

### Base Sheets

Sheet and column names listed below should be exact matches.

| **Sheet Name** | **Expected Columns** | **Notes** |
| --- | --- | --- |
| survey |   All survey columns exported from Kobo should be included  |  |
| choices |   All survey columns exported from Kobo should be included  |  |
| read_me |  |  |
| checklist_data_analysis |  |  |
| composite_indicators | Columns in minimum standards checklist |  |

### Other Sheets
| **Sheet Type** | **Naming Requirements** | **Expected Columns** | **Notes** |
| --- | --- | --- | --- |
| analysis_table | Name must include ‘analysis’ |    |  |

