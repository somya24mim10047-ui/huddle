
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Locate .env in the main huddle folder
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_FILE)

_client = None


def get_client():
    global _client

    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is missing from the main Huddle .env file."
            )

        _client = genai.Client(api_key=api_key)

    return _client


def generate(system_prompt, user_prompt):
    client = get_client()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"{system_prompt}\n\n{user_prompt}"
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text.strip()
