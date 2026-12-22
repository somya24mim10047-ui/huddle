

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from datetime import date
from uuid import uuid4


# Create Campus Events API router
router = APIRouter(
    prefix="/campus",
    tags=["Campus Events"]
)


# Temporary storage for college events
EVENTS = {}


# Request model for creating an event
class EventCreate(BaseModel):
    college_name: str = Field(min_length=2)
    event_name: str = Field(min_length=2)
    event_date: date
    location: str = Field(min_length=2)
    expected_attendance: int = Field(gt=0)
    description: str = ""


# API 1: Create a college event
@router.post("/events")
def create_event(event: EventCreate):

    event_id = str(uuid4())[:8]

    event_data = {
        "event_id": event_id,
        **event.model_dump(mode="json")
    }

    EVENTS[event_id] = event_data

    return {
        "message": "College event created successfully",
        "event": event_data
    }


# API 2: Get all college events
@router.get("/events")
def get_events():

    return {
        "total_events": len(EVENTS),
        "events": list(EVENTS.values())
    }


# API 3: Get a particular college event
@router.get("/events/{event_id}")
def get_event(event_id: str):

    if event_id not in EVENTS:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return EVENTS[event_id]


# API 4: Delete a college event
@router.delete("/events/{event_id}")
def delete_event(event_id: str):

    if event_id not in EVENTS:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    deleted_event = EVENTS.pop(event_id)

    return {
        "message": "Event deleted successfully",
        "deleted_event": deleted_event
    }
