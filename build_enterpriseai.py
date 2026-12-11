from pathlib import Path

files = {
"requirements.txt": """google-genai
langgraph
fastapi
uvicorn[standard]
streamlit
pandas
openpyxl
pypdf
python-docx
python-dotenv
pydantic
pytest
httpx
""",

".env.example": """GEMINI_API_KEY=
GEMINI_MODEL=gemini-2.5-flash
DATABASE_PATH=data/enterpriseai.db
""",

".gitignore": """.venv/
__pycache__/
*.pyc
.env
*.db
.pytest_cache/
.idea/
.vscode/
""",

"config/settings.py": """import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
DATABASE_PATH = os.getenv("DATABASE_PATH", str(ROOT_DIR / "data" / "enterpriseai.db"))
""",

"agents/base.py": """from google import genai
from config.settings import GEMINI_API_KEY, GEMINI_MODEL

def ask_gemini(prompt: str, instruction: str = "") -> str:
    if not GEMINI_API_KEY:
        return (
            "[DEMO MODE] Gemini API key is not configured. "
            "Copy .env.example to .env and add your key to enable AI responses.\\n\\n"
            f"Received task: {prompt[:500]}"
        )

    client = genai.Client(api_key=GEMINI_API_KEY)
    full_prompt = f"{instruction}\\n\\n{prompt}" if instruction else prompt
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=full_prompt
    )
    return response.text or "No response returned by Gemini."
""",

"agents/document_agent.py": """from agents.base import ask_gemini

def run_document_agent(text: str) -> str:
    return ask_gemini(
        "Summarize this document. Include executive summary, key points, "
        "important figures, risks and suggested actions. Do not invent facts.\\n\\n"
        + text[:25000],
        "You are an accurate enterprise document analysis assistant."
    )
""",

"agents/customer_support_agent.py": """from agents.base import ask_gemini

def run_support_agent(message: str) -> str:
    return ask_gemini(
        "Draft a polite and professional customer support reply. "
        "Do not promise refunds or policy exceptions. A human will review it.\\n\\n"
        + message,
        "You are an enterprise customer support assistant."
    )
""",

"agents/research_agent.py": """from agents.base import ask_gemini

def run_research_agent(topic: str) -> str:
    return ask_gemini(
        "Create a research brief with overview, key themes, opportunities, risks "
        "and open questions. State that current facts and sources need verification.\\n\\n"
        + topic,
        "You are a careful business research assistant. You do not browse the live web."
    )
""",

"agents/report_agent.py": """from agents.base import ask_gemini

def run_report_agent(request: str) -> str:
    return ask_gemini(
        "Prepare a professional report with title, executive summary, findings, "
        "recommendations, risks and next steps. Never fabricate data.\\n\\n"
        + request,
        "You are an enterprise report writing assistant."
    )
""",

"agents/data_analyst_agent.py": """import pandas as pd

def run_data_analyst_agent(uploaded_file) -> str:
    filename = getattr(uploaded_file, "name", "").lower()

    if filename.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    elif filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(uploaded_file)
    else:
        raise ValueError("Upload a CSV or Excel file.")

    if df.empty:
        return "The dataset is empty."

    numeric = df.select_dtypes(include="number")
    summary = numeric.describe().to_string() if not numeric.empty else "No numeric columns."

    return (
        f"Rows: {len(df)}\\nColumns: {len(df.columns)}\\n"
        f"Column names: {list(df.columns)}\\n\\n"
        f"Missing values:\\n{df.isna().sum().to_string()}\\n\\n"
        f"Numeric summary:\\n{summary}\\n\\n"
        f"Preview:\\n{df.head(10).to_string(index=False)}"
    )
""",

"orchestrator/workflow.py": """from typing import TypedDict
from langgraph.graph import StateGraph, END

from agents.document_agent import run_document_agent
from agents.customer_support_agent import run_support_agent
from agents.research_agent import run_research_agent
from agents.report_agent import run_report_agent

class TaskState(TypedDict, total=False):
    task: str
    task_type: str
    result: str

def route_task(state: TaskState) -> str:
    kind = state.get("task_type", "auto").lower()

    if kind in {"document", "support", "research", "report"}:
        return kind

    task = state.get("task", "").lower()

    if any(word in task for word in ["customer", "complaint", "support", "reply"]):
        return "support"
    if any(word in task for word in ["research", "market", "competitor"]):
        return "research"
    if any(word in task for word in ["document", "summarize", "summary", "pdf"]):
        return "document"

    return "report"

def build_workflow():
    graph = StateGraph(TaskState)

    graph.add_node("document", lambda state: {
        "result": run_document_agent(state["task"])
    })
    graph.add_node("support", lambda state: {
        "result": run_support_agent(state["task"])
    })
    graph.add_node("research", lambda state: {
        "result": run_research_agent(state["task"])
    })
    graph.add_node("report", lambda state: {
        "result": run_report_agent(state["task"])
    })

    graph.set_conditional_entry_point(route_task, {
        "document": "document",
        "support": "support",
        "research": "research",
        "report": "report"
    })

    for node in ["document", "support", "research", "report"]:
        graph.add_edge(node, END)

    return graph.compile()

workflow = build_workflow()

def run_task(task: str, task_type: str = "auto") -> dict:
    result = workflow.invoke({"task": task, "task_type": task_type})
    return {"result": result["result"]}
""",

"database/db.py": """import sqlite3
from datetime import datetime, timezone
from config.settings import DATABASE_PATH

def init_db():
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            \"\"\"CREATE TABLE IF NOT EXISTS task_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_type TEXT NOT NULL,
                task TEXT NOT NULL,
                result TEXT NOT NULL,
                created_at TEXT NOT NULL
            )\"\"\"
        )

def save_task(task_type: str, task: str, result: str):
    init_db()
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.execute(
            "INSERT INTO task_history(task_type, task, result, created_at) VALUES (?, ?, ?, ?)",
            (task_type, task, result, datetime.now(timezone.utc).isoformat())
        )

def get_history(limit: int = 50):
    init_db()
    with sqlite3.connect(DATABASE_PATH) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT * FROM task_history ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        return [dict(row) for row in rows]
""",

"document_processing/extract.py": """from pathlib import Path
from pypdf import PdfReader
from docx import Document

def extract_text(path: str) -> str:
    file = Path(path)
    extension = file.suffix.lower()

    if extension == ".txt":
        return file.read_text(encoding="utf-8", errors="replace")

    if extension == ".pdf":
        reader = PdfReader(str(file))
        return "\\n".join(page.extract_text() or "" for page in reader.pages)

    if extension == ".docx":
        document = Document(str(file))
        return "\\n".join(paragraph.text for paragraph in document.paragraphs)

    raise ValueError("Supported document types: TXT, PDF, DOCX")
""",

"api/main.py": """from fastapi import FastAPI, HTTPException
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
""",

"dashboard/app.py": """import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
import pandas as pd

from orchestrator.workflow import run_task
from agents.document_agent import run_document_agent
from agents.data_analyst_agent import run_data_analyst_agent
from document_processing.extract import extract_text
from database.db import init_db, save_task, get_history

st.set_page_config(page_title="EnterpriseAI", page_icon="🤖", layout="wide")
init_db()

st.title("🤖 EnterpriseAI")
st.caption("Enterprise Multi-Agent AI Automation Platform")
st.write("AI-powered business task automation and data analysis.")

tab1, tab2, tab3, tab4 = st.tabs([
    "AI Assistant", "Document Assistant", "Data Analyst", "Task History"
])

with tab1:
    st.subheader("AI Task Assistant")
    agent = st.selectbox("Select agent", ["auto", "document", "support", "research", "report"])
    prompt = st.text_area("Enter your task", height=140)

    if st.button("Run AI Agent", type="primary") and prompt.strip():
        with st.spinner("Processing your task..."):
            try:
                output = run_task(prompt, agent)
                st.session_state["task_result"] = output["result"]
                save_task(agent, prompt, output["result"])
            except Exception as error:
                st.error(str(error))

    if st.session_state.get("task_result"):
        st.subheader("Result")
        st.write(st.session_state["task_result"])

with tab2:
    st.subheader("Document Summarizer")
    uploaded = st.file_uploader("Upload TXT, PDF or DOCX", type=["txt", "pdf", "docx"])

    if uploaded and st.button("Summarize document"):
        suffix = Path(uploaded.name).suffix
        temporary = Path("data") / ("temporary_upload" + suffix)
        temporary.write_bytes(uploaded.getvalue())

        try:
            text = extract_text(str(temporary))
            with st.spinner("Summarizing..."):
                result = run_document_agent(text)
            st.session_state["document_result"] = result
            save_task("document", uploaded.name, result)
        except Exception as error:
            st.error(str(error))
        finally:
            temporary.unlink(missing_ok=True)

    if st.session_state.get("document_result"):
        st.write(st.session_state["document_result"])

with tab3:
    st.subheader("CSV / Excel Data Analyst")
    data_file = st.file_uploader("Upload CSV or XLSX", type=["csv", "xlsx"])

    if data_file and st.button("Analyze dataset"):
        try:
            result = run_data_analyst_agent(data_file)
            st.session_state["data_result"] = result
            save_task("data_analysis", data_file.name, result)
        except Exception as error:
            st.error(str(error))

    if st.session_state.get("data_result"):
        st.text(st.session_state["data_result"])

with tab4:
    st.subheader("Recent Task History")
    history = get_history()
    if history:
        st.dataframe(pd.DataFrame(history), use_container_width=True)
    else:
        st.info("No tasks have been run yet.")
""",

"main.py": """from orchestrator.workflow import run_task

if __name__ == "__main__":
    task = input("Enter your enterprise task: ").strip()
    if task:
        result = run_task(task)
        print("\\n--- EnterpriseAI Result ---\\n")
        print(result["result"])
""",

"data/sample_sales.csv": """date,region,product,units,revenue
2026-01-01,West,Product A,12,24000
2026-01-02,East,Product B,8,16000
2026-01-03,North,Product A,15,30000
2026-01-04,South,Product C,6,9000
2026-01-05,West,Product B,10,20000
2026-01-06,East,Product C,9,13500
""",

"tests/test_workflow.py": """from orchestrator.workflow import route_task

def test_support_routing():
    assert route_task({"task": "Draft a customer complaint reply", "task_type": "auto"}) == "support"

def test_research_routing():
    assert route_task({"task": "Research market trends", "task_type": "auto"}) == "research"

def test_document_routing():
    assert route_task({"task": "Summarize this document", "task_type": "auto"}) == "document"

def test_manual_agent_selection():
    assert route_task({"task": "hello", "task_type": "support"}) == "support"
""",

"README.md": """# EnterpriseAI - Enterprise Multi-Agent AI Automation Platform

EnterpriseAI is a Python portfolio project demonstrating AI agents for enterprise workflows using Gemini, LangGraph, FastAPI, Streamlit, Pandas and SQLite.

## Features
- LangGraph task routing
- Gemini-powered document summaries
- Customer support reply drafting
- Research briefs and business reports
- CSV and Excel descriptive analysis
- TXT, PDF and DOCX extraction
- Streamlit dashboard
- FastAPI endpoints
- SQLite task history
- Pytest checks and GitHub Actions

## Setup on Windows
```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your Gemini API key inside `.env`. Never upload `.env` to GitHub.

## Run dashboard
```powershell
streamlit run dashboard/app.py
```

## Run API
```powershell
uvicorn api.main:app --reload
```
API documentation: http://127.0.0.1:8000/docs

## Run terminal assistant
```powershell
python main.py
```

## Run tests
```powershell
pytest -q
```

## Security
Use sample or public data for demos. Do not upload confidential company or personal data to third-party AI services without authorization. Review AI-generated content before using it. This demo does not send emails or perform external actions.

## Limitations
The research agent does not browse the live web. Data analysis currently provides descriptive statistics rather than predictive modeling. RAG, vector search, authentication and richer analytics are future enhancements.
""",

"Dockerfile": """FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
""",

".github/workflows/tests.yml": """name: Python tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - run: pip install -r requirements.txt
      - run: pytest -q
"""
}

for name, content in files.items():
    path = Path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.strip() + "\n", encoding="utf-8")

for package in ["agents", "api", "config", "database", "document_processing", "orchestrator"]:
    init_file = Path(package) / "__init__.py"
    init_file.touch(exist_ok=True)

print(f"SUCCESS: Wrote {len(files)} project files.")
