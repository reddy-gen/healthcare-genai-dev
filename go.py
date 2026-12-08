"""Run one step: python go.py 1   (first run installs everything)"""
import os, secrets, subprocess, sys, venv
from pathlib import Path

os.chdir(Path(__file__).parent)
n = sys.argv[1] if len(sys.argv) > 1 else ""
if n not in [str(i) for i in range(1, 10)]:
    sys.exit("Usage: python go.py <1-9>  (see docs/LAB.md)")
py = str(Path(".venv") / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
if not Path(py).exists():
    venv.create(".venv", with_pip=True)
subprocess.run([py, "-m", "pip", "install", "-q", "-r", "requirements.txt"], check=True)
env_file = Path(".env")
if not env_file.exists():
    env_file.write_text(f"APP_API_KEY={secrets.token_hex(16)}\nGEMINI_API_KEY=\nGEMINI_MODEL=gemini-3.1-flash-lite\n")
env = dict(os.environ)
for line in env_file.read_text().splitlines():
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
cmd = {"8": ["-m", "unittest", "discover", "-s", "tests", "-v"],
       "9": ["-m", "uvicorn", "app.main:app"]}.get(n, ["-m", f"steps.s{n}"])
sys.exit(subprocess.run([py, *cmd], env=env).returncode)
