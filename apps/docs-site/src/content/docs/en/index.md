---
title: "JIVE"
description: "JIVE is a mono-repository that stores a collection of components aimed at automating aspects of the RQA dataset review and validation process."
---

**JIVE** is a collection of tools aimed at automating aspects of the RQA dataset review and validation process. The documentation listed on this site only covers the components that users are likely to interact with directly. To view the entire collection of components visit the project [Github page](https://github.com/impact-initiatives/jive).


## [Argus](./argus/)
[Argus](./argus/) is a python framework designed to allow for the review and validation of different excel based datasets against RQA minimum standards. It has been incorporated into several projects including [Hermes](./hermes/) and the [Jira validation worker](https://github.com/impact-initiatives/jive/tree/main/workers/validator).

## [Hermes](./hermes/)
[Hermes](./hermes/) is a multi-lingual frontend web application for the [Argus](./argus/) validation framework. It allows users to easily run the programme and dataset specific checks built into [Argus](./argus/) on an ad-hoc basis prior to submitting a dataset to RQA for any formal review process.

## Issues and Feedback
Issues can be viewed and reported on the [Github page](https://github.com/impact-initiatives/jive/issues).