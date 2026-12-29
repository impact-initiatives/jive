# JIVE — Jira IMPACT Validation Engine

**JIVE** is a mono-repository that stores a collection of components aimed at automating aspects of the RQA dataset review and validation process.

It includes a number of shared and re-useable componets that Jive workers and web applications can use to perform or support specific workflows. Each has its own environment configuration and deployment files. 

See the `readme` in the individual components below for more details.

## Project Structure

```text

├── api                     
├── workers     
├── apps             
├── common  
├── infra                
└── local        Local exploration and local Docker Compose setup

```


### api
[api](api) - a [FastAPI](https://fastapi.tiangolo.com/) ingress (webhook endpoint). Used for receiving requests from Jira.

### workers
Individual workers that are deployed as container apps or jobs.

[validator](workers/validator/) - An asynchronous, event-driven microservice that automates Research Quality Assurance (RQA) data validation workflows for datasets submitted to Jira using the [argus](common/argus/) validation framework.

### apps
User facing applications like web applications.

[hermes](apps/hermes/) - Hermes is a [Streamlit](https://streamlit.io/) based front-end for [Argus](common/argus/) that allows users to easily 
run the programme and dataset specific checks built into [argus](common/argus/) on an ad-hoc basis.

[docs-site](apps/docs-site/) - docs-site is a [Starlight](https://starlight.astro.build) based site for managing and viewing Jive related documentation. Deployed as a Github page.

### common
Shared components that can be resued by workers or other components.

[argus](common/argus/) - Framework for validating datasets against RQA standards and requirements.

[argus schemas](common/argus_schemas/) - Dataset schemas and config files used by argus.

[jira](common/jira/) - Reusable components for interacting with Jira tickets.

[worker_base](common/worker_base/) - Base worker components for interacting with the queue and Jira.

[jive_logging](common/jive_logging/) - Logging componenets to facilitate standardised logging for all Jive components.

[jive_i18n](common/jive_i18n/) - Translation components to facilitate standardised text translations for Jive components.


### Infra
[infra](infra/) - OpenTofu IaC code for managing infrastructure.



## Development Setup
While some of the individual projects will have more project specific requirements and instructions for setting up a development environment, these are the common tools that are required across projects:
- [UV package manager](https://docs.astral.sh/uv/) 
- [Github cli](https://cli.github.com/)
- [Azure cli](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli?view=azure-cli-latest)
- [pre-commit](https://pre-commit.com/#install)
- [OpenTofu](https://opentofu.org/docs/intro/install/)
- [npm](https://docs.npmjs.com/about-npm)

To sync all the projects run from the jive directory
```bash
chmod u+x ./local/sync_projects.sh
./local/sync_projects.sh
```

This will run `uv sync` for all the python based projects in the repository (except `local`).