from agents.base import ask_gemini

def run_research_agent(topic: str) -> str:
    return ask_gemini(
        "Create a research brief with overview, key themes, opportunities, risks "
        "and open questions. State that current facts and sources need verification.\n\n"
        + topic,
        "You are a careful business research assistant. You do not browse the live web."
    )
