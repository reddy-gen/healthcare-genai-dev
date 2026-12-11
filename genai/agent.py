
"""Agent: selects a SQL tool, reads Gold data, and explains results."""

import json
import os
import sqlite3
import urllib.request
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "lake" / "warehouse.db"

TOOLS = {
    "readmission": """
        SELECT * FROM gold_readmission_30d
    """,

    "cost": """
        SELECT * FROM gold_cost_by_condition
        ORDER BY cost DESC LIMIT 10
    """,

    "utilization": """
        SELECT * FROM gold_utilization_monthly
        ORDER BY month DESC LIMIT 24
    """,

    "inpatient_summary": """
        SELECT
            COUNT(*) AS inpatient_encounters,
            ROUND(
                COALESCE(SUM(CAST(total_claim_cost AS REAL)), 0),
                2
            ) AS total_cost
        FROM fact_encounters
        WHERE LOWER(encounterclass) = 'inpatient'
    """
}


def llm(prompt):
    body = {
        "model": os.getenv("OLLAMA_MODEL", "llama3.2:3b"),
        "prompt": prompt,
        "stream": False
    }

    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(req, timeout=300) as response:
            return json.load(response)["response"].strip()

    except (OSError, KeyError, ValueError) as error:
        print("LLM unavailable:", error)
        return None


def choose(question):
    q = question.lower()

    # Deterministic selection for inpatient analytics
    if "inpatient" in q and any(
        word in q for word in (
            "cost", "total", "how many", "count", "encounter"
        )
    ):
        return "inpatient_summary"

    # Deterministic selection for readmission questions
    if "readmission" in q or "readmitted" in q:
        return "readmission"

    # Deterministic selection for monthly utilization
    if any(word in q for word in ("utilization", "monthly", "trend")):
        return "utilization"

    # Deterministic selection for condition-related costs
    if "cost" in q and "condition" in q:
        return "cost"

    # Use LLM for questions not covered by the rules
    pick = llm(
        f"Reply with exactly one tool name from {list(TOOLS)} "
        f"or none. Question: {question}"
    )

    if pick:
        selected = pick.strip().lower().strip("`'\".,:;")
        if selected in TOOLS:
            return selected

    return None


def answer(question):
    tool = choose(question)

    if not tool:
        return "I can answer about inpatient analytics, readmission, cost or utilization."

    if not DB.exists():
        return "Run the pipeline first."

    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row

    try:
        rows = [
            dict(row)
            for row in db.execute(TOOLS[tool])
        ]
    finally:
        db.close()


        # Return SQL results directly for inpatient analytics.
        # Do not let the LLM modify numerical values.
        
    if tool == "inpatient_summary":
        if not rows:
            return "No inpatient encounter data found."

        count = rows[0]["inpatient_encounters"]
        total = rows[0]["total_cost"]

        return (
            f"There are {count} inpatient encounters. "
            f"Their total claim cost is {total:,.2f}."
        )

    
    prompt = f"""
    Answer the user's question using ONLY the SQL results below.

    Selected SQL tool: {tool}

    SQL results:
    {json.dumps(rows)}

    Question: {question}

    Instructions:
    - Include the actual numerical results.
    - Do not invent information.
    - Do not invent a currency symbol.
    - If a value is zero, report zero.
    - Explain the result in simple language.
    """

    return llm(prompt) or json.dumps(rows, indent=2)


if __name__ == "__main__":
    while (q := input("Ask (blank to exit): ").strip()):
        print(answer(q))
