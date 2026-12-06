# Hermes
Hermes is a [Streamlit](https://streamlit.io/) based front-end for [Argus](../../common/argus/). It allows users to easily 
run the programme and dataset specific checks built into Argus on an ad-hoc basis prior to submitting a dataset for any formal review process.

## Language and Translations
Most text within the application supports translations into other languages. The selected language is also used to determine the language of Argus messages. Both projects contain a `locales` folder where the messages are stored. This is a work in progress. If text is not available for a specific language, the message will default to English. 

See [translations](../../common/jive_i18n/README.md) for details on managing/expanding these.

## Contributing and Reporting Issues
If you are interested in expanding the list of supported languages for the validation messages get in touch. 

If you encounter any bugs or have any new feature ideas report these on the [project issues page](https://github.com/impact-initiatives/jive/issues).

## Local Setup
1. Clone the repository
2. Install dependencies with [uv](https://github.com/astral-sh/uv):
```bash
   uv sync
```
3. Run the app from the `Hermes` directory
```bash
streamlit run src/hermes
```

### Debug locally
Add this to a `launch.json` file in the project root folder.
```json
{
    "name": "hermes",
    "type": "debugpy",
    "request": "launch",
    "module": "streamlit",
    "cwd": "${workspaceFolder}/apps/hermes",
    "python": "${workspaceFolder}/apps/hermes/.venv/bin/python",
    "envFile": "${workspaceFolder}/.env",
    "justMyCode": false,
    "args": [
        "run",
        "src/hermes",
    ]
}
```

## Local Setup - Docker Desktop
We recommend using the provided `local/docker-compose.yml`. This has extra components that may not be relevant. Before running this make sure that there is an `.env` file set up (although it can probably re run without it if necessary). To deploy locally to Docker:

```bash
docker compose -f local/docker-compose.yml up --build
```
* **Hermes Streamlit App**: Accessible at `http://localhost:8501/`

To allow public access to a locally hosted envrionment (for testing only) an additional service is required to allow Jira to connect to a localhost address. Services like [ngrok](ngrok.com/) can be used for this. 



