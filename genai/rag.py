"""RAG: embed text chunks, find the closest one, answer from it."""
import json, math, os, urllib.request
from genai import agent
from genai.orchestrator import ROOT, document_agent

def embed(text):
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-embedding-001:embedContent"
    req = urllib.request.Request(url, data=json.dumps({"content": {"parts": [{"text": text}]}}).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["embedding"]["values"]

def cosine(a, b):
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))

def ask(question):
    if not os.getenv("GEMINI_API_KEY"):
        return "(keyword mode) " + (document_agent(question) or "No match.")
    chunks = [c for f in (ROOT / "knowledge").glob("*.md") for c in f.read_text(encoding="utf-8").split("\n\n") if c.strip()]
    q = embed(question)
    best = max(chunks, key=lambda c: cosine(q, embed(c)))
    return agent.llm(f"Answer only from this text: {best}\nQuestion: {question}") or best
