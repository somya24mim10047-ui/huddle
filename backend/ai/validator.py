
from datetime import date


def validate_plan(plan):
    """
    Validate the WhatsApp plan JSON before using it
    in the Huddle application.
    """

    required_fields = [
        "occasion",
        "date",
        "headcount",
        "diet",
        "rough_budget",
        "location"
    ]

    # Check that input is a dictionary
    if not isinstance(plan, dict):
        raise ValueError("Plan must be a JSON object.")

    # Check that all required fields are present
    for field in required_fields:
        if field not in plan:
            raise ValueError(f"Missing required field: {field}")

    # Check for unexpected fields
    if set(plan.keys()) != set(required_fields):
        raise ValueError("Plan contains unexpected fields.")

    # Validate occasion
    if plan["occasion"] is not None:
        if not isinstance(plan["occasion"], str):
            raise ValueError("Occasion must be text or null.")

    # Validate date
    if plan["date"] is not None:
        if not isinstance(plan["date"], str):
            raise ValueError("Date must be text or null.")

        try:
            date.fromisoformat(plan["date"])
        except ValueError:
            raise ValueError("Date must use YYYY-MM-DD format.")

    # Validate headcount
    if plan["headcount"] is not None:
        if type(plan["headcount"]) is not int or plan["headcount"] <= 0:
            raise ValueError("Headcount must be a positive integer or null.")

    # Validate diet
    if not isinstance(plan["diet"], list):
        raise ValueError("Diet must be a list.")

    allowed_diets = {"veg", "non-veg"}

    for diet in plan["diet"]:
        if diet not in allowed_diets:
            raise ValueError("Diet can only contain veg or non-veg.")

    # Validate rough budget
    if plan["rough_budget"] is not None:
        if (
            isinstance(plan["rough_budget"], bool)
            or not isinstance(plan["rough_budget"], (int, float))
            or plan["rough_budget"] < 0
        ):
            raise ValueError("Budget must be a non-negative number or null.")

    # Validate location
    if plan["location"] is not None:
        if not isinstance(plan["location"], str):
            raise ValueError("Location must be text or null.")

    return plan
