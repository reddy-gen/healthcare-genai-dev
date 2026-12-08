"""LangGraph agent: plan -> fetch data -> check -> write -> human approval."""
import json, sqlite3
from typing import TypedDict
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from genai import agent

class State(TypedDict, total=False):
    question: str
    tool: str
    rows: list
    draft: str
    final: str

def plan(s):
    return {"tool": agent.choose(s["question"]) or ""}

def fetch(s):
    if not s["tool"] or not agent.DB.exists():
        return {"rows": []}
    db = sqlite3.connect(agent.DB)
    db.row_factory = sqlite3.Row
    rows = [dict(r) for r in db.execute(agent.TOOLS[s["tool"]])]
    db.close()
    return {"rows": rows}

def write(s):
    data = json.dumps(s["rows"])
    return {"draft": agent.llm(f"Write a short report using only: {data}\nQuestion: {s['question']}") or data}

def approve(s):
    ok = interrupt(s["draft"])
    return {"final": s["draft"] if ok else "Rejected by reviewer."}

def stop(s):
    return {"final": "No data found for this question."}

g = StateGraph(State)
for node in (plan, fetch, write, approve, stop):
    g.add_node(node.__name__, node)
g.add_edge(START, "plan")
g.add_edge("plan", "fetch")
g.add_conditional_edges("fetch", lambda s: "write" if s["rows"] else "stop", ["write", "stop"])
g.add_edge("write", "approve")
g.add_edge("approve", END)
g.add_edge("stop", END)
app = g.compile(checkpointer=InMemorySaver())
