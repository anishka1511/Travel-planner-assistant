from datetime import datetime, timedelta
from typing import Any, Dict, List

from googleapiclient.discovery import build

from backend.auth import get_google_credentials

CALENDAR_SCOPES = ["https://www.googleapis.com/auth/calendar"]
COLOR_MAP = {"sightseeing": "7", "food": "10", "transport": "8"}


def _parse_time(time_str: str) -> datetime.time:
    candidate = (time_str or "09:00").strip()
    patterns = ["%H:%M", "%I:%M %p", "%I:%M%p"]
    for pattern in patterns:
        try:
            return datetime.strptime(candidate, pattern).time()
        except ValueError:
            continue
    return datetime.strptime("09:00", "%H:%M").time()


def create_calendar_events(itinerary: Dict[str, Any], travel_date: str) -> List[str]:
    creds = get_google_credentials(CALENDAR_SCOPES)
    service = build("calendar", "v3", credentials=creds)

    start_date = datetime.strptime(travel_date, "%Y-%m-%d").date()
    created_event_ids = []

    for day_index, day in enumerate(itinerary.get("days", [])):
        event_date = start_date + timedelta(days=day_index)
        for activity in day.get("activities", []):
            start_time = _parse_time(activity.get("time", "09:00"))
            duration = int(activity.get("duration_minutes", 60) or 60)

            start_dt = datetime.combine(event_date, start_time)
            end_dt = start_dt + timedelta(minutes=duration)

            activity_type = (activity.get("type", "") or "").lower()
            color_id = COLOR_MAP.get(activity_type)
            maps_url = activity.get("google_maps_url", "")

            event = {
                "summary": activity.get("name", "Travel Activity"),
                "location": maps_url,
                "description": activity.get("notes", ""),
                "start": {"dateTime": start_dt.isoformat(), "timeZone": "UTC"},
                "end": {"dateTime": end_dt.isoformat(), "timeZone": "UTC"},
            }

            if color_id:
                event["colorId"] = color_id

            created = service.events().insert(calendarId="primary", body=event).execute()
            created_event_ids.append(created.get("id"))

    return created_event_ids
