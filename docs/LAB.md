# Run in order: python go.py N   (python3 on macOS/Linux)
| Step | What you test | Read this code |
|---|---|---|
| 1 | Load data through the layers | pipeline/run.py |
| 2 | Duplicate files are skipped | file_control in pipeline/run.py |
| 3 | Bad data is rejected | quality check in silver() |
| 4 | Business results | GOLD in pipeline/run.py |
| 5 | Document search (RAG) | genai/rag.py |
| 6 | Agent with human approval | genai/graph.py |
| 7 | Agent tool selection score | steps/s7.py |
| 8 | Automated test | tests/test_pipeline.py |
| 9 | Web app at http://localhost:8000 (key is in .env) | app/main.py |

Move on only when a step works. Steps 5-7 improve with GEMINI_API_KEY in .env.
The web app uses the simple orchestrator, not the step 6 graph.
Deployment afterwards: docs/SETUP.md, items 7-9.
