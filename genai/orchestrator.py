
"""Supervisor: routes questions to the Data Agent, Document Agent, or both."""

import logging
import re
import sqlite3
import time
from pathlib import Path

from genai import agent

ROOT = Path(__file__).resolve().parent.parent

(ROOT / "lake").mkdir(exist_ok=True)

logging.basicConfig(
    filename=ROOT / "lake" / "app.log",
    level=logging.INFO,
    format="%(asctime)s %(message)s"
)


def words(text):
    return {
        word
        for word in re.findall(r"[a-z]+", text.lower())
        if len(word) > 3
    }


def document_agent(question):
    chunks = [
        chunk
        for file in (ROOT / "knowledge").glob("*.md")
        for chunk in file.read_text(encoding="utf-8").split("\n\n")
    ]

    score, best = max(
        ((len(words(question) & words(chunk)), chunk) for chunk in chunks),
        default=(0, "")
    )

    if not score:
        return None

    return (
        agent.llm(
            f"Answer only from this text: {best}\nQuestion: {question}"
        )
        or best.strip()
    )


def answer(question):
    start = time.time()
    q = question.lower()

    data_keywords = (
        "how many", "total", "count", "number of",
        "cost", "rate", "trend", "monthly",
        "show", "top", "average", "inpatient",
        "encounter", "readmission", "readmitted",
        "utilization"
    )

    document_keywords = (
        "what is", "define", "meaning",
        "explain", "describe"
    )

    needs_data = any(keyword in q for keyword in data_keywords)
    needs_document = any(keyword in q for keyword in document_keywords)

    parts = []
    used = []

    # Numerical and analytics questions go to the Data Agent.
    if needs_data:
        parts.append(agent.answer(question))
        used.append("data")

    # Definition and knowledge questions go to the Document Agent.
    elif needs_document:
        found = document_agent(question)

        if found:
            parts.append(found)
            used.append("document")
        else:
            parts.append(
                "I couldn't find relevant information in the knowledge documents."
            )

    else:
        parts.append(agent.answer(question))
        used.append("data")

    logging.info(
        "agents=%s seconds=%.2f",
        used,
        time.time() - start
    )

    return "\n\n".join(parts) + f"\n\nAgents used: {', '.join(used)}"


def metrics():
    if not agent.DB.exists():
        return {}

    db = sqlite3.connect(agent.DB)
    db.row_factory = sqlite3.Row

    out = {
        name: [dict(row) for row in db.execute(sql)]
        for name, sql in agent.TOOLS.items()
    }

    db.close()
    return out
