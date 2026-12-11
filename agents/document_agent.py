from agents.base import ask_gemini

def run_document_agent(text: str) -> str:
    return ask_gemini(
        "Summarize this document. Include executive summary, key points, "
        "important figures, risks and suggested actions. Do not invent facts.\n\n"
        + text[:25000],
        "You are an accurate enterprise document analysis assistant."
    )
