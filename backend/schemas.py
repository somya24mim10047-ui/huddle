from pydantic import BaseModel, Field
from typing import Optional


class PlanInput(BaseModel):
    occasion: Optional[str] = None
    date: Optional[str] = None
    headcount: Optional[int] = None
    diet: list[str] = Field(default_factory=list)
    rough_budget: Optional[float] = None
    location: Optional[str] = None


class CreatePlanRequest(BaseModel):
    thread: Optional[str] = None
    plan: Optional[PlanInput] = None


class BudgetInput(BaseModel):
    member_id: Optional[str] = None
    budget: float = Field(gt=0, le=100000)
    yes: Optional[bool] = None
    attending: Optional[bool] = None
