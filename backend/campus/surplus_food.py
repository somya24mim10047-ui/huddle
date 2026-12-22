
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from uuid import uuid4
from typing import Literal

from campus.events import EVENTS

router = APIRouter(
    prefix="/campus",
    tags=["Surplus Food Rescue"]
)

SURPLUS_FOOD = {}


class SurplusFoodCreate(BaseModel):
    restaurant_name: str = Field(min_length=2)
    food_name: str = Field(min_length=2)
    food_preference: Literal[
        "vegetarian",
        "non_vegetarian",
        "vegan",
        "eggetarian"
    ]
    original_price: float = Field(gt=0)
    discounted_price: float = Field(gt=0)
    quantity: int = Field(gt=0)
    pickup_location: str = Field(min_length=2)


@router.post("/events/{event_id}/surplus")
def create_surplus_food(event_id: str, food: SurplusFoodCreate):

    if event_id not in EVENTS:
        raise HTTPException(
            status_code=404,
            detail="College event not found"
        )

    if food.discounted_price >= food.original_price:
        raise HTTPException(
            status_code=400,
            detail="Discounted price must be lower than original price"
        )

    food_id = str(uuid4())[:8]

    food_data = {
        "food_id": food_id,
        "event_id": event_id,
        **food.model_dump(),
        "status": "available"
    }

    if event_id not in SURPLUS_FOOD:
        SURPLUS_FOOD[event_id] = []

    SURPLUS_FOOD[event_id].append(food_data)

    return {
        "message": "Surplus food listed successfully",
        "surplus_food": food_data
    }


@router.get("/events/{event_id}/surplus")
def get_surplus_food(event_id: str):

    if event_id not in EVENTS:
        raise HTTPException(
            status_code=404,
            detail="College event not found"
        )

    food_items = SURPLUS_FOOD.get(event_id, [])

    return {
        "event_id": event_id,
        "event_name": EVENTS[event_id]["event_name"],
        "total_surplus_items": len(food_items),
        "available_food": food_items
    }
