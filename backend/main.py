from fastapi import FastAPI
from pydantic import BaseModel
from agent import run_refund_agent
from trace_logger import get_traces

app = FastAPI(title="Loopp AI Refund Agent")


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def home():
    return {"status": "Loopp AI Refund Agent backend is running"}


@app.post("/chat")
def chat(request: ChatRequest):
    return run_refund_agent(request.message)


@app.get("/traces")
def traces():
    return get_traces()