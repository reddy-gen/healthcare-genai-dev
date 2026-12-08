"""Supervisor: sends a question to the data agent, the document (RAG) agent, or both."""
import logging, re, sqlite3, time
from pathlib import Path
from genai import agent

ROOT = Path(__file__).resolve().parent.parent
(ROOT / "lake").mkdir(exist_ok=True)
logging.basicConfig(filename=ROOT / "lake" / "app.log", level=logging.INFO, format="%(asctime)s %(message)s")

def words(t):
    return {w for w in re.findall(r"[a-z]+", t.lower()) if len(w) > 3}

def document_agent(question):
    chunks = [c for f in (ROOT / "knowledge").glob("*.md") for c in f.read_text(encoding="utf-8").split("\n\n")]
    score, best = max(((len(words(question) & words(c)), c) for c in chunks), default=(0, ""))
    if not score:
        return None
    return agent.llm(f"Answer only from this text: {best}\nQuestion: {question}") or best.strip()

def answer(question):
    start = time.time()
    q = question.lower()
    parts, used = [], []
    if any(w in q for w in ("what is", "define", "meaning", "explain")):
        found = document_agent(question)
        if found:
            parts.append(found); used.append("document")
    if not parts or any(w in q for w in ("rate", "total", "show", "how many", "top")):
        parts.append(agent.answer(question)); used.append("data")
    logging.info("agents=%s seconds=%.2f", used, time.time() - start)
    return "\n\n".join(parts) + f"\n\nAgents used: {', '.join(used)}"

def metrics():
    if not agent.DB.exists():
        return {}
    db = sqlite3.connect(agent.DB)
    db.row_factory = sqlite3.Row
    out = {name: [dict(r) for r in db.execute(sql)] for name, sql in agent.TOOLS.items()}
    db.close()
    return out
