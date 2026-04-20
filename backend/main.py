import re
import os
from copy import deepcopy
from typing import Any, Dict, List

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from pydantic import validator

from dotenv import load_dotenv

from backend.calendar_service import create_calendar_events
from backend.gemini_service import generate_itinerary, refine_itinerary
from backend.gmail_service import send_itinerary_email
from backend.maps_service import enrich_with_maps, get_travel_times

load_dotenv()
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

app = FastAPI(title="Travel Planner Assistant Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

ITINERARY_CACHE: Dict[str, Dict[str, Any]] = {}
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _cache_key(destination: str, days: int, preferences: str) -> str:
    return f"{destination.strip().lower()}::{days}::{preferences.strip().lower()}"


class PlanRequest(BaseModel):
    destination: str = Field(min_length=1)
    days: int = Field(ge=1, le=14)
    preferences: str = ""
    travel_date: str
    user_email: str

    @validator("destination")
    def validate_destination(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("destination must be a non-empty string")
        return cleaned

    @validator("user_email")
    def validate_user_email(cls, value: str) -> str:
        cleaned = value.strip()
        if not EMAIL_PATTERN.match(cleaned):
            raise ValueError("user_email must be a valid email format")
        return cleaned


class RefineRequest(BaseModel):
    itinerary: Dict[str, Any]
    feedback: str = Field(min_length=1)


class SendEmailRequest(BaseModel):
    itinerary: Dict[str, Any]
    user_email: str

    @validator("user_email")
    def validate_user_email(cls, value: str) -> str:
        cleaned = value.strip()
        if not EMAIL_PATTERN.match(cleaned):
            raise ValueError("user_email must be a valid email format")
        return cleaned


class AddToCalendarRequest(BaseModel):
    itinerary: Dict[str, Any]
    travel_date: str


@app.post("/plan")
def plan_trip(payload: PlanRequest) -> Dict[str, Any]:
    try:
        key = _cache_key(payload.destination, payload.days, payload.preferences)
        if key in ITINERARY_CACHE:
            return {"itinerary": deepcopy(ITINERARY_CACHE[key])}

        itinerary = generate_itinerary(
            destination=payload.destination,
            days=payload.days,
            preferences=payload.preferences,
        )

        for day in itinerary.get("days", []):
            activities: List[Dict[str, Any]] = day.get("activities", [])
            enriched_activities = enrich_with_maps(activities)
            day["activities"] = get_travel_times(enriched_activities)

        ITINERARY_CACHE[key] = deepcopy(itinerary)

        return {"itinerary": itinerary}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to generate itinerary: {exc}") from exc


@app.post("/refine")
def refine_trip(payload: RefineRequest) -> Dict[str, Any]:
    try:
        updated = refine_itinerary(payload.itinerary, payload.feedback)
        for day in updated.get("days", []):
            activities: List[Dict[str, Any]] = day.get("activities", [])
            enriched_activities = enrich_with_maps(activities)
            day["activities"] = get_travel_times(enriched_activities)
        return {"itinerary": updated}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to refine itinerary: {exc}") from exc


@app.post("/send-email")
def email_itinerary(payload: SendEmailRequest) -> Dict[str, Any]:
    try:
        send_itinerary_email(payload.user_email, payload.itinerary)
        return {"success": True, "message": f"Itinerary sent to {payload.user_email}"}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to send email: {exc}") from exc


@app.post("/add-to-calendar")
def add_to_calendar(payload: AddToCalendarRequest) -> Dict[str, Any]:
    try:
        create_calendar_events(payload.itinerary, payload.travel_date)
        return {"success": True, "message": "Events added to Google Calendar"}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to add events to calendar: {exc}") from exc


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")

app.mount("/assets", StaticFiles(directory=os.path.join(STATIC_DIR, "assets")), name="assets")


@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    index = os.path.join(STATIC_DIR, "index.html")
    return FileResponse(index)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
