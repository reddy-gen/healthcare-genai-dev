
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
            f"""
          Answer only the healthcare knowledge part of the question.
          Do not calculate numbers or answer analytics questions.
         Use only the following reference text:

         {best}   

          Question: {question} """
                             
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
        "encounter", "utilization"
    )

    document_keywords = (
        "define", "meaning", "explain", "describe"
    )

    needs_data = any(keyword in q for keyword in data_keywords)

    needs_document = (
        any(keyword in q for keyword in document_keywords)
        or ("what is" in q and not needs_data)
    )

    parts = []
    used = []

    # Call Document Agent only once.
    if needs_document:
        found = document_agent(question)

        if found:
            parts.append("Healthcare definition:\n" + found)
            used.append("document")

    # Call Data Agent only once.
    if needs_data:
        parts.append(
            "Healthcare analytics:\n" + agent.answer(question)
        )
        used.append("data")

    # Fallback for questions that match neither category.
    if not parts:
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
