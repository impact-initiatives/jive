---
title: "How to Validate a Dataset"
---
This guide explains how to upload a dataset for validation and interpret the results.

## Before You Start
### The Dataset
Your dataset file must be an Excel file (.xlsx) that contains the required sheets and columns. For programme datasets that are supported with their own schema see their [programme requirements](/jive/en/resources/related-resources/). For other datasets see [Other dataset requirements](/jive/en/argus/guides/other-datasets-requirements/).

### Validation Rules
A searchable list of all the validation rules and their severities is availaible on the `Validation Rules` page. This is accessible on the `Hermes` sidebar navigation. It is also available [here](/jive/en/argus/validators/).

## Steps

1. Open the `Validate a Dataset` page
2. Select the required language in the sidebar. The page and any results will be displayed in this language, if available.
3. Select a `Programme Type` from the available options. See [Other dataset requirements](/jive/en/argus/guides/other-datasets-requirements/) for details on `Other` datasets.
4. Select an `Output Type` from the available options.
5. Select `Upload` and choose your Dataset File (Excel).
6. Select `Run validation`. The validation runs immediately and typically completes in under a minute.
7. Review the summary results shown on the page. 
8. Review the result details on the `Validation Results` page - accessible on the `Hermes` sidebar navigation pane or by selecting `View Details` in one of the sections in the summary.

## Understanding The Results Summary
The results summary contains several sections.

### Critical Issues
Critical issues are validation failures that mean validation processes could not be completed. They must be resolved and the validation re-run before any other issues are reviewed.

:::danger[Critical Issues]
Resolve all critical issues and re-run the validation before addressing any other sections on this page.
:::

If critical issues are found, they appear in their own section showing:

- The total number of critical issues found
- One row per issue, grouped by the validation rule that triggered it, showing the affected content and the severity
- For each issue:
    - **About this error** — select to see an explanation of this specific error
    - **View Details** — opens the Validation Results page, filtering the page to the validation rule

Once you have corrected the affected rows in your dataset, upload the corrected file and run the validation again.

### Counts of Validation Results
A strip at the top of the summary shows the number of results at each severity level — `Admin Error`, `Error`, `Warning` and `Passed`. Use this to gauge the overall state of your dataset at a glance and decide which severity level to address first. Each label contains a help popup `?` which explains what the severity means.

**Note**:
- This section may not be displayed if certain critical issues are found
- The severities listed may change based on the results. If critical issues are found `Passed` will not be shown. If there are no `Admin Error` results then `Admin Error` will not be shown.

### Summary of Validation Issues
Validation rules that return issues at `Warning` severity or above are displayed in a table. Each row represents one validation rule and shows:

- An expander checkbox to open a summary section for the rule. The summary section is displayed below the table.
- The severity of the issues the rule found
- The number of failed checks
- The number of individual issues within those checks

For example, a rule that ran 5 checks with 2 failing checks producing 30 issues shows "2 failed checks, 30 issues found". 

Select a row to expand its summary section, which shows:

- A summary of the validation rule results
- The validation messages returned by the rule
- Two buttons:
    - **About this rule** — select to see an explanation of this specific validation rule
    - **View Details** — opens the Validation Results page, filtered to this validation rule

## Validation Result Details
The `Validation Results` page shows the results of the individual checks behind each validation rule, so you can see exactly which rows in your dataset are affected. Open it by selecting `View Details` in the `Results Summary` or selecting it on the `Hermes` sidebar navigation pane.

### Steps
1. Select the desired severities. This defaults to severities at `Warning` level and above when found.
2. Select the desired rules or leave empty to show all rules. If you opened the page with `View Details`, the rule is pre-selected.
3. Optionally enter a search string. This searches the validator messages and their details; it does not search your dataset content.

### Results
Each validation rule that matches your filters appears as a row showing the rule name and the severity of its issues, with the number of issues found.

Select a row to expand it and see the details of each validation check the rule performed. For each check, this shows:

- The issue severity
- The issue message
- A button **About this rule** — select to see an explanation of this specific validation rule.
- A details table. This might include the affected rows in your dataset or other issues found by the check.

If no rows appear, clear the filters or widen the severity selection — an empty list may mean the filters are hiding results rather than that the data passed.

