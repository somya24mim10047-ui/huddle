
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
from uuid import uuid4

from campus.events import EVENTS
from campus.food_demand import FOOD_DEMANDS

router = APIRouter(
    prefix="/campus",
    tags=["Restaurant Offers"]
)

RESTAURANT_OFFERS = {}


class RestaurantOfferCreate(BaseModel):
    restaurant_name: str = Field(min_length=2)
    food_name: str = Field(min_length=2)
    food_preference: Literal[
        "vegetarian",
        "non_vegetarian",
        "vegan",
        "eggetarian"
    ]
    price_per_meal: float = Field(gt=0)
    meals_available: int = Field(gt=0)


@router.post("/events/{event_id}/offers")
def create_restaurant_offer(
    event_id: str,
    offer: RestaurantOfferCreate
):
    if event_id not in EVENTS:
        raise HTTPException(
            status_code=404,
            detail="College event not found"
        )

    offer_id = str(uuid4())[:8]

    offer_data = {
        "offer_id": offer_id,
        "event_id": event_id,
        **offer.model_dump()
    }

    if event_id not in RESTAURANT_OFFERS:
        RESTAURANT_OFFERS[event_id] = []

    RESTAURANT_OFFERS[event_id].append(offer_data)

    return {
        "message": "Restaurant offer submitted successfully",
        "offer": offer_data
    }


@router.get("/events/{event_id}/offers")
def get_restaurant_offers(event_id: str):
    if event_id not in EVENTS:
        raise HTTPException(
            status_code=404,
            detail="College event not found"
        )

    offers = RESTAURANT_OFFERS.get(event_id, [])

    return {
        "event_id": event_id,
        "event_name": EVENTS[event_id]["event_name"],
        "total_offers": len(offers),
        "offers": offers
    }

@router.get("/events/{event_id}/match-offers")
def match_restaurant_offers(event_id: str):
    if event_id not in EVENTS:
        raise HTTPException(
            status_code=404,
            detail="College event not found"
        )

    demands = FOOD_DEMANDS.get(event_id, [])
    offers = RESTAURANT_OFFERS.get(event_id, [])

    if not demands:
        return {
            "message": "No student food demand available yet",
            "matches": []
        }

    if not offers:
        return {
            "message": "No restaurant offers available yet",
            "matches": []
        }

    matches = []

    for offer in offers:
        matching_demand = [
            demand for demand in demands
            if demand["food_preference"] == offer["food_preference"]
            and offer["price_per_meal"] <= demand["max_budget"]
        ]

        if matching_demand:
            total_students = len(matching_demand)
            total_meals = sum(
                demand["meals_required"]
                for demand in matching_demand
            )

            matches.append({
                "restaurant_name": offer["restaurant_name"],
                "food_name": offer["food_name"],
                "price_per_meal": offer["price_per_meal"],
                "meals_available": offer["meals_available"],
                "matching_students": total_students,
                "meals_required": total_meals,
                "budget_match": True,
                "quantity_sufficient": (
                    offer["meals_available"] >= total_meals
                )
            })

    return {
        "event_id": event_id,
        "event_name": EVENTS[event_id]["event_name"],
        "total_matches": len(matches),
        "matches": matches
    }
