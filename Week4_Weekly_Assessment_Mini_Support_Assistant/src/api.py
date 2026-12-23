from fastapi import FastAPI
from pydantic import BaseModel, Field
from .task1_classifier import classify_ticket
from .task2_extraction import extract_ticket
from .task3_tools import answer_tool_question, init_orders_db
from .task4_rag import answer_question, index_manual

app=FastAPI(title="Mini Support Assistant API", version="1.0.0")

class AskRequest(BaseModel):
    question: str = Field(min_length=1)
class ClassifyRequest(BaseModel):
    ticket: str = Field(min_length=1)
    version: str = "v2"
class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    session_id: str | None = None

@app.on_event("startup")
def startup():
    init_orders_db()
    index_manual()

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/ask")
def ask(req: AskRequest):
    return answer_question(req.question)

@app.post("/classify")
def classify(req: ClassifyRequest):
    return classify_ticket(req.ticket, req.version)

@app.post("/extract")
def extract(req: AskRequest):
    return extract_ticket(req.question)

@app.post("/chat")
def chat(req: ChatRequest):
    message=req.message
    # Combine tool lookup and manual Q&A. Both paths are allow-listed and grounded.
    tool_result=answer_tool_question(message)
    if tool_result["tool_calls"]:
        return {"answer":tool_result["answer"], "tool_calls":tool_result["tool_calls"], "sources":[]}
    rag=answer_question(message)
    return {"answer":rag["answer"], "tool_calls":[], "sources":rag["sources"], "mode":rag["mode"]}
