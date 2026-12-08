
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load API key
load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file!")

# Gemini client
client = genai.Client(api_key=api_key)


def ask_gemini(question):

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=question
    )

    return response.text



