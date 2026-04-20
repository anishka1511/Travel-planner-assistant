# Travel Planner Assistant

## Project Overview
Travel Planner Assistant is a hackathon submission that helps users generate, refine, and operationalize trip plans from a conversational interface. Users can create day-by-day itineraries, enrich activities with map data, add plans to Google Calendar, and send polished itinerary emails through Gmail.

## Vertical Chosen and Why
**Vertical: Travel and Productivity Automation**

This vertical was chosen because itinerary planning is a high-friction workflow that combines discovery, scheduling, and communication. By joining AI planning with Google ecosystem integrations, the app turns a multi-step manual process into a single guided experience.

## Architecture

User
  |
  v
React Vite Frontend (Chat + Itinerary UI)
  |
  v
FastAPI Backend
  |\
  | \--> Gemini 1.5 Flash (itinerary generation/refinement)
  | \--> Google Maps API (places enrichment + travel times)
  | \--> Google Calendar API (event creation)
  | \--> Gmail API (itinerary email sending)
  v
JSON responses back to frontend

## Google Services Used
- **Gemini 1.5 Flash**: Generates and refines structured itinerary JSON from user prompts.
- **Google Maps Places + Directions**: Enriches each activity with place metadata and calculates travel time to the next stop.
- **Google Calendar API**: Creates calendar events across itinerary days using activity time and duration.
- **Gmail API**: Sends styled itinerary emails with day cards and map links.

## Local Setup
1. Clone the repository.
2. Create backend environment variables in `backend/.env`:
   - `GEMINI_API_KEY=...`
   - `GOOGLE_MAPS_API_KEY=...`
   - `GOOGLE_CREDENTIALS_JSON={...}`
   - `GOOGLE_TOKEN_JSON={...}`
3. Generate OAuth token JSON locally with `generate_token.py` and set it in `GOOGLE_TOKEN_JSON`.
4. Run backend:
   - `pip install -r backend/requirements.txt`
   - `uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000`
5. Create frontend environment variables in `frontend/.env`:
   - `VITE_API_URL=http://localhost:8000`
6. Run frontend:
   - `cd frontend`
   - `npm install`
   - `npm run dev`

## Render Deployment
1. Push this repository to GitHub.
2. In Render, create a Blueprint deploy from repo root (uses `render.yaml`).
3. For backend service (`travel-planner-backend`), set real values for:
   - `GEMINI_API_KEY`
   - `GOOGLE_MAPS_API_KEY`
   - `GOOGLE_TOKEN_JSON`
   - `GOOGLE_CREDENTIALS_JSON`
4. For frontend service (`travel-planner-frontend`), set:
   - `VITE_API_URL` to backend Render URL.
5. Redeploy both services after env var updates.
6. Verify backend health at `/health` and test plan/refine/calendar/email flows from frontend.

## Assumptions Made
- OAuth credentials and token are provided via Render environment variables.
- Render service URLs follow standard `https://<service-name>.onrender.com` format.
- The frontend and backend are deployed from the same repository.
- CORS is currently permissive for hackathon speed and should be tightened for production.

## Deploying to Render — Step by Step
- Run `generate_token.py` locally and copy the printed `GOOGLE_TOKEN_JSON` value.
- Create backend web service on Render and set `GEMINI_API_KEY`, `GOOGLE_MAPS_API_KEY`, `GOOGLE_TOKEN_JSON`, `GOOGLE_CREDENTIALS_JSON`.
- Create frontend static site on Render and set `VITE_API_URL` to backend service URL.
- Deploy both services and verify `GET /health` before testing plan/refine/calendar/email endpoints.
