---
title: "Dynamic Schema Generation"
description: "This provides an overview of how a schema is dynamically generated for datasets that do not have a standardised schema."
sidebar:
  order: 4
---

This provides an overview of how a schema is dynamically generated for datasets that do not have a standardised schema.

Many datasets are currently not standardised. This makes building a schema that integrates with Argus challenging. In order to do this certain assumptions need to be made on how the dataset is structured and what it contains. This has led to a [set of requirements](/jive/en/argus/guides/other-datasets-requirements/) that datasets should follow to allow them to be processed by the validator. By using these requirements and analysing a dataset it is possible to dynamically build a schema.

This process also supports datasets with loops.

## Base Requirements

Even though the schema is largely created dynamically there are still some sheets that are always assumed to be present. These are listed in [Other dataset requirements](/jive/en/argus/guides/other-datasets-requirements/).

**Note**: check the [schema files](https://github.com/impact-initiatives/jive/tree/main/common/argus_schemas/other) to get the current implementation for the base sheets.

## The Process

The dynamic schema generation process follows a series of steps as specified in `models/dynamic_schema.py`.

### Identification and Matching of Excel Sheets and Columns

This step analyses the excel data based on the requirements and is performed in `match_data`. It focuses on identifying `clean_data` sheets, `raw_data` sheets, `deletion_log` sheets and `cleaning_log` sheets and finding relationships between them. The results of this process are stored in `DynamicSheetMatching` to help track the properties and relationships of each sheet.

For any sheets that cant undergo or fail one of the matching processes, a validation error is generated.

#### Step 1: Sheet Classification

This step attempts to identify the type of sheet based on simple name matching. It uses the following rules:

| Rule | Sheet Classification |
| --- | --- |
| Sheet name contains `cleaning_log` | `cleaning_log` sheet |
| Sheet name contains `clean_data` | `clean_data`sheet |
| Sheet name contains `raw_data` | `raw_data`sheet |
| sheet name contains `deletion_log` | `deletion_log` sheet |
| None of the above | `Unknown` sheet |

This is important for datasets with loops. Each `child` sheet should contain one of the above as a suffix in order for it to be correctly classified.

#### Step 2: Finding Unique ID Columns

`clean_data` and `raw_data` sheets are expected to have a unique ID column. `_find_unique_column` attempts to find ID columns for each of these sheets. Because of the unstructured nature of many of the datasets there is some additional flexibility and slightly looser rules applied in this step.

This step automatically excludes some Kobo columns that are often unique (`_id`, `_index` etc) as well as any temporal columns.

```mermaid
graph TD
  A[For each column check if it contains unique values. 
  Also check if it contains a majority - 95% - of unique values ] 
  --> B{Unique/Mostly Unique column found} 
  B --> |Yes: Only 1| X
  B --> |Yes: more than 1| C
  C[Additional Matching]
  C --> D[Check the following in order:
  1 - Column name is common ID column name
  2 - Column name contains common ID column name
  3 - Filter out Kobo columns that can be unique
  4 - Check if certain search terms are in the column name] 
  --> E{Only one result returned from a step}
  E --> |Yes| X
  E --> |No| X2
  X[Return ID column]
  X2[No ID column found]
```

#### Step 3: Link `cleaning_log` Sheets To `clean_data` Sheets

This steps attempts to link each `cleaning_log` sheet to at lease one `clean_data` sheet. For each possible combination of `cleaning_log` and `clean_data` sheets:

1. Find possible linking columns based on column name matches in `_find_linking_column`.
2. For each possible linking column, calculate a similarity score between the two sheet names and the overlap of the values in the matched columns in `_get_similarity_score`. If the log is empty then only the name similarity is used.
3. If the column with the highest similarity score has a score greater than a minimum matching score then these sheets are linked

Because of loops, its possible that a `cleaning_log` will be matched to multiple `clean_data` sheets. 

Note: If an ID column was not found for a `clean_data`sheet then this sheet can not be matched.

#### Step 4: Link `deletion_log` Sheets To `raw_data` Sheets

This step is identical to Step 3 above but for `deletion_log` sheets and `raw_data`sheets.

#### Step 5: Link `parent` And `child` Sheets

When loops are present there should be multiple `clean_data` and `raw_data` sheets. In this situation there should be a `parent` sheet that has a number of `child` sheets. Linking of these sheets is performed in `_match_child_parent`. 

For each possible combination of either `clean_data` or `raw_data` sheets:

1. Find possible linking columns based on column name matches in `_find_linking_column`.
2. For each possible linking column, calculate a similarity score between the two column names and the overlap of the values in the matched columns in `_get_similarity_score`.
3. If the column with the highest overlap score has a score greater than a minimum required score then these sheets are linked

If the matching process was successful there should be one `clean_data`and `raw_data` sheet that was not matched to a `parent`. This sheet is considered the `parent` sheet.

#### Step 6: Link `clean_data` And `raw_data` Sheets

Each `clean_data` sheet should link to a `raw_data` sheet if the dataset contains `raw_data` sheets. For each possible combination of `raw_data` and `clean_data` sheets:

1. Calculate a similarity score between the two sheet names and the overlap of the values in their identified ID columns in `_get_similarity_score`.
2. If the sheets with the highest overlap score has a score greater than a minimum required score then these sheets are linked

Note: If an ID column was not found for a `clean_data` or `raw_data`sheet then this sheet can not be matched.

### Build a Schema

Once the matching process is completed the remainder of the schema is generated. This is performed in `build_schema`. This process makes use of the relevant schema classes to build the required schema sheets and columns based on the classification of the sheets, ID columns and relationships identified in the previous step. These relationships are stored in the schema sheet object under the `parent_sheet`, `linked_sheet` and `linked_log` properties.  

### Build The Validators

A list of validation rules is generated in `build_validators` based on the results of the matching process and the determined relationships. If validation rules can not be generated then a related error will be flagged below.

### Validate Schema Links

The sheets matched above should, where relevant, have links to each other. If links are missing then a validation error is generated.