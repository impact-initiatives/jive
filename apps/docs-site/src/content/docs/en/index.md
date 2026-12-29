---
title: "JIVE"
description: "Documentation for JIVE, the tooling for RQA dataset review and validation."
---

JIVE provides tools used to review and validate datasets against RQA minimum standards.

**To validate a dataset**, open `Hermes`: upload your Excel file, run the validation and review the results. Start with [How to validate a dataset](/jive/en/hermes/guides/how-to-validate-a-dataset/).

## Hermes

A multilingual web application for running Argus validations on an ad-hoc basis before submitting a dataset to RQA for formal review. → [Hermes](/jive/en/hermes/)

## Argus

A Python framework that reviews and validates Excel-based datasets against RQA minimum standards. Argus powers [Hermes](/jive/en/hermes/) and the [Jira validation worker](https://github.com/impact-initiatives/jive/tree/main/workers/validator). → [Argus](/jive/en/argus/)

## About this project

JIVE is a monorepo holding a collection of components for automating parts of the RQA dataset review and validation process. This documentation covers only the components users interact with directly; for more details see the [GitHub project page](https://github.com/impact-initiatives/jive).

## Issues and Feedback

Report issues or feedback on [GitHub Issues](https://github.com/impact-initiatives/jive/issues).
