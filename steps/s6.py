from langgraph.types import Command
from genai.graph import app

config = {"configurable": {"thread_id": "demo"}}
state = app.invoke({"question": "Show the readmission summary"}, config)
if "__interrupt__" in state:
    print("DRAFT:\n", state["__interrupt__"][0].value)
    ok = input("Approve? (y/n): ").strip().lower() == "y"
    state = app.invoke(Command(resume=ok), config)
print("FINAL:\n", state["final"])
