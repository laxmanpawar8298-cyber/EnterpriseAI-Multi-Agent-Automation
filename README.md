# EnterpriseAI - Enterprise Multi-Agent AI Automation Platform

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
.\.venv\Scripts\Activate.ps1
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
