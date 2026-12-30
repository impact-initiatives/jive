---
title: "Requirements for \"Other\" Datasets"
description: "When Argus does not have a schema for a particular programme, it attempts to build one dynamically."
sidebar:
  order: 5
---

When `Argus` does not have a schema for a particular programme, it attempts to build one dynamically. For this to work the dataset must still follow a set of requirements around sheet and column names and what sheets and columns are required.

This is an extension of the [Quant Data Cleaning Minimum Standards](https://acted.sharepoint.com/:x:/r/sites/IMPACT-Research/_layouts/15/doc2.aspx?sourcedoc=%7BE5FFC734-6939-46A0-8B13-B57357F83022%7D&file=Checklist-Template_Quant-Data%20Cleaning_Min%20Standards_v1.2_2026-03.xlsx&nav=MTVfezUzOENFNDQ1LTg5RDktNEQ1Ni04NjBFLUQ1Rjk5NkY1RUQyQX0&action=default&mobileredirect=true) and the [Quant Data Analysis Minimum Standards](https://acted.sharepoint.com/:x:/r/sites/IMPACT-Research/_layouts/15/Doc.aspx?sourcedoc=%7BD527AB3C-69BD-4D89-9F61-4CEEEC094EEC%7D&file=Checklist-Template_Quant-Data%20Analysis_Min%20Standards_v1.2_2026-03.xlsx&nav=MTVfe0IwOTI1RTE4LTNCMzktNDNDMS1BOThCLTRDNDM0MUQ0MzU2N30&action=default&mobileredirect=true). It lists additional requirements for datasets to help ensure that datasets can properly undergo all required validation steps in `Argus`.

**NOTE**:
- Check the [schema files](https://github.com/impact-initiatives/jive/tree/main/common/argus_schemas/other) to get the current requirements for the base sheets.
- The code that implements this is [available here](https://github.com/impact-initiatives/jive/blob/main/common/argus/src/argus/models/dynamic_schema.py) with an explanation of the process [available here](/jive/en/argus/guides/dynamic-schema-generation/).

## Quant Data Cleaning

Other datasets will require a base list of sheets to be present. The dataset is analysed to classify the other sheets. This includes checking if loops are present.

### Regarding Loops

#### Parent Sheets

If there are loops it is expected that there will be both a parent `raw_data` sheet and a parent `clean_data` sheet. Child sheets are expected to have a column that links to the parent sheet.

#### Cleaning Logs

There should be one `cleaning_log` sheet per `clean_data` sheet. It should contain an Id column that links to the `clean_data` sheet.

#### Deletion Logs

There should be one `deletion_log` sheet per `raw_data` sheet if deletions were made for that `raw_data` sheet. It should contain an Id column that links to the `raw_data` sheet.

### Base Sheets

Sheet and column names listed below should be exact matches.

| **Sheet Name** | **Expected Columns** | **Notes** |
| --- | --- | --- |
| `survey` |   All survey columns exported from Kobo should be included  |  |
| `choices` |   All survey columns exported from Kobo should be included  |  |
| `read_me` |  |  |
| `checklist_data_cleaning` |  |  |
| `variable_tracker` | Columns in minimum standards checklist |  |
| `sampling_info` | Columns in minimum standards checklist | Mandatory when weights are added, otherwise optional |
| `enumerator_performance_log` |  | Optional |


### Dataset Sheets

For dataset sheets, there is some flexibility in their naming but each name must contain certain identifying information. The requirements differ slightly if there are parent-child relationships from loops.

#### Parent Sheets or No Loops

When there are parent sheets due to loops or if there are no loops the following sheets and naming conventions are required.

The specific names for the sheets is flexible as long as the specified naming requirements are met. The names are case-insensitive and the required text can be anywhere in the name. To improve the matching accuracy related sheets should have the same prefix/suffix (or no prefix/suffix if there are no loops). E.g:
- `clean_data`
- `raw_data`
- `cleaning_log`
- `deletion_log`

ID column names for sheets is flexible but the name should be consistent between  sheets. For example:
- `clean_data` has a unique non-null Id column `uuid`
- `raw_data` has a unique non-null Id column `uuid`
- `cleaning_log` has a non-null Id column `uuid` that links to `clean_data`
- `deletion_log` has a unique non-null Id column `uuid` that links to `raw_data`

| **Sheet Type** | **Naming Requirements** | **Expected Columns** | **Notes** |
| --- | --- | --- | --- |
| raw_data | Sheet name must include `raw_data` |   • A unique ID column. Eg: uuid<br>• consent<br>• _id | • _id is a Kobo generated column |
| clean_data | Sheet name must include `clean_data` |   • A unique ID column. Eg: uuid<br>• _id | • Stratum only required for weighted analysis though this is not currently being checked.<br><br>• _id is a kobo generated column |
| cleaning_log | Sheet name must include `cleaning_log` |   • ID column for the linked `clean_data` sheet.<br>• `old_value`<br>• `new_value`<br>• `change_type`<br>• `variable` | • ID column names should match that of the linked `clean_data` sheet. |
| deletion_log | Sheet name must include `deletion_log` |   •  A unique non-null ID column. Eg: uuid  <br>  • `reason_deletion` | • ID column names should match that of the linked `raw_data` sheet. |
#### Child Sheets From Loops

The specific names for the sheets is flexible as long as the specified naming requirements are met. The names are case-insensitive and the required text can be anywhere in the name. To improve the matching accuracy related sheets should have the same prefix/suffix (or no prefix/suffix if there are no loops). For example:
- `hh_clean_data`
- `hh_raw_data`
- `hh_cleaning_log`
- `hh_deletion_log`

ID column names for child sheets is flexible but the name should be consistent between linked sheets. For example:
- `edu_clean_data` has a unique non-null Id column `edu_person_id` and a link to the parent sheet `hh_clean_data` with `uuid`.
- `edu_raw_data` has a unique non-null Id column `edu_person_id` and a link to the parent sheet `hh_raw_data` with `uuid`.
- `edu_cleaning_log` has a non-null Id column `edu_person_id` that links to `edu_clean_data`
- `edu_deletion_log` has a unique non-null Id column `edu_person_id` that links to `edu_raw_data`

| **Sheet Type** | **Naming Requirements** | **Expected Columns** | **Notes** |
| --- | --- | --- | --- |
| raw_data | Sheet name must include `raw_data` |   • A non-null ID column that links to the parent `raw_data` sheet<br>• A unique non-null id column | • Parent ID column name should match that of the parent `raw_data` sheet. |
| clean_data | Sheet name must include `clean_data` |   • A non-null ID column that links to the parent `clean_data` sheet<br>  • A unique non-null id column | • Parent ID column name should match that of the parent `raw_data` sheet. <br> • _id is a Kobo generated column |
| cleaning_log  | Sheet name must include `cleaning_log` |   • A non-null ID Column of the linked `clean_data` sheet<br>  • `old_value` <br>  • `new_value` <br>  • `change_type` <br>  • `variable` | • ID column name should match that of the linked `clean_data` sheet. |
| deletion_log  | Sheet name must include `deletion_log` |  • A unique non-null ID Column of the linked `raw_data` sheet <br>  • `reason_deletion` | • ID column name should match that of the linked `raw_data` sheet. |

## Quant Data Analysis

### Base Sheets

Sheet and column names listed below should be exact matches.

| **Sheet Name** | **Expected Columns** | **Notes** |
| --- | --- | --- |
| `survey` |   All survey columns exported from Kobo should be included  |  |
| `choices` |   All survey columns exported from Kobo should be included  |  |
| `read_me` |  |  |
| `checklist_data_analysis` |  |  |
| `composite_indicators` | Columns in minimum standards checklist |  |

### Dataset Sheets
| **Sheet Type** | **Naming Requirements** | **Expected Columns** | **Notes** |
| --- | --- | --- | --- |
| `analysis_table` | Name must include `analysis` |    | • Multiple `analysis` tables are allowed. |
