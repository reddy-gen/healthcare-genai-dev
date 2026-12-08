import os, secrets
from pathlib import Path
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from genai.orchestrator import answer, metrics

app = FastAPI(title="Healthcare GenAI Platform")

class Question(BaseModel):
    text: str = Field(min_length=1, max_length=500)

@app.get("/")
def home():
    return FileResponse(Path(__file__).with_name("index.html"))

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask")
def ask(q: Question, x_api_key: str = Header("")):
    expected = os.getenv("APP_API_KEY")
    if not expected or not secrets.compare_digest(x_api_key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid or unset API key")
    return {"answer": answer(q.text)}

@app.get("/metrics")
def dashboard(x_api_key: str = Header("")):
    expected = os.getenv("APP_API_KEY")
    if not expected or not secrets.compare_digest(x_api_key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid or unset API key")
    return metrics()
