import sys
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
