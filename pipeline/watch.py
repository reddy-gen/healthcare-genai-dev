"""Near real-time: reruns the pipeline when a source CSV changes. Stop with Ctrl+C."""
import sys, time
from pathlib import Path
from pipeline.run import ROOT, run

source = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sample_data"
last = None
while True:
    now = {p.name: p.stat().st_mtime for p in source.glob("*.csv")}
    if now != last:
        time.sleep(2)
        print(run(source, ROOT / "lake"))
        last = now
    time.sleep(5)
