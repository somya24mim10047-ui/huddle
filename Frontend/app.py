
import streamlit as st
import requests
import uuid
import textwrap
import html
from urllib.parse import quote


# ===================================
# PAGE CONFIGURATION
# ===================================

st.set_page_config(
    page_title="PlanTogether | Group plans, sorted",
    page_icon="🍊",
    layout="wide"
)


# ===================================
# SESSION STATE
# ===================================

if "member_id" not in st.session_state:
    st.session_state["member_id"] = str(uuid.uuid4())

if "restaurants" not in st.session_state:
    st.session_state["restaurants"] = []

if "restaurant_source" not in st.session_state:
    st.session_state["restaurant_source"] = "unknown"

if "restaurant_budget" not in st.session_state:
    st.session_state["restaurant_budget"] = None

if "restaurant_search_done" not in st.session_state:
    st.session_state["restaurant_search_done"] = False


# ===================================
# HTML RENDERING HELPER
# ===================================

def render_html(content):
    """
    Render HTML directly using Streamlit.
    This avoids Markdown interpreting HTML as code blocks.
    """
    st.html(textwrap.dedent(content).strip())


# ===================================
# BACKEND CONFIGURATION
# ===================================

API_BASE = st.sidebar.text_input(
    "🔌 Backend API",
    "https://huddle-backend1.onrender.com"
).rstrip("/")

st.sidebar.markdown("---")
st.sidebar.markdown("**PlanTogether**")
st.sidebar.caption(
    "Good food. Good people. Budgets kept private."
)
st.sidebar.markdown(
    "🔒 Privacy-first · 👥 Made for groups"
)


# ===================================
# CUSTOM CSS
# ===================================

render_html("""
<style>

.stApp {
    background-color: #fffaf5;
}

.hero {
    background: linear-gradient(120deg, #fff0df, #ffe0c2);
    padding: 2.5rem;
    border-radius: 22px;
    margin-bottom: 1.5rem;
}

.eyebrow {
    color: #b84f00;
    font-size: .78rem;
    font-weight: 800;
    letter-spacing: 1.5px;
}

.hero h1 {
    color: #40220f;
    font-size: 3rem;
    font-weight: 850;
    line-height: 1.15;
}

.hero p {
    color: #72513b;
    font-size: 1.05rem;
}

.section-title {
    font-size: 1.65rem;
    font-weight: 800;
    color: #40220f;
    margin-bottom: .3rem;
}

.section-sub {
    color: #806b5b;
    margin-bottom: 1.2rem;
}

.panel {
    background: white;
    border: 1px solid #f1e5d9;
    border-radius: 16px;
    padding: 1.3rem;
    margin: .6rem 0;
    color: #40220f;
}

.food-card {
    background: white;
    border: 1px solid #f1e5d9;
    border-radius: 16px;
    padding: 1rem 1.1rem;
    margin: .65rem 0;
    box-shadow: 0 4px 14px rgba(60,30,0,.035);
    color: #40220f;
}

.food-name {
    font-size: 1.05rem;
    font-weight: 800;
    margin-bottom: .65rem;
    color: #40220f;
}

.pill {
    display: inline-block;
    background: #fff0df;
    color: #b84f00;
    border-radius: 99px;
    padding: .25rem .65rem;
    font-size: .78rem;
    font-weight: 750;
    margin: .15rem .2rem .1rem 0;
}

.food-card hr {
    border: none;
    border-top: 1px solid #f1e5d9;
    margin: .9rem 0;
}

</style>
""")


# ===================================
# BACKEND API FUNCTIONS
# ===================================

def api_get(path, params=None):

    try:
        response = requests.get(
            API_BASE + path,
            params=params,
            timeout=60
        )

        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:

        st.error(f"Backend connection failed: {error}")

        st.info(
            "Make sure the backend is running and "
            "the API URL in the sidebar is correct."
        )

        return None


def api_post(path, payload):

    try:
        response = requests.post(
            API_BASE + path,
            json=payload,
            timeout=60
        )

        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:

        st.error(f"Backend connection failed: {error}")

        st.info(
            "Make sure the backend is running and "
            "the API URL in the sidebar is correct."
        )

        return None


# ===================================
# HERO SECTION
# ===================================

render_html("""
<div class="hero">

    <div class="eyebrow">
        THE GROUP PLAN, WITHOUT THE GROUP CHAT CHAOS
    </div>

    <h1>
        Good plans.<br>
        Great company. 🍊
    </h1>

    <p>
        Bring the conversation, find your place,
        and agree on a budget — together.
    </p>

</div>
""")


# ===================================
# TABS
# ===================================

tabs = st.tabs([
    "✨ Make a plan",
    "🙋 Join the plan",
    "💸 Group budget",
    "🍽️ Find food",
    "🎓 Campus Food"
])


# ===================================
# TAB 1: MAKE A PLAN
# ===================================

with tabs[0]:

    render_html("""
    <div class="section-title">
        Start with the group chat
    </div>

    <div class="section-sub">
        Paste the messy thread. We’ll turn the details into a tidy plan preview.
    </div>
    """)

    left, right = st.columns(
        [1.25, .75],
        gap="large"
    )

    with left:

        thread = st.text_area(
            "Conversation",
            height=210,
            placeholder=(
                "Birthday scene tomorrow? 12 people... "
                "Vijay Nagar... some veg, some non-veg..."
            )
        )

        if st.button(
            "✨ Make it a plan",
            type="primary",
            use_container_width=True
        ):

            if not thread.strip():

                st.warning("Paste a conversation first.")

            else:

                result = api_post(
                    "/plan",
                    {"thread": thread}
                )

                if result:

                    st.session_state["plan_result"] = result
                    st.session_state["plan_id"] = result.get("id")

                    st.session_state.pop("range_data", None)

                    st.session_state["restaurants"] = []
                    st.session_state["restaurant_budget"] = None
                    st.session_state["restaurant_search_done"] = False

                    st.success("Your plan is ready!")

    with right:

        render_html("""
        <div class="panel">

            <span class="pill">HOW IT WORKS</span>

            <h3>Less scrolling.<br>More celebrating.</h3>

            <p>① Drop in the chat</p>
            <p>② Share your plan ID</p>
            <p>③ Collect private budgets</p>
            <p>④ Pick a place everyone can enjoy</p>

        </div>
        """)

    result = st.session_state.get("plan_result")

    if result:

        plan = result.get("plan", result)
        plan_id = result.get("id")

        st.markdown("#### 🧾 Plan preview")
        st.json(plan)

        if plan_id:

            safe_plan_id = html.escape(str(plan_id))

            render_html(f"""
            <div class="panel">

                <span class="pill">PLAN CREATED</span>

                <h4>Share this Plan ID with your friends</h4>

                <code>{safe_plan_id}</code>

                <p style="color:#777">
                    Members can submit their private budget using the Join tab.
                </p>

            </div>
            """)


# ===================================
# TAB 2: JOIN THE PLAN
# ===================================

with tabs[1]:

    render_html("""
    <div class="section-title">
        You’re invited 🎈
    </div>

    <div class="section-sub">
        Tell the group if you’re in and add your personal budget privately.
    </div>
    """)

    plan_id = st.text_input(
        "Plan ID",
        value=st.session_state.get("plan_id", "") or "",
        key="member_plan"
    )

    c1, c2 = st.columns([1, 1])

    with c1:

        consent = st.radio(
            "Are you joining?",
            [
                "Yes, count me in!",
                "Sorry, can’t make it"
            ],
            horizontal=False
        )

    with c2:

        budget = st.number_input(
            "Your private budget (₹)",
            min_value=1,
            step=100,
            value=1000
        )

        render_html("""
        <div class="panel">
            🔒 <b>Your budget stays yours.</b><br>
            <small>
                Only the combined range is shared with the group.
            </small>
        </div>
        """)

    if st.button(
        "🔐 Send my response",
        use_container_width=True
    ):

        if not plan_id.strip():

            st.warning("Enter the Plan ID first.")

        else:

            answer = api_post(
                f"/plan/{quote(plan_id, safe='')}/budget",
                {
                    "member_id": st.session_state["member_id"],
                    "budget": int(budget),
                    "yes": consent == "Yes, count me in!"
                }
            )

            if answer:

                st.success(
                    answer.get(
                        "message",
                        "Response received"
                    )
                )


# ===================================
# TAB 3: GROUP BUDGET
# ===================================

with tabs[2]:

    render_html("""
    <div class="section-title">
        Find the group’s sweet spot 💸
    </div>

    <div class="section-sub">
        A shared range, not anyone’s personal number.
        No awkward budget reveals.
    </div>
    """)

    range_id = st.text_input(
        "Plan ID",
        value=st.session_state.get("plan_id", "") or "",
        key="group_plan"
    )

    if st.button(
        "↻ Reveal group range",
        use_container_width=True
    ):

        if range_id.strip():

            data = api_get(
                f"/plan/{quote(range_id, safe='')}/range"
            )

            if data:

                st.session_state["range_data"] = data
                st.session_state["active_budget_plan_id"] = range_id

        else:

            st.warning("Enter the Plan ID.")

    data = st.session_state.get("range_data")

    if data:

        low, high = data.get(
            "range",
            [None, None]
        )

        st.metric(
            "Friends responded",
            data.get("responses", 0)
        )

        if low is not None and high is not None:

            render_html(f"""
            <div class="hero" style="padding:1.5rem">

                <div class="eyebrow">
                    THE GROUP COMFORT ZONE
                </div>

                <h1 style="font-size:2.6rem">
                    ₹{low:,.2f} – ₹{high:,.2f}
                </h1>

                <p>
                    One range. Everyone’s privacy respected.
                </p>

            </div>
            """)

        else:

            st.info(
                "Waiting for enough attending members "
                "to calculate the group range."
            )

        st.caption(
            "This view intentionally never shows individual budgets."
        )


# ===================================
# TAB 4: FIND FOOD
# ===================================

with tabs[3]:

    render_html("""
    <div class="section-title">
        What are we eating? 🍕
    </div>

    <div class="section-sub">
        Explore spots around your meetup location.
    </div>
    """)

    address = st.text_input(
        "Meetup location",
        "Vijay Nagar Indore",
        key="restaurant_address"
    )

    current_plan_id = st.session_state.get("plan_id")

    if current_plan_id:

        st.caption(
            f"Using current plan: {current_plan_id}"
        )

    else:

        st.info(
            "Create a plan first to enable group-budget comparisons. "
            "You can still search restaurants."
        )

    if st.button(
        "🍴 Find places",
        use_container_width=True
    ):

        if not address.strip():

            st.warning("Enter a meetup location.")

        else:

            with st.spinner(
                "Finding restaurants through Swiggy..."
            ):

                params = {
                    "address": address
                }

                if current_plan_id:
                    params["plan_id"] = current_plan_id

                data = api_get(
                    "/restaurants",
                    params
                )

            if data is not None:

                st.session_state["restaurants"] = data.get(
                    "restaurants",
                    []
                )

                st.session_state["restaurant_source"] = data.get(
                    "source",
                    "unknown"
                )

                st.session_state["restaurant_budget"] = data.get(
                    "group_budget_per_person"
                )

                st.session_state["restaurant_search_done"] = True

    restaurants = st.session_state.get(
        "restaurants",
        []
    )

    # -----------------------------------
    # RESTAURANT RESULTS
    # -----------------------------------

    if restaurants:

        source = st.session_state.get(
            "restaurant_source",
            "unknown"
        )

        if source == "swiggy_live":

            st.success(
                "Live restaurant results received from Swiggy MCP."
            )

        elif source == "manual_fallback":

            st.info(
                "Showing fallback restaurant data."
            )

        # -----------------------------------
        # GROUP BUDGET INFORMATION
        # -----------------------------------

        budget_range = st.session_state.get(
            "restaurant_budget"
        )

        if budget_range:

            low, high = budget_range

            st.markdown(
                f"**Group per-person budget:** ₹{low:,.2f} – ₹{high:,.2f}"
            )

            st.caption(
                "Restaurant comparisons use twice the upper "
                "per-person budget as an estimated cost-for-two limit."
            )

        else:

            st.info(
                "Group budget is not available yet. "
                "Submit at least two attending members' budgets "
                "and search again."
            )

        # -----------------------------------
        # BUDGET COUNTS
        # -----------------------------------

        within_count = sum(
            1 for item in restaurants
            if item.get("budget_status") == "within_budget"
        )

        above_count = sum(
            1 for item in restaurants
            if item.get("budget_status") == "above_budget"
        )

        if budget_range:

            m1, m2 = st.columns(2)

            m1.metric(
                "Estimated within budget",
                within_count
            )

            m2.metric(
                "Above estimated budget",
                above_count
            )

        # -----------------------------------
        # RESTAURANT CARDS
        # -----------------------------------

        st.markdown("### 🍽️ Restaurant options")

        for item in restaurants:

            name = html.escape(
                str(item.get("name", "Restaurant"))
            )

            # Cuisine
            cuisines = item.get(
                "cuisines",
                item.get("cuisine", [])
            )

            if isinstance(cuisines, list):

                cuisine_text = ", ".join(
                    str(c) for c in cuisines
                )

            elif isinstance(cuisines, str):

                cuisine_text = cuisines

            else:

                cuisine_text = "Cuisine not listed"

            if not cuisine_text.strip():
                cuisine_text = "Cuisine not listed"

            cuisine_text = html.escape(cuisine_text)

            # Rating
            rating = item.get(
                "avgRating",
                item.get("rating", "—")
            )

            if rating is None or rating == "":
                rating = "—"

            rating = html.escape(str(rating))

            # Cost
            cost = html.escape(
                str(
                    item.get(
                        "costForTwo",
                        "Price unavailable"
                    )
                )
            )

            # Distance
            distance = item.get("distanceKm")

            if distance is not None:

                distance_text = html.escape(
                    f"{distance} km away"
                )

            else:

                distance_text = "Distance unavailable"

            # Delivery
            delivery = html.escape(
                str(
                    item.get(
                        "deliveryTimeRange",
                        "Delivery time unavailable"
                    )
                )
            )

            # Area
            area = html.escape(
                str(
                    item.get(
                        "areaName",
                        "Area unavailable"
                    )
                )
            )

            # Vegetarian information
            veg_value = item.get("veg")

            if veg_value is True:

                veg = "Veg-friendly"

            elif veg_value is False:

                veg = "Veg and non-veg"

            else:

                veg = "Veg options unverified"

            veg = html.escape(veg)

            # Availability
            availability = item.get(
                "availabilityStatus",
                "UNKNOWN"
            )

            if str(availability).upper() == "OPEN":

                status = "🟢 Open"

            else:

                status = f"Status: {availability}"

            status = html.escape(str(status))

            # Budget comparison
            budget_status = item.get(
                "budget_status",
                "unknown"
            )

            if budget_status == "within_budget":

                budget_label = "🟢 Within estimated budget"

            elif budget_status == "above_budget":

                budget_label = "🟠 Above estimated budget"

            else:

                budget_label = "⚪ Budget not verified"

            budget_label = html.escape(budget_label)

            # -----------------------------------
            # RENDER RESTAURANT CARD
            # -----------------------------------

            card_html = f"""
            <div class="food-card">

                <div class="food-name">
                    🍽️ {name}
                </div>

                <span class="pill">{cuisine_text}</span>
                <span class="pill">{veg}</span>
                <span class="pill">⭐ {rating}</span>

                <hr>

                <b>💰 {cost}</b>
                &nbsp; | &nbsp;
                🚴 {delivery}
                &nbsp; | &nbsp;
                📍 {distance_text}

                <br><br>

                <span class="pill">{area}</span>
                <span class="pill">{status}</span>
                <span class="pill">{budget_label}</span>

            </div>
            """

            render_html(card_html)

    elif st.session_state.get("restaurant_search_done"):

        st.info(
            "No restaurant results returned. "
            "Try another nearby address."
        )

        if st.session_state.get("restaurant_source") == "no_results":

            st.caption(
                "No restaurants were returned by the search. "
                "This does not necessarily mean delivery is unavailable."
            )

# ===================================
# CAMPUS FOOD HUB
# ===================================

with tabs[4]:

    st.markdown("## 🎓 Campus Food Hub")

    st.write(
        "Connect college events, student food demand, "
        "restaurant offers and surplus food rescue."
    )

    st.markdown("### 🏫 Register a College Event")

    with st.form("create_campus_event"):

        college_name = st.text_input("College name")

        event_name = st.text_input("Event name")

        event_date = st.date_input("Event date")

        location = st.text_input("Event location")

        expected_attendance = st.number_input(
            "Expected student attendance",
            min_value=1,
            value=100
        )

        description = st.text_area("Event description")

        submit_event = st.form_submit_button(
            "Register College Event"
        )

    if submit_event:

        payload = {
            "college_name": college_name,
            "event_name": event_name,
            "event_date": event_date.isoformat(),
            "location": location,
            "expected_attendance": int(expected_attendance),
            "description": description
        }

        try:
            response = requests.post(
                f"{API_BASE}/campus/events",
                json=payload,
                timeout=15
            )

            if response.status_code == 200:
                st.success("College event registered successfully!")
                st.json(response.json())

            else:
                st.error(f"Error: {response.text}")

        except requests.exceptions.RequestException as e:
            st.error(f"Backend connection error: {e}")

    st.markdown("---")
    st.markdown("### 📅 Registered College Events")

    try:
        response = requests.get(
            f"{API_BASE}/campus/events",
            timeout=15
        )

        if response.status_code == 200:
            data = response.json()
            events = data.get("events", [])

            if events:
                st.success(
                    f"Total registered events: {len(events)}"
                )

                for event in events:
                    with st.expander(
                        f"🎓 {event['event_name']} "
                        f"({event['college_name']})"
                    ):
                        st.write("**Event ID:**", event["event_id"])
                        st.write("**Date:**", event["event_date"])
                        st.write("**Location:**", event["location"])
                        st.write(
                            "**Expected attendance:**",
                            event["expected_attendance"]
                        )
                        st.write(
                            "**Description:**",
                            event["description"]
                        )
            else:
                st.info("No college events registered yet.")

        else:
            st.error("Could not load college events.")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")

    # ===================================
    # STUDENT FOOD DEMAND
    # ===================================

    st.markdown("---")
    st.markdown("### 🍱 Student Food Demand")

    st.write(
        "Tell Huddle what food students need and "
        "what they can afford."
    )

    try:
        event_response = requests.get(
            f"{API_BASE}/campus/events",
            timeout=15
        )

        if event_response.status_code == 200:

            available_events = event_response.json().get(
                "events", []
            )

            if available_events:

                selected_event = st.selectbox(
                    "Select your college event",
                    available_events,
                    format_func=lambda event: (
                        f"{event['event_name']} - "
                        f"{event['college_name']}"
                    ),
                    key="demand_event"
                )

                with st.form("student_food_demand_form"):

                    food_preference = st.selectbox(
                        "Food preference",
                        [
                            "vegetarian",
                            "non_vegetarian",
                            "vegan",
                            "eggetarian",
                            "no_preference"
                        ]
                    )

                    cuisine = st.text_input(
                        "Preferred cuisine",
                        placeholder="Example: North Indian"
                    )

                    max_budget = st.number_input(
                        "Maximum budget per meal (₹)",
                        min_value=1.0,
                        value=120.0
                    )

                    meals_required = st.number_input(
                        "Number of meals required",
                        min_value=1,
                        max_value=20,
                        value=1
                    )

                    submit_demand = st.form_submit_button(
                        "Submit Food Demand"
                    )

                if submit_demand:

                    if not cuisine.strip():
                        st.warning("Please enter your preferred cuisine.")

                    else:
                        demand_payload = {
                            "food_preference": food_preference,
                            "cuisine": cuisine.strip(),
                            "max_budget": float(max_budget),
                            "meals_required": int(meals_required)
                        }

                        try:
                            demand_response = requests.post(
                                f"{API_BASE}/campus/events/"
                                f"{selected_event['event_id']}/demand",
                                json=demand_payload,
                                timeout=15
                            )

                            if demand_response.status_code == 200:
                                st.success(
                                    "Student food demand submitted successfully!"
                                )
                                st.json(demand_response.json())

                            else:
                                st.error(demand_response.text)

                        except requests.exceptions.RequestException as e:
                            st.error(f"Connection error: {e}")

            else:
                st.info(
                    "Register a college event first "
                    "to collect student food demand."
                )

        else:
            st.error("Could not load college events.")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")

    # ===================================
    # AGGREGATED FOOD DEMAND ANALYSIS
    # ===================================

    st.markdown("---")
    st.markdown("### 📊 Campus Food Demand Analysis")

    try:
        response = requests.get(
            f"{API_BASE}/campus/events",
            timeout=15
        )

        if response.status_code == 200:

            events = response.json().get("events", [])

            if events:

                selected_analysis_event = st.selectbox(
                    "Select event to analyse demand",
                    events,
                    format_func=lambda event: (
                        f"{event['event_name']} - "
                        f"{event['college_name']}"
                    ),
                    key="analysis_event"
                )

                if st.button(
                    "Analyse Student Demand",
                    key="analyse_demand_button"
                ):

                    event_id = selected_analysis_event["event_id"]

                    demand_response = requests.get(
                        f"{API_BASE}/campus/events/"
                        f"{event_id}/demand",
                        timeout=15
                    )

                    if demand_response.status_code == 200:

                        demand_data = demand_response.json()

                        st.session_state["campus_demand_result"] = (
                            demand_data
                        )

                    else:
                        st.error(demand_response.text)

                demand_data = st.session_state.get(
                    "campus_demand_result"
                )

                if (
                    demand_data
                    and demand_data.get("event_id")
                    == selected_analysis_event["event_id"]
                ):

                    st.success("Demand analysis loaded!")

                    c1, c2 = st.columns(2)

                    c1.metric(
                        "Student submissions",
                        demand_data.get("total_students", 0)
                    )

                    c2.metric(
                        "Total meals required",
                        demand_data.get("total_meals", 0)
                    )

                    if demand_data.get("total_meals", 0) > 0:

                        st.markdown("#### Food preference demand")

                        st.json(
                            demand_data.get(
                                "food_preference_demand", {}
                            )
                        )

                        st.markdown("#### Cuisine demand")

                        st.json(
                            demand_data.get("cuisine_demand", {})
                        )

                        st.markdown("#### Budget analysis")

                        budget = demand_data.get(
                            "budget_analysis", {}
                        )

                        b1, b2, b3 = st.columns(3)

                        b1.metric(
                            "Minimum budget",
                            f"₹{budget.get('minimum_budget', 0)}"
                        )

                        b2.metric(
                            "Average budget",
                            f"₹{budget.get('average_budget', 0)}"
                        )

                        b3.metric(
                            "Maximum budget",
                            f"₹{budget.get('maximum_budget', 0)}"
                        )

                    else:
                        st.info(
                            "No student demand submitted for this event yet."
                        )

            else:
                st.info("Register an event first.")

        else:
            st.error("Could not load events.")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")

    # ===================================
    # RESTAURANT OFFERS
    # ===================================

    st.markdown("---")
    st.markdown("### 🍽️ Restaurant Special Offers")

    st.write(
        "Restaurants can propose affordable meals "
        "based on student food demand."
    )

    try:
        event_response = requests.get(
            f"{API_BASE}/campus/events",
            timeout=15
        )

        if event_response.status_code == 200:

            events = event_response.json().get("events", [])

            if events:

                selected_offer_event = st.selectbox(
                    "Select college event for restaurant offer",
                    events,
                    format_func=lambda event: (
                        f"{event['event_name']} - "
                        f"{event['college_name']}"
                    ),
                    key="restaurant_offer_event"
                )

                with st.form("restaurant_offer_form"):

                    restaurant_name = st.text_input(
                        "Restaurant name"
                    )

                    food_name = st.text_input(
                        "Food item name",
                        placeholder="Example: North Indian Veg Thali"
                    )

                    food_preference = st.selectbox(
                        "Food preference",
                        [
                            "vegetarian",
                            "non_vegetarian",
                            "vegan",
                            "eggetarian"
                        ],
                        key="offer_food_preference"
                    )

                    price_per_meal = st.number_input(
                        "Price per meal (₹)",
                        min_value=1.0,
                        value=100.0,
                        key="offer_price"
                    )

                    meals_available = st.number_input(
                        "Meals available",
                        min_value=1,
                        value=100,
                        key="offer_quantity"
                    )

                    submit_offer = st.form_submit_button(
                        "Submit Restaurant Offer"
                    )

                if submit_offer:

                    if not restaurant_name.strip() or not food_name.strip():

                        st.warning(
                            "Please enter restaurant name and food item."
                        )

                    else:

                        offer_payload = {
                            "restaurant_name": restaurant_name.strip(),
                            "food_name": food_name.strip(),
                            "food_preference": food_preference,
                            "price_per_meal": float(price_per_meal),
                            "meals_available": int(meals_available)
                        }

                        try:
                            offer_response = requests.post(
                                f"{API_BASE}/campus/events/"
                                f"{selected_offer_event['event_id']}/offers",
                                json=offer_payload,
                                timeout=15
                            )

                            if offer_response.status_code == 200:

                                st.success(
                                    "Restaurant offer submitted successfully!"
                                )

                                st.json(offer_response.json())

                            else:
                                st.error(offer_response.text)

                        except requests.exceptions.RequestException as e:
                            st.error(f"Connection error: {e}")

            else:
                st.info("Register a college event first.")

        else:
            st.error("Could not load college events.")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")

    # ===================================
    # VIEW RESTAURANT OFFERS
    # ===================================

    st.markdown("### 📋 Available Restaurant Offers")

    try:
        events_response = requests.get(
            f"{API_BASE}/campus/events",
            timeout=15
        )

        if events_response.status_code == 200:

            events = events_response.json().get("events", [])

            if events:

                selected_view_event = st.selectbox(
                    "Select event to view offers",
                    events,
                    format_func=lambda event: (
                        f"{event['event_name']} - "
                        f"{event['college_name']}"
                    ),
                    key="view_restaurant_offer_event"
                )

                if st.button(
                    "View Restaurant Offers",
                    key="view_offers_button"
                ):

                    offers_response = requests.get(
                        f"{API_BASE}/campus/events/"
                        f"{selected_view_event['event_id']}/offers",
                        timeout=15
                    )

                    if offers_response.status_code == 200:

                        st.session_state["campus_offers_result"] = (
                            offers_response.json()
                        )

                    else:
                        st.error(offers_response.text)

                offers_data = st.session_state.get(
                    "campus_offers_result"
                )

                if (
                    offers_data
                    and offers_data.get("event_id")
                    == selected_view_event["event_id"]
                ):

                    st.success(
                        f"Total offers: {offers_data['total_offers']}"
                    )

                    for offer in offers_data.get("offers", []):

                        with st.expander(
                            f"🍽️ {offer['food_name']} "
                            f"by {offer['restaurant_name']}"
                        ):

                            st.write(
                                "**Food preference:**",
                                offer["food_preference"]
                            )

                            st.write(
                                "**Price per meal:**",
                                f"₹{offer['price_per_meal']}"
                            )

                            st.write(
                                "**Meals available:**",
                                offer["meals_available"]
                            )

                            st.write(
                                "**Offer ID:**",
                                offer["offer_id"]
                            )

            else:
                st.info("No college events registered yet.")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")

    # ===================================
    # SURPLUS FOOD RESCUE
    # ===================================
        # ===================================
    # MATCH RESTAURANT OFFERS
    # ===================================

    st.markdown("---")
    st.markdown("### 🤝 Match Student Demand with Restaurant Offers")

    st.write(
        "Find restaurants whose food offers match "
        "students' food preferences and budgets."
    )

    try:
        events_response = requests.get(
            f"{API_BASE}/campus/events",
            timeout=15
        )

        if events_response.status_code == 200:

            events = events_response.json().get("events", [])

            if events:

                selected_match_event = st.selectbox(
                    "Select event to find matching offers",
                    events,
                    format_func=lambda event: (
                        f"{event['event_name']} - "
                        f"{event['college_name']}"
                    ),
                    key="match_event"
                )

                if st.button(
                    "🔍 Find Matching Restaurant Offers",
                    key="find_matching_offers"
                ):

                    try:
                        match_response = requests.get(
                            f"{API_BASE}/campus/events/"
                            f"{selected_match_event['event_id']}/match-offers",
                            timeout=15
                        )

                        if match_response.status_code == 200:

                            match_data = match_response.json()

                            matches = match_data.get("matches", [])

                            if matches:

                                st.success(
                                    f"Found {len(matches)} matching restaurant offer(s)!"
                                )

                                for match in matches:

                                    with st.expander(
                                        f"🍽️ {match['restaurant_name']} - "
                                        f"{match['food_name']}"
                                    ):

                                        st.write(
                                            f"**Price per meal:** ₹{match['price_per_meal']}"
                                        )

                                        st.write(
                                            f"**Meals available:** {match['meals_available']}"
                                        )

                                        st.write(
                                            f"**Matching student submissions:** "
                                            f"{match['matching_students']}"
                                        )

                                        st.write(
                                            f"**Meals required:** {match['meals_required']}"
                                        )

                                        if match["budget_match"]:
                                            st.success("Budget match: Yes")

                                        if match["quantity_sufficient"]:
                                            st.success("Quantity sufficient: Yes")
                                        else:
                                            st.warning("Quantity is insufficient.")

                            else:
                                st.info(
                                    match_data.get(
                                        "message",
                                        "No matching restaurant offers found."
                                    )
                                )

                        else:
                            st.error(match_response.text)

                    except requests.exceptions.RequestException as e:
                        st.error(f"Connection error: {e}")

            else:
                st.info("Register a college event first.")

        else:
            st.error("Could not load college events.")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")
    st.markdown("---")
    st.markdown("### ♻️ Surplus Food Rescue")

    st.write(
        "Restaurants can list safe, unsold food at "
        "discounted prices after college events."
    )

    try:
        events_response = requests.get(
            f"{API_BASE}/campus/events",
            timeout=15
        )

        if events_response.status_code == 200:

            events = events_response.json().get("events", [])

            if events:

                selected_surplus_event = st.selectbox(
                    "Select college event",
                    events,
                    format_func=lambda event: (
                        f"{event['event_name']} - "
                        f"{event['college_name']}"
                    ),
                    key="surplus_event"
                )

                with st.form("surplus_food_form"):

                    restaurant_name = st.text_input(
                        "Restaurant name",
                        key="surplus_restaurant"
                    )

                    food_name = st.text_input(
                        "Food item",
                        placeholder="Example: Veg Thali",
                        key="surplus_food_name"
                    )

                    food_preference = st.selectbox(
                        "Food preference",
                        [
                            "vegetarian",
                            "non_vegetarian",
                            "vegan",
                            "eggetarian"
                        ],
                        key="surplus_preference"
                    )

                    original_price = st.number_input(
                        "Original price (₹)",
                        min_value=1.0,
                        value=150.0
                    )

                    discounted_price = st.number_input(
                        "Discounted price (₹)",
                        min_value=1.0,
                        value=70.0
                    )

                    quantity = st.number_input(
                        "Available quantity",
                        min_value=1,
                        value=20
                    )

                    pickup_location = st.text_input(
                        "Pickup location",
                        placeholder="Example: VIT Bhopal Campus"
                    )

                    submit_surplus = st.form_submit_button(
                        "List Surplus Food"
                    )

                if submit_surplus:

                    if not restaurant_name.strip() or not food_name.strip() or not pickup_location.strip():

                        st.warning(
                            "Please complete all text fields."
                        )

                    elif discounted_price >= original_price:

                        st.warning(
                            "Discounted price must be lower than original price."
                        )

                    else:

                        surplus_payload = {
                            "restaurant_name": restaurant_name.strip(),
                            "food_name": food_name.strip(),
                            "food_preference": food_preference,
                            "original_price": float(original_price),
                            "discounted_price": float(discounted_price),
                            "quantity": int(quantity),
                            "pickup_location": pickup_location.strip()
                        }

                        try:
                            surplus_response = requests.post(
                                f"{API_BASE}/campus/events/"
                                f"{selected_surplus_event['event_id']}/surplus",
                                json=surplus_payload,
                                timeout=15
                            )

                            if surplus_response.status_code == 200:

                                st.success(
                                    "Surplus food listed successfully!"
                                )

                                st.json(surplus_response.json())

                            else:
                                st.error(surplus_response.text)

                        except requests.exceptions.RequestException as e:
                            st.error(f"Connection error: {e}")

            else:
                st.info("Register a college event first.")

        else:
            st.error("Could not load college events.")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")

    # ===================================
    # VIEW SURPLUS FOOD
    # ===================================

    st.markdown("### 🛍️ Available Discounted Food")

    try:
        events_response = requests.get(
            f"{API_BASE}/campus/events",
            timeout=15
        )

        if events_response.status_code == 200:

            events = events_response.json().get("events", [])

            if events:

                selected_view_surplus_event = st.selectbox(
                    "Select event to view discounted food",
                    events,
                    format_func=lambda event: (
                        f"{event['event_name']} - "
                        f"{event['college_name']}"
                    ),
                    key="view_surplus_event"
                )

                if st.button(
                    "Find Discounted Food",
                    key="view_surplus_button"
                ):

                    surplus_response = requests.get(
                        f"{API_BASE}/campus/events/"
                        f"{selected_view_surplus_event['event_id']}/surplus",
                        timeout=15
                    )

                    if surplus_response.status_code == 200:

                        st.session_state["campus_surplus_result"] = (
                            surplus_response.json()
                        )

                    else:
                        st.error(surplus_response.text)

                surplus_data = st.session_state.get(
                    "campus_surplus_result"
                )

                if (
                    surplus_data
                    and surplus_data.get("event_id")
                    == selected_view_surplus_event["event_id"]
                ):

                    food_items = surplus_data.get(
                        "available_food", []
                    )

                    st.success(
                        f"Total surplus listings: {len(food_items)}"
                    )

                    if food_items:

                        for item in food_items:

                            with st.expander(
                                f"♻️ {item['food_name']} "
                                f"by {item['restaurant_name']}"
                            ):

                                st.write(
                                    "**Original price:**",
                                    f"₹{item['original_price']}"
                                )

                                st.write(
                                    "**Discounted price:**",
                                    f"₹{item['discounted_price']}"
                                )

                                st.write(
                                    "**Quantity:**",
                                    item["quantity"]
                                )

                                st.write(
                                    "**Pickup location:**",
                                    item["pickup_location"]
                                )

                                st.write(
                                    "**Status:**",
                                    item["status"]
                                )

                    else:
                        st.info("No surplus food listed for this event.")

            else:
                st.info("No college events registered yet.")

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")
      
# ===================================
# FOOTER
# ===================================

st.markdown("---")

render_html("""
<center>
    <small>
        Made for the moments worth getting together for · PlanTogether
    </small>
</center>
""")
