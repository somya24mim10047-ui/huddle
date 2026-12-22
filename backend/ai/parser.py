
import json
from datetime import date

from ai.prompt import SYSTEM_PROMPT
from ai.validator import validate_plan
from ai.gemini_client import generate


def parse_whatsapp_thread(thread, reference_date=None):
    """
    Convert a WhatsApp conversation into a structured Huddle plan.
    """

    if not isinstance(thread, str) or not thread.strip():
        raise ValueError("WhatsApp conversation cannot be empty.")

    if reference_date is None:
        reference_date = date.today().isoformat()

    user_prompt = f"""
Reference date: {reference_date}

WhatsApp conversation:
{thread}

Extract the final agreed food-order plan.
Return only the required JSON.
"""

    # Send the conversation to Gemini
    response = generate(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt
    )

    # Convert Gemini response into Python dictionary
    try:
        plan = json.loads(response)
    except (json.JSONDecodeError, TypeError):
        raise ValueError("Gemini returned invalid JSON.")

    # Validate the extracted plan
    return validate_plan(plan)
