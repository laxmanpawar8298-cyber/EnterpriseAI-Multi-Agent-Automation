from google import genai
from config.settings import GEMINI_API_KEY, GEMINI_MODEL

def ask_gemini(prompt: str, instruction: str = "") -> str:
    if not GEMINI_API_KEY:
        return (
            "[DEMO MODE] Gemini API key is not configured. "
            "Copy .env.example to .env and add your key to enable AI responses.\n\n"
            f"Received task: {prompt[:500]}"
        )

    client = genai.Client(api_key=GEMINI_API_KEY)
    full_prompt = f"{instruction}\n\n{prompt}" if instruction else prompt
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=full_prompt
    )
    return response.text or "No response returned by Gemini."
