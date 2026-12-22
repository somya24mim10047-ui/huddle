import uuid
import re
from campus.events import router as campus_router
from campus.food_demand import router as food_demand_router
from campus.restaurant_offers import router as restaurant_offers_router
from campus.surplus_food import router as surplus_food_router

from fastapi import FastAPI, HTTPException

from schemas import CreatePlanRequest, BudgetInput
from storage import (
    create_plan,
    save_response,
    get_responses,
    get_plan
)
from logic import computeRange

from ai import parse_whatsapp_thread
from swiggy import get_restaurants as swiggy_search


app = FastAPI(title="Huddle Backend")
app.include_router(campus_router)
app.include_router(food_demand_router)
app.include_router(restaurant_offers_router)
app.include_router(surplus_food_router)

@app.get("/")
def home():
    return {"message": "Huddle backend is running!"}


# API 1: Create a group plan
@app.post("/plan")
def create_group_plan(request: CreatePlanRequest):

    if request.thread and request.thread.strip():

        try:
            # Member A's Gemini parser
            plan_data = parse_whatsapp_thread(request.thread)

        except ValueError as error:
            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        except Exception as error:
            print("Gemini parsing error:", error)

            raise HTTPException(
                status_code=502,
                detail="Could not parse the WhatsApp message. Check Gemini configuration and API access."
            )

    elif request.plan:

        plan_data = request.plan.model_dump()

    else:
        raise HTTPException(
            status_code=400,
            detail="Provide a WhatsApp thread or structured plan."
        )

    # Save parsed or structured plan
    plan_id = create_plan(plan_data)

    return {
        "id": plan_id,
        "plan": plan_data
    }


# API 2: Submit private member budget
@app.post("/plan/{plan_id}/budget")
def submit_budget(plan_id: str, request: BudgetInput):

    if get_plan(plan_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Plan not found"
        )

    attending = (
        request.yes
        if request.yes is not None
        else request.attending
    )

    if attending is None:
        raise HTTPException(
            status_code=400,
            detail="Please provide yes or attending."
        )

    member_id = request.member_id or str(uuid.uuid4())

    save_response(
        plan_id,
        member_id,
        request.budget,
        attending
    )

    return {"message": "Response received"}


# API 3: Get group budget range
@app.get("/plan/{plan_id}/range")
def get_budget_range(plan_id: str):

    if get_plan(plan_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Plan not found"
        )

    responses = get_responses(plan_id)

    attending_budgets = [
        response["budget"]
        for response in responses.values()
        if response["attending"] is True
    ]

    result = computeRange(attending_budgets)

    return {
        "range": [
            result["min_budget"],
            result["max_budget"]
        ],
        "responses": len(responses)
    }


# API 4: Search restaurants through Swiggy MCP

# API 4: Search restaurants through Swiggy MCP
@app.get("/restaurants")
async def get_restaurants(address: str, plan_id: str = None):

    if not address.strip():
        raise HTTPException(
            status_code=400,
            detail="Address cannot be empty."
        )

    # Get group budget if a plan ID is provided
    budget_range = None

    if plan_id:
        if get_plan(plan_id) is None:
            raise HTTPException(
                status_code=404,
                detail="Plan not found."
            )

        responses = get_responses(plan_id)

        attending_budgets = [
            response["budget"]
            for response in responses.values()
            if response["attending"] is True
        ]

        result = computeRange(attending_budgets)

        if (
            result["min_budget"] is not None
            and result["max_budget"] is not None
        ):
            budget_range = [
                result["min_budget"],
                result["max_budget"]
            ]

    # Search Swiggy
    try:
        restaurants = await swiggy_search(address)

    except Exception as error:
        print("Restaurant integration error:", error)
        restaurants = []

    # Compare restaurant cost for two with per-person group budget
    for restaurant in restaurants:

        cost_text = str(restaurant.get("costForTwo", ""))

        match = re.search(r"[\d,]+", cost_text)

        if budget_range is not None and match:
            cost_for_two = float(match.group().replace(",", ""))

            # Convert per-person budget to an estimated budget for two
            maximum_budget_for_two = budget_range[1] * 2

            if cost_for_two <= maximum_budget_for_two:
                restaurant["budget_status"] = "within_budget"
            else:
                restaurant["budget_status"] = "above_budget"

        else:
            restaurant["budget_status"] = "unknown"

    if restaurants:
        if any(
            restaurant.get("source") == "swiggy_live"
            for restaurant in restaurants
        ):
            source = "swiggy_live"
        else:
            source = "manual_fallback"
    else:
        source = "no_results"

    return {
        "address": address,
        "restaurants": restaurants,
        "source": source,
        "group_budget_per_person": budget_range
    }
