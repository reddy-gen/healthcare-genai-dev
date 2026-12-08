import csv, hashlib, json, shutil, sqlite3, sys, uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLES = json.loads((ROOT / "project_config.json").read_text())["tables"]

def connect(lake):
    lake.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(lake / "warehouse.db", isolation_level=None)
    db.execute("CREATE TABLE IF NOT EXISTS file_control(hash TEXT, tbl TEXT, status TEXT, run_id TEXT, ts TEXT, error TEXT, PRIMARY KEY(tbl,hash))")
    db.execute("CREATE TABLE IF NOT EXISTS bronze(tbl TEXT, file_hash TEXT, source_file TEXT, ingest_ts TEXT, run_id TEXT, row_json TEXT)")
    return db

def silver(db, tbl, digest):
    cols = TABLES[tbl]
    rows = [json.loads(r[0]) for r in db.execute("SELECT row_json FROM bronze WHERE tbl=? AND file_hash=?", (tbl, digest))]
    if not rows:
        raise ValueError("file has no rows")
    missing = set(cols) - set(rows[0])
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    clean = {tuple((r[c] or "").strip() for c in cols) for r in rows}
    if "id" in cols:
        clean = {r for r in clean if r[0]}
    if tbl == "encounters":
        for r in clean:
            row = dict(zip(cols, r))
            if float(row["total_claim_cost"]) < 0 or (row["stop"] and row["stop"] < row["start"]):
                raise ValueError(f"quality check failed for encounter {row['id']}")
    names = ",".join(f'"{c}"' for c in cols)
    db.execute(f"DROP TABLE IF EXISTS silver_{tbl}")
    db.execute(f"CREATE TABLE silver_{tbl}({names})")
    db.executemany(f"INSERT INTO silver_{tbl} VALUES({','.join('?' * len(cols))})", clean)

GOLD = {
 "dim_patient": "SELECT * FROM silver_patients",
 "dim_provider": "SELECT * FROM silver_providers",
 "dim_payer": "SELECT * FROM silver_payers",
 "fact_encounters": "SELECT * FROM silver_encounters",
 "gold_utilization_monthly": """SELECT substr(start,1,7) month, encounterclass, COUNT(*) encounters,
   ROUND(SUM(total_claim_cost),2) cost FROM silver_encounters GROUP BY 1,2""",
 "gold_cost_by_condition": """SELECT c.description condition, COUNT(*) encounters, ROUND(SUM(e.total_claim_cost),2) cost
   FROM (SELECT DISTINCT encounter, description FROM silver_conditions) c
   JOIN silver_encounters e ON e.id=c.encounter GROUP BY 1""",
 "gold_readmission_30d": """SELECT COUNT(*) inpatient_stays, SUM(EXISTS(SELECT 1 FROM silver_encounters b
   WHERE b.patient=a.patient AND b.id<>a.id AND b.encounterclass='inpatient'
   AND julianday(b.start)-julianday(a.stop) BETWEEN 0 AND 30)) readmitted
   FROM silver_encounters a WHERE a.encounterclass='inpatient'""",
}

def run(source, lake):
    db, run_id = connect(lake), uuid.uuid4().hex[:8]
    now = datetime.now(timezone.utc).isoformat()
    result = {}
    for tbl in TABLES:
        src = source / f"{tbl}.csv"
        if not src.exists():
            result[tbl] = "MISSING"
            continue
        digest = hashlib.sha256(src.read_bytes()).hexdigest()
        raw = lake / "raw" / tbl / run_id / src.name
        raw.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, raw)
        if db.execute("SELECT 1 FROM file_control WHERE tbl=? AND hash=? AND status='SUCCESS'", (tbl, digest)).fetchone():
            result[tbl] = "SKIPPED"
            continue
        ingested = lake / "ingested" / tbl / src.name
        ingested.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(raw, ingested)
        try:
            db.execute("BEGIN")
            with ingested.open(newline="", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f):
                    data = {k.lower(): v for k, v in row.items() if k}
                    # keep only modelled columns, so SSN and names never reach the warehouse
                    data = {k: v for k, v in data.items() if k in TABLES[tbl]}
                    db.execute("INSERT INTO bronze VALUES(?,?,?,?,?,?)", (tbl, digest, src.name, now, run_id, json.dumps(data)))
            silver(db, tbl, digest)
            archive = lake / "archive" / tbl / run_id / src.name
            archive.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ingested, archive)
            db.execute("INSERT OR REPLACE INTO file_control VALUES(?,?,'SUCCESS',?,?,NULL)", (digest, tbl, run_id, now))
            db.execute("COMMIT")
            ingested.unlink()
            result[tbl] = "SUCCESS"
        except Exception as e:
            db.execute("ROLLBACK")
            db.execute("INSERT OR REPLACE INTO file_control VALUES(?,?,'FAILED',?,?,?)", (digest, tbl, run_id, now, str(e)))
            result[tbl] = f"FAILED: {e}"
    have = {r[0] for r in db.execute("SELECT name FROM sqlite_master")}
    if {f"silver_{t}" for t in TABLES} <= have:
        db.execute("BEGIN")
        for name, sql in GOLD.items():
            db.execute(f"DROP TABLE IF EXISTS {name}")
            db.execute(f"CREATE TABLE {name} AS {sql}")
        db.execute("COMMIT")
    db.close()
    return result

if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "sample_data"
    for table, status in run(source, ROOT / "lake").items():
        print(f"{table:12} {status}")
