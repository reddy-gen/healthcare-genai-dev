"""Agent: picks a safe tool, reads Gold aggregates only, then explains them."""
import json, os, sqlite3, urllib.request
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "lake" / "warehouse.db"
TOOLS = {
 "readmission": "SELECT * FROM gold_readmission_30d",
 "cost": "SELECT * FROM gold_cost_by_condition ORDER BY cost DESC LIMIT 10",
 "utilization": "SELECT * FROM gold_utilization_monthly ORDER BY month DESC LIMIT 24",
}

def llm(prompt):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return None
    model = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (OSError, KeyError, IndexError, ValueError) as e:
        print("LLM unavailable:", e)
        return None

def choose(question):
    pick = llm(f"Reply with one word from {list(TOOLS)} or none. Question: {question}")
    if pick:
        return pick.lower() if pick.lower() in TOOLS else None
    return next((t for t in TOOLS if t[:5] in question.lower()), None)

def answer(question):
    tool = choose(question)
    if not tool:
        return "I can answer about readmission, cost or utilization."
    if not DB.exists():
        return "Run the pipeline first."
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    rows = [dict(r) for r in db.execute(TOOLS[tool])]
    db.close()
    return llm(f"Answer using only this data: {json.dumps(rows)}\nQuestion: {question}") or json.dumps(rows, indent=2)

if __name__ == "__main__":
    while (q := input("Ask (blank to exit): ").strip()):
        print(answer(q))
