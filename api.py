
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from langgraph.types import Command

from graph import app as travel_graph


api = FastAPI(
    title="Voyage AI API",
    version="1.0.0",
    description="AI-powered multi-agent travel planner",
)

api.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TravelRequest(BaseModel):
    user_id: str = "demo_user"
    query: str = Field(min_length=5, max_length=3000)


class ApprovalRequest(BaseModel):
    thread_id: str
    approved: bool
    feedback: str = ""


def get_config(thread_id: str):
    return {
        "configurable": {
            "thread_id": thread_id
        }
    }


def format_result(result, thread_id):
    interrupts = result.get("__interrupt__", [])

    approval_data = None

    if interrupts:
        approval_data = interrupts[0].value

    return {
        "thread_id": thread_id,
        "status": "approval_required" if approval_data else "completed",
        "approval": approval_data,
        "data": {
            "selected_agents": result.get("selected_agents", []),
            "trip_constraints": result.get("trip_constraints", {}),
            "supervisor_reasoning": result.get("supervisor_reasoning", ""),
            "flight_results": result.get("flight_results", ""),
            "hotel_results": result.get("hotel_results", ""),
            "weather_results": result.get("weather_results", ""),
            "budget_results": result.get("budget_results", ""),
            "itinerary": result.get("itinerary", ""),
            "final_response": result.get("final_response", ""),
        },
    }


@api.get("/")
def home():
    return {
        "message": "Welcome to Voyage AI API",
        "status": "running",
    }


@api.get("/health")
def health():
    return {"status": "healthy"}


@api.post("/api/plan")
def create_travel_plan(request: TravelRequest):

    thread_id = str(uuid.uuid4())

    initial_state = {
        "messages": [],
        "user_id": request.user_id,
        "user_query": request.query,
        "flight_results": "",
        "hotel_results": "",
        "weather_results": "",
        "budget_results": "",
        "itinerary": "",
        "final_response": "",
        "llm_calls": 0,
    }

    try:
        result = travel_graph.invoke(
            initial_state,
            config=get_config(thread_id),
        )

        return format_result(result, thread_id)

    except Exception as exc:
        print(f"Travel planning error: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=500,
            detail="Travel planning failed. Please try again.",
        )


@api.post("/api/approve")
def approve_travel_plan(request: ApprovalRequest):

    try:
        result = travel_graph.invoke(
            Command(
                resume={
                    "approved": request.approved,
                    "feedback": request.feedback,
                }
            ),
            config=get_config(request.thread_id),
        )

        return format_result(result, request.thread_id)

    except Exception as exc:
        print(f"Approval error: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=500,
            detail="Could not process your travel plan review.",
        )
