from agents.base import ask_gemini

def run_report_agent(request: str) -> str:
    return ask_gemini(
        "Prepare a professional report with title, executive summary, findings, "
        "recommendations, risks and next steps. Never fabricate data.\n\n"
        + request,
        "You are an enterprise report writing assistant."
    )
