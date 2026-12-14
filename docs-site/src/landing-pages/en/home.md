---
title: "JIVE"
description: "JIVE is a mono-repository that stores a collection of components aimed at automating aspects of the RQA dataset review and validation process."
---

**JIVE** is a collection of tools aimed at automating aspects of the RQA dataset review and validation process. The documentation listed on this site only covers the components that users are likely to interact with directly. To view the entire collection of components visit the project [Github page](https://github.com/impact-initiatives/jive).


## Argus
[Argus](./en/argus/) is a python framework designed to allow for the review and validation of different excel based datasets against RQA minimum standards. It has been incorporated into several projects including [Hermes](./en/hermes/) and the [Jira validation worker](../../../../workers/validator/README.md).

## Hermes
[Hermes](./en/hermes/) is a multi-lingual frontend web application for the [Argus](./en/argus/) validation framework. It allows users to easily run the programme and dataset specific checks built into [Argus](./en/argus/) on an ad-hoc basis prior to submitting a dataset to RQA for any formal review process.