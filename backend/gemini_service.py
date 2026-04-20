import json
import os
import re
from typing import Any, Dict

import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv()
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-1.5-flash"


def _extract_json(text: str) -> Dict[str, Any]:
    text = re.sub(r"```json|```", "", text).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", text)
        if not match:
            raise ValueError("Gemini response did not contain valid JSON.")
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            raise ValueError("Gemini returned malformed JSON.") from exc


def _generate(prompt: str) -> Dict[str, Any]:
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Missing GEMINI_API_KEY in environment.")

    model = genai.GenerativeModel(MODEL_NAME)
    prompts = [
        prompt,
        f"{prompt}\n\nReturn ONLY raw JSON, no markdown, no explanation",
    ]

    last_error: Exception | None = None
    for attempt_prompt in prompts:
        response = model.generate_content(attempt_prompt)

        if not response or not getattr(response, "text", ""):
            last_error = ValueError("Gemini returned an empty response.")
            continue

        try:
            return _extract_json(response.text)
        except ValueError as exc:
            last_error = exc

    raise HTTPException(
        status_code=500,
        detail="Gemini returned malformed JSON after retry. Please try again.",
    ) from last_error


def generate_itinerary(destination: str, days: int, preferences: str) -> Dict[str, Any]:
    prompt = f"""
You are a travel planning assistant.
Create a {days}-day itinerary for destination: {destination}.
User preferences: {preferences}.

Return ONLY valid JSON with this exact schema:
{{
  "destination": "string",
  "days": [
    {{
      "day": 1,
      "theme": "string",
      "activities": [
        {{
          "time": "HH:MM",
          "name": "string",
          "type": "sightseeing|food|transport|other",
          "duration_minutes": 60,
          "notes": "string"
        }}
      ]
    }}
  ]
}}

Do not include markdown. Do not include explanations. Output JSON only.
""".strip()

    return _generate(prompt)


def refine_itinerary(itinerary: Dict[str, Any], feedback: str) -> Dict[str, Any]:
    itinerary_json = json.dumps(itinerary, ensure_ascii=True)

    prompt = f"""
You are a travel planning assistant refining an existing itinerary.
Here is the current itinerary JSON:
{itinerary_json}

User feedback:
{feedback}

Return ONLY valid JSON using the same schema and fields:
{{
  "destination": "string",
  "days": [
    {{
      "day": 1,
      "theme": "string",
      "activities": [
        {{
          "time": "HH:MM",
          "name": "string",
          "type": "sightseeing|food|transport|other",
          "duration_minutes": 60,
          "notes": "string"
        }}
      ]
    }}
  ]
}}

Do not include markdown. Do not include explanations. Output JSON only.
""".strip()

    return _generate(prompt)
