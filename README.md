# Healthcare GenAI Data Platform (local development)
Synthetic data only. Needs Python 3.10+, no extra packages.

    python -m pipeline.run                 # sample data (use python3 on macOS/Linux)
    python -m pipeline.run path/to/sources # your Synthea CSVs
    python -m unittest discover -s tests
    python -m genai.agent

Optional AI: set GEMINI_API_KEY (and GEMINI_MODEL) in the terminal.
PowerShell: $env:GEMINI_API_KEY="..."   macOS/Linux: export GEMINI_API_KEY=...
Only aggregated Gold rows and your question are sent to the model..

Deployment: Hosted on Render using Docker.
## CI/CD Learning

This project uses GitHub Actions for automated testing and Docker builds.
## Health Check

The `/health` endpoint checks whether the application is running.

Example:
- URL: `/health`
- Method: `GET`
- Expected response: `{"status":"ok"}`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns basic application information |
| GET | `/health` | Checks application health |
| POST | `/ask` | Accepts a question and returns an answer |
| GET | `/metrics` | Returns healthcare dashboard metrics |

API documentation is available at `/docs`.