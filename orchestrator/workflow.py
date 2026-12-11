from typing import TypedDict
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
