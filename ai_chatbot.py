from google import genai
import os

def ask_ai(question):

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        return "API key not found. Please configure it first."

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=(
                "You are LearnMate AI, a friendly school study assistant. "
                "Explain concepts in simple language with examples. "
                "Keep answers educational and age-appropriate.\n\n"
                + question
            )
        )

        return response.text

    except Exception as e:
        return f"Unable to get an AI response: {e}"
