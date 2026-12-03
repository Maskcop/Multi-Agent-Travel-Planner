
import uuid
import streamlit as st

from langchain_core.messages import HumanMessage
from langgraph.types import Command

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Voyage AI | Smart Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: #0B1220;
    color: #E5E7EB;
}

/* Hide default Streamlit header */
header[data-testid="stHeader"] {
    background: transparent;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #111C2E;
    border-right: 1px solid #26364D;
}

/* Headings */
h1, h2, h3 {
    color: #F8FAFC !important;
}

/* Paragraphs */
p, label {
    color: #CBD5E1;
}

/* Hero */
.hero {
    background: linear-gradient(120deg, #172E4A, #174C63);
    border: 1px solid #31566C;
    border-radius: 22px;
    padding: 30px;
    margin-bottom: 25px;
}

.hero-title {
    font-size: 36px;
    font-weight: 800;
    color: #FFFFFF;
    margin-bottom: 8px;
}

.hero-subtitle {
    font-size: 15px;
    color: #B8D7E8;
}

/* Cards */
.custom-card {
    background: #142136;
    border: 1px solid #293B53;
    border-radius: 16px;
    padding: 22px;
    margin-bottom: 15px;
}

.card-title {
    color: #93C5FD;
    font-size: 17px;
    font-weight: 700;
    margin-bottom: 12px;
}

/* Metrics */
.metric-card {
    background: #142136;
    border: 1px solid #293B53;
    padding: 18px;
    border-radius: 15px;
}

.metric-label {
    color: #94A3B8;
    font-size: 13px;
}

.metric-value {
    color: #FFFFFF;
    font-size: 23px;
    font-weight: 800;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #2563EB, #0891B2);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px 20px;
    font-weight: 700;
    width: 100%;
    transition: 0.2s;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #1D4ED8, #0E7490);
    border: none;
    color: white;
}

/* Text area */
.stTextArea textarea {
    background: #111C2E;
    color: white;
    border: 1px solid #334155;
    border-radius: 12px;
}

/* Input */
.stTextInput input {
    background: #111C2E;
    color: white;
    border: 1px solid #334155;
    border-radius: 10px;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
}

.stTabs [data-baseweb="tab"] {
    background: #142136;
    border-radius: 9px;
    padding: 10px 18px;
}

/* Divider */
hr {
    border-color: #293B53;
}

/* Status */
.status-badge {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 20px;
    background: #164E3B;
    color: #86EFAC;
    font-size: 12px;
    font-weight: 700;
}

.footer {
    text-align: center;
    color: #64748B;
    font-size: 12px;
    padding: 25px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# IMPORT LANGGRAPH
# ==========================================

from graph import app


# ==========================================
# SESSION STATE
# ==========================================

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "latest_result" not in st.session_state:
    st.session_state.latest_result = None

if "waiting_for_approval" not in st.session_state:
    st.session_state.waiting_for_approval = False

if "user_id" not in st.session_state:
    st.session_state.user_id = "demo_user"


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def show_card(title, content, icon="📌"):

    st.markdown(
        f"""
        <div class="custom-card">
            <div class="card-title">{icon} {title}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if content:
        st.markdown(content)
    else:
        st.caption("No information available yet.")


def metric(label, value):

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## ✈️ Voyage AI")

    st.caption("Your intelligent travel assistant")

    st.divider()

    st.markdown("### ⚙️ Session Settings")

    user_id = st.text_input(
        "User ID",
        value=st.session_state.user_id
    )

    st.session_state.user_id = user_id

    st.markdown("### Session Status")

    st.success("AI Planner Ready")

    st.caption(
        f"Thread ID: {st.session_state.thread_id}"
    )

    if st.button("＋ New Travel Session"):

        st.session_state.thread_id = (
            f"{user_id}_{uuid.uuid4().hex[:8]}"
        )

        st.session_state.latest_result = None
        st.session_state.waiting_for_approval = False

        st.rerun()

    st.divider()

    st.markdown("### 🤖 AI Agents")

    agents = [
        "Supervisor Agent",
        "Flight Agent",
        "Hotel Agent",
        "Weather Agent",
        "Budget Agent",
        "Itinerary Agent"
    ]

    for agent in agents:
        st.markdown(f"🟢 {agent}")

    st.divider()

    st.caption("Powered by LangGraph + Groq + MCP")

    st.caption("Voyage AI | 2026")


# ==========================================
# HERO SECTION
# ==========================================

st.markdown("""
<div class="hero">

    <div class="hero-title">
        Explore the World with AI 🌍
    </div>

    <div class="hero-subtitle">
        Your personal AI travel assistant.
        Plan trips, discover destinations, find hotels,
        check weather and manage your travel budget.
    </div>

    <br>

    <span class="status-badge">
        ● MULTI-AGENT SYSTEM ONLINE
    </span>

</div>
""", unsafe_allow_html=True)


# ==========================================
# TRAVEL INPUT SECTION
# ==========================================

st.markdown("## 🧳 Plan Your Next Adventure")

st.caption(
    "Describe your dream trip. Our AI agents will handle the planning."
)

with st.form("travel_form"):

    query = st.text_area(
        "Where do you want to go?",
        placeholder=(
            "Example: Plan a 7-day Japan trip under ₹2 lakh. "
            "I prefer budget hotels, vegetarian food and "
            "no overnight flights."
        ),
        height=130
    )

    submitted = st.form_submit_button(
        "✨ Generate My Travel Plan",
        use_container_width=True
    )


# ==========================================
# GENERATE TRAVEL PLAN
# ==========================================

config = {
    "configurable": {
        "thread_id": st.session_state.thread_id
    }
}

if submitted:

    if not query.strip():

        st.warning("Please enter your travel requirements.")

    else:

        try:

            with st.spinner(
                "🤖 AI agents are researching and planning your trip..."
            ):

                result = app.invoke(
                    {
                        "messages": [
                            HumanMessage(content=query)
                        ],
                        "user_id": user_id,
                        "user_query": query,
                        "flight_results": "",
                        "hotel_results": "",
                        "weather_results": "",
                        "budget_results": "",
                        "itinerary": "",
                        "final_response": "",
                        "llm_calls": 0,
                    },
                    config=config,
                )

            st.session_state.latest_result = result

            st.session_state.waiting_for_approval = (
                "__interrupt__" in result
            )

            st.rerun()

        except Exception as e:

            st.error("Something went wrong while planning your trip.")

            with st.expander("View technical error"):
                st.exception(e)


# ==========================================
# DISPLAY RESULTS
# ==========================================

result = st.session_state.latest_result

if result:

    st.divider()

    st.markdown("## 📊 Your Travel Dashboard")

    # Metrics
    col1, col2, col3, col4 = st.columns(4)

    selected_agents = result.get("selected_agents", [])

    with col1:
        metric("AI Agents Selected", len(selected_agents))

    with col2:
        metric(
            "Destination",
            result.get("trip_constraints", {}).get(
                "destination", "N/A"
            )
        )

    with col3:
        metric(
            "Trip Duration",
            result.get("trip_constraints", {}).get(
                "duration", "N/A"
            )
        )

    with col4:
        metric(
            "Planning Status",
            "Ready" if result.get("itinerary") else "Draft"
        )

    st.write("")

    # Supervisor
    with st.container(border=True):

        st.markdown("### 🧠 Supervisor Agent")

        st.write(
            result.get(
                "supervisor_reasoning",
                "Travel plan created."
            )
        )

        st.markdown("**Selected AI Agents**")

        agent_cols = st.columns(
            max(1, min(len(selected_agents), 5))
        )

        for index, agent in enumerate(selected_agents):

            with agent_cols[index % len(agent_cols)]:
                st.success(agent.replace("_", " ").title())


    # Results tabs
    st.markdown("## 🌎 Travel Research")

    tab1, tab2, tab3, tab4 = st.tabs([
        "✈️ Flights",
        "🏨 Hotels",
        "🌤️ Weather",
        "💰 Budget"
    ])

    with tab1:

        show_card(
            "Flight Recommendations",
            result.get("flight_results", ""),
            "✈️"
        )

    with tab2:

        show_card(
            "Hotel Recommendations",
            result.get("hotel_results", ""),
            "🏨"
        )

    with tab3:

        show_card(
            "Weather Information",
            result.get("weather_results", ""),
            "🌤️"
        )

    with tab4:

        show_card(
            "Budget Analysis",
            result.get("budget_results", ""),
            "💰"
        )


    # ======================================
    # ITINERARY
    # ======================================

    st.divider()

    st.markdown("## 🗺️ Your Travel Itinerary")

    if "__interrupt__" in result:

        interrupt_value = result["__interrupt__"][0].value

        draft = interrupt_value.get(
            "draft_itinerary",
            result.get("itinerary", "")
        )

    else:

        draft = result.get("itinerary", "")

    with st.container(border=True):

        st.markdown("### ✨ AI Generated Travel Plan")

        if draft:
            st.markdown(draft)
        else:
            st.info("Your itinerary is being prepared.")


# ==========================================
# HUMAN APPROVAL
# ==========================================

if st.session_state.waiting_for_approval:

    st.divider()

    st.markdown("## 👤 Review Your Travel Plan")

    st.info(
        "Your AI agents have created a draft. "
        "Please review it before generating the final plan."
    )

    with st.container(border=True):

        approved = st.radio(
            "Do you approve this travel plan?",
            ["Yes, approve it", "No, I want changes"],
            horizontal=True
        )

        feedback = st.text_area(
            "Your feedback or requested changes",
            placeholder="Example: Reduce hotel cost and add more sightseeing...",
            disabled=(approved == "Yes, approve it")
        )

        if st.button(
            "🚀 Submit Review",
            type="primary",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Preparing your final travel plan..."
                ):

                    final_result = app.invoke(
                        Command(
                            resume={
                                "approved": (
                                    approved == "Yes, approve it"
                                ),
                                "feedback": feedback
                            }
                        ),
                        config=config
                    )

                st.session_state.latest_result = final_result

                st.session_state.waiting_for_approval = (
                    "__interrupt__" in final_result
                )

                st.rerun()

            except Exception as e:

                st.error("Unable to submit your review.")

                with st.expander("View technical error"):
                    st.exception(e)


# ==========================================
# FINAL TRAVEL PLAN
# ==========================================

final_result = st.session_state.latest_result

if (
    final_result
    and final_result.get("final_response")
):

    st.divider()

    st.markdown("## 🎉 Your Final Travel Plan")

    st.success("Your travel plan is ready!")

    with st.container(border=True):

        st.markdown(final_result["final_response"])

    st.download_button(
        label="⬇️ Download Travel Plan",
        data=final_result["final_response"],
        file_name="my_travel_plan.md",
        mime="text/markdown",
        use_container_width=True
    )


# ==========================================
# FOOTER
# ==========================================

st.markdown("""
<div class="footer">

    Made with ❤️ using Streamlit, LangGraph, Groq and MCP

    <br><br>

    VOYAGE AI © 2026

</div>
""", unsafe_allow_html=True)
