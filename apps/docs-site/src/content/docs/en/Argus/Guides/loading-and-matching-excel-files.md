---
title: "Loading and Matching Excel Files"
description: "This is an overview of how excel files are loaded and matched to a dataset schema in Argus."
sidebar:
  order: 2
---

This is an overview of how excel files are loaded and matched to a dataset schema in Argus.

The aims of the excel file loading process is to:

- Load an excel file
- match excel sheets to a dataset schema
- match excel columns to a dataset schema
- return any relevant information or error validation messages

To help achieve this a number of base classes are used.

## Base Classes

`ExcelLoaderData` stores information on all the loaded and unloaded sheets including the excel data, when relevant.

| Parameter | Description |
| --- | --- |
| `loaded_sheets` | A list of `DataSheetMap` for excel sheets that were expected including the loaded data |
| `unloaded_sheets` | A list of `DataSheetMap` for excel sheets that were expected but the data does not need to be loaded for further validation |
| `unexpected_sheets` | A list of excel sheets that were unexpected because they were not part of the dataset schema.  |
| `hidden_sheets` | A list of excel sheets that were hidden.  |

`DataSheetMap` stores information on the actual excel sheets. This includes:

| Parameter | Description |
| --- | --- |
| `schema_sheet_name` | The dataset schema sheet that the excel sheet was linked to |
| `data_sheet_name` | The name of the excel sheet |
| `data` | The excel sheet data, if loaded, stored as a `polars` `dataframe` |
| `column_map` | A list of mapped columns which stored matches between excel sheet columns and dataset schema sheet columns |
| `auto_loaded` | If the sheet was auto-loaded without any matching attempt. Used as part of the dynamic schema generation process |

`DataColumnMap` stores information on the matched excel sheet columns and the schema sheet columns. This includes:

| Parameter | Description |
| --- | --- |
| `schema_column_name` | Name of the schema sheet `standard_name` column |
| `data_column_name` | Name of the excel sheet column |

Many of these classes/parameters are used as part of individual validator rules and include a number of helper methods that are useful for interacting with them.

## Loading Excel Data

The excel file loading process follows this general workflow.

1. `fastexcel` reads the excel file
2. For each sheet in the file
    1. An attempt is made to match the sheet to a dataset schema sheet. This optionally includes fuzzy matching.
    2. If a match is made and 
        1. the sheet is part of `loaded_sheets` then an attempt is made to match schema sheet columns and excel sheet columns. This optionally included fuzzy matching. The sheet and column matches are then stored.
        2. the sheet is part of `unloaded_sheets` then the match is stored.
3. Once all the sheets have been processed then the data is returned along with any validation results.

## The Matching Process

The matching process for sheets, `match_excel_sheet_to_schema`, and columns, `match_excel_columns_to_schema`, follows a general workflow:

1. For column matching only - the excel column list is filtered to remove certain columns that need to be ignored. These are mostly Kobo standard columns and are not currently included in dataset schemas. This is done to help prevent fuzzy matching to the wrong columns.
2. For each schema dataset sheet/column
    1. A literal match to the excel sheet/column is attempted. If there is a literal match then this is stored as a match.
    2. If there is no literal match and fuzzy matching is allowed then an attempt to fuzzy match the sheet/column is made. If the sheet/column was only fuzzy matched to one excel sheet/column then this is stored as a match with a validation message.

### Fuzzy Matching Process

Fuzzy matching, performed in `match_list_to_list`, uses a combination of `rapidfuzz` and a string length tolerance check between the two search strings to determine possible matches.

Firstly the tolerance ratio is calculated. This checks that the strings are of a similar enough length before fuzzy matching is attempted. This helps to prevent some fuzzy matching algorithms from reporting strong matches. For example, ‘mobile’ and ‘ssd_accepted_mobile_money_type_sm’ would be reported as a strong match for some algorithms even though it is clearly not an accepted match.

If the tolerance ratio is acceptable, then fuzzy matching is attempted. This currently uses the `WRatio` method and requires a minimum score of 90. the `WRatio` uses a number of algorithms and returns a weighted score.