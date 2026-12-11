from agents.base import ask_gemini

def run_support_agent(message: str) -> str:
    return ask_gemini(
        "Draft a polite and professional customer support reply. "
        "Do not promise refunds or policy exceptions. A human will review it.\n\n"
        + message,
        "You are an enterprise customer support assistant."
    )
