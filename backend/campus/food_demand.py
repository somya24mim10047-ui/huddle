
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from uuid import uuid4
from statistics import mean

from campus.events import EVENTS


# Student Food Demand API
router = APIRouter(
    prefix="/campus",
    tags=["Student Food Demand"]
)


# Temporary storage for student submissions
FOOD_DEMANDS = {}


# Student food demand request model
class FoodDemandCreate(BaseModel):

    food_preference: Literal[
        "vegetarian",
        "non_vegetarian",
        "vegan",
        "eggetarian",
        "no_preference"
    ]

    cuisine: str = Field(min_length=2)

    max_budget: float = Field(gt=0)

    meals_required: int = Field(gt=0, le=20)


# API 1: Submit student food demand
@router.post("/events/{event_id}/demand")
def submit_food_demand(
    event_id: str,
    demand: FoodDemandCreate
):

    # Check whether the event exists
    if event_id not in EVENTS:
        raise HTTPException(
            status_code=404,
            detail="College event not found"
        )

    submission_id = str(uuid4())[:8]

    demand_data = {
        "submission_id": submission_id,
        "event_id": event_id,
        **demand.model_dump()
    }

    if event_id not in FOOD_DEMANDS:
        FOOD_DEMANDS[event_id] = []

    FOOD_DEMANDS[event_id].append(demand_data)

    return {
        "message": "Student food demand submitted successfully",
        "submission": demand_data
    }


# API 2: View aggregated student demand
@router.get("/events/{event_id}/demand")
def get_food_demand(event_id: str):

    # Check event
    if event_id not in EVENTS:
        raise HTTPException(
            status_code=404,
            detail="College event not found"
        )

    submissions = FOOD_DEMANDS.get(event_id, [])

    if not submissions:
        return {
            "event_id": event_id,
            "total_students": 0,
            "total_meals": 0,
            "message": "No student food demand submitted yet"
        }

    # Calculate total meals
    total_meals = sum(
        item["meals_required"] for item in submissions
    )

    # Count meals by food preference
    preference_counts = {}

    for item in submissions:
        preference = item["food_preference"]

        preference_counts[preference] = (
            preference_counts.get(preference, 0)
            + item["meals_required"]
        )

    # Count meals by cuisine
    cuisine_counts = {}

    for item in submissions:
        cuisine = item["cuisine"].strip().title()

        cuisine_counts[cuisine] = (
            cuisine_counts.get(cuisine, 0)
            + item["meals_required"]
        )

    # Calculate budget statistics
    budgets = [
        item["max_budget"] for item in submissions
    ]

    return {
        "event_id": event_id,
        "event_name": EVENTS[event_id]["event_name"],
        "total_students": len(submissions),
        "total_meals": total_meals,
        "food_preference_demand": preference_counts,
        "cuisine_demand": cuisine_counts,
        "budget_analysis": {
            "minimum_budget": min(budgets),
            "average_budget": round(mean(budgets), 2),
            "maximum_budget": max(budgets)
        }
    }
