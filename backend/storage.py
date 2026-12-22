
import uuid

PLANS = {}
MEMBER_RESPONSES = {}


def create_plan(plan_data):
    plan_id = str(uuid.uuid4())[:8]

    PLANS[plan_id] = plan_data
    MEMBER_RESPONSES[plan_id] = {}

    return plan_id


def save_response(plan_id, member_id, budget, attending):
    if plan_id not in PLANS:
        raise ValueError("Plan not found")

    MEMBER_RESPONSES[plan_id][member_id] = {
        "budget": budget,
        "attending": attending
    }


def get_responses(plan_id):
    return MEMBER_RESPONSES.get(plan_id, {})


def get_plan(plan_id):
    return PLANS.get(plan_id)
