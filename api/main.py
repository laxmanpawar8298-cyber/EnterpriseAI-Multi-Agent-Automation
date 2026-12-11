from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from orchestrator.workflow import run_task
from database.db import init_db, save_task, get_history

app = FastAPI(
    title="EnterpriseAI API",
    description="Enterprise Multi-Agent AI Automation Platform",
    version="1.0.0"
)

class TaskRequest(BaseModel):
    task: str = Field(min_length=3, max_length=20000)
    task_type: str = "auto"

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "healthy", "application": "EnterpriseAI"}

@app.post("/tasks")
def create_task(payload: TaskRequest):
    try:
        output = run_task(payload.task, payload.task_type)
        save_task(payload.task_type, payload.task, output["result"])
        return output
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

@app.get("/history")
def history():
    return {"items": get_history()}
