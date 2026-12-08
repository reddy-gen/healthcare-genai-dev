"""One command: set up, load data, test and start the web app."""
import os, secrets, subprocess, sys, venv
from pathlib import Path

os.chdir(Path(__file__).parent)
py = Path(".venv") / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not py.exists():
    venv.create(".venv", with_pip=True)

def step(*args):
    subprocess.run([str(py), *args], check=True)

step("-m", "pip", "install", "-r", "requirements.txt")
env = Path(".env")
if not env.exists():
    env.write_text(f"APP_API_KEY={secrets.token_hex(16)}\nGEMINI_API_KEY=\nGEMINI_MODEL=gemini-3.1-flash-lite\n")
step("-m", "pipeline.run")
step("-m", "unittest", "discover", "-s", "tests")
print("\nOpen http://localhost:8000 . Your API key is APP_API_KEY in the .env file.\n")
step("-m", "uvicorn", "app.main:app", "--env-file", ".env")
