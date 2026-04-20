import os
from typing import Any, Dict, List

import googlemaps
from dotenv import load_dotenv

load_dotenv()
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
_gmaps = googlemaps.Client(key=GOOGLE_MAPS_API_KEY) if GOOGLE_MAPS_API_KEY else None


def _mock_map_payload(name: str) -> Dict[str, Any]:
    """Generate deterministic demo coordinates and OpenStreetMap links."""
    label = (name or "activity").strip() or "activity"
    seed = sum((idx + 1) * ord(ch) for idx, ch in enumerate(label.lower()))
    lat = round(-60 + (seed % 12000) / 100, 5)
    lng = round(-170 + (seed % 34000) / 100, 5)
    delta = 0.03
    bbox = f"{lng-delta},{lat-delta},{lng+delta},{lat+delta}"

    return {
        "lat": lat,
        "lng": lng,
        "google_maps_url": f"https://www.openstreetmap.org/?mlat={lat}&mlon={lng}#map=14/{lat}/{lng}",
        "leaflet_embed_url": f"https://www.openstreetmap.org/export/embed.html?bbox={bbox}&layer=mapnik&marker={lat},{lng}",
        "verified": False,
    }


def enrich_with_maps(activities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Attach Places metadata for each activity by name search."""
    def mark_unverified(activity: Dict[str, Any]) -> Dict[str, Any]:
        activity.update(_mock_map_payload(activity.get("name", "activity")))
        return activity

    if not _gmaps:
        for activity in activities:
            mark_unverified(activity)
        return activities

    for activity in activities:
        query = activity.get("name", "")
        try:
            result = _gmaps.places(query=query)
            candidates = result.get("results", [])
            if candidates:
                place = candidates[0]
                location = place.get("geometry", {}).get("location", {})
                place_id = place.get("place_id")
                activity.update(
                    {
                        "place_id": place_id,
                        "lat": location.get("lat"),
                        "lng": location.get("lng"),
                        "rating": place.get("rating"),
                        "google_maps_url": f"https://www.google.com/maps/place/?q=place_id:{place_id}" if place_id else None,
                        "leaflet_embed_url": None,
                        "verified": True,
                    }
                )
            else:
                mark_unverified(activity)
        except Exception:
            mark_unverified(activity)
    return activities


def get_travel_times(activities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Compute travel time to next activity in minutes using Directions API."""
    if not activities:
        return activities

    for i in range(len(activities) - 1):
        current = activities[i]
        nxt = activities[i + 1]
        current["travel_time_to_next"] = None

        if not _gmaps:
            continue

        # Skip segment travel-time calculation if either stop is unverified.
        if current.get("verified") is False or nxt.get("verified") is False:
            continue

        origin = None
        destination = None

        if current.get("lat") is not None and current.get("lng") is not None:
            origin = (current["lat"], current["lng"])

        if nxt.get("lat") is not None and nxt.get("lng") is not None:
            destination = (nxt["lat"], nxt["lng"])

        if not origin or not destination:
            continue

        try:
            directions = _gmaps.directions(origin=origin, destination=destination, mode="transit")
            if directions:
                leg = directions[0].get("legs", [{}])[0]
                seconds = leg.get("duration", {}).get("value")
                if seconds is not None:
                    current["travel_time_to_next"] = round(seconds / 60)
        except Exception:
            current["travel_time_to_next"] = None

    activities[-1]["travel_time_to_next"] = None
    return activities
