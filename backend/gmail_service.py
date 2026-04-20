import base64
from email.mime.text import MIMEText
from typing import Any, Dict

from googleapiclient.discovery import build

from backend.auth import get_google_credentials

GMAIL_SCOPES = ["https://www.googleapis.com/auth/gmail.send"]


def _build_html(itinerary: Dict[str, Any]) -> str:
    destination = itinerary.get("destination", "Your Trip")
    day_cards = []

    for day in itinerary.get("days", []):
        activity_rows = []
        for activity in day.get("activities", []):
            maps_url = activity.get("google_maps_url")
            maps_link = (
                f'<a href="{maps_url}" style="color:#0066cc;text-decoration:none;font-weight:600;">Open in Maps</a>'
                if maps_url
                else ""
            )
            activity_rows.append(
                f"""
                <div style=\"padding:12px;border-top:1px solid #ececec;\">
                  <div style=\"font-size:14px;color:#4a4a4a;\">{activity.get('time', '')} • {activity.get('duration_minutes', 60)} mins</div>
                  <div style=\"font-size:16px;font-weight:700;color:#1f2937;margin-top:4px;\">{activity.get('name', '')}</div>
                  <div style=\"font-size:14px;color:#374151;margin-top:6px;line-height:1.5;\">{activity.get('notes', '')}</div>
                  <div style=\"margin-top:8px;\">{maps_link}</div>
                </div>
                """
            )

        day_cards.append(
            f"""
            <div style=\"background:#ffffff;border:1px solid #dbe2ea;border-radius:14px;margin:16px 0;overflow:hidden;\">
              <div style=\"padding:14px 16px;background:linear-gradient(90deg,#0f766e,#0ea5e9);color:#ffffff;\">
                <div style=\"font-size:18px;font-weight:800;\">Day {day.get('day', '')}</div>
                <div style=\"font-size:14px;opacity:0.95;\">{day.get('theme', '')}</div>
              </div>
              {''.join(activity_rows)}
            </div>
            """
        )

    return f"""
    <html>
      <body style=\"margin:0;padding:24px;background:#f3f7fb;font-family:Segoe UI,Arial,sans-serif;\">
        <div style=\"max-width:720px;margin:0 auto;\">
          <h1 style=\"margin:0 0 10px 0;color:#0f172a;\">Your Travel Plan: {destination}</h1>
          <p style=\"margin:0 0 20px 0;color:#334155;\">Here is your day-by-day itinerary.</p>
          {''.join(day_cards)}
        </div>
      </body>
    </html>
    """


def send_itinerary_email(to_email: str, itinerary: Dict[str, Any]) -> str:
    creds = get_google_credentials(GMAIL_SCOPES)
    service = build("gmail", "v1", credentials=creds)

    html_body = _build_html(itinerary)
    message = MIMEText(html_body, "html")
    message["to"] = to_email
    message["subject"] = f"Your {itinerary.get('destination', 'Trip')} Itinerary"

    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
    sent = service.users().messages().send(userId="me", body={"raw": encoded_message}).execute()
    return sent.get("id")
