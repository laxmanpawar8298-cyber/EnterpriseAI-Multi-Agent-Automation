from orchestrator.workflow import route_task

def test_support_routing():
    assert route_task({"task": "Draft a customer complaint reply", "task_type": "auto"}) == "support"

def test_research_routing():
    assert route_task({"task": "Research market trends", "task_type": "auto"}) == "research"

def test_document_routing():
    assert route_task({"task": "Summarize this document", "task_type": "auto"}) == "document"

def test_manual_agent_selection():
    assert route_task({"task": "hello", "task_type": "support"}) == "support"
