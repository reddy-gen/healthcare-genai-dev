import shutil, tempfile
from pathlib import Path
from pipeline.run import ROOT, run

with tempfile.TemporaryDirectory() as tmp:
    source = Path(tmp) / "source"
    shutil.copytree(ROOT / "sample_data", source)
    f = source / "encounters.csv"
    f.write_text(f.read_text().replace(",5000", ",-5000"))
    status = run(source, Path(tmp) / "lake")["encounters"]
    print(status)
    print("PASS: bad data rejected" if status.startswith("FAILED") else "FAIL")
