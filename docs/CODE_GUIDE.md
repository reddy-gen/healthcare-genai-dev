# Run and understand (no coding needed)
Run: python start.py   (python3 on macOS/Linux; needs internet the first time). Stop: Ctrl+C.

Read in this order:
1. start.py: setup, load, test, serve.
2. project_config.json: which tables and columns are kept.
3. pipeline/run.py: hash check, raw, ingested, bronze, silver, quality check, gold, archive.
4. pipeline/watch.py: automatic reload. Run in a second terminal: .venv\Scripts\python -m pipeline.watch
   (macOS/Linux: .venv/bin/python -m pipeline.watch)
5. genai/agent.py: data tools and the Gemini call.
6. genai/orchestrator.py: supervisor, document search, logging, dashboard data.
7. app/main.py and app/index.html: API and web page.
8. tests/, Dockerfile, .github/workflows/ci.yml, render.yaml: testing and delivery.

Try: "What is readmission?", "Show the readmission rate", then the dashboard button.
Logs: lake/app.log. Pipeline history: file_control table in lake/warehouse.db.
