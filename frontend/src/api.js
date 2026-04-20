const BASE_URL = "";

async function request(path, body) {
  try {
    const response = await fetch(`${BASE_URL}${path}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(body),
    });

    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      return { data: null, error: data.detail || data.message || "Request failed" };
    }
    return { data, error: null };
  } catch (error) {
    return { data: null, error: error.message || "Network request failed" };
  }
}

export function planTrip(destination, days, preferences, travel_date, user_email) {
  return request("/plan", { destination, days, preferences, travel_date, user_email });
}

export function refineTrip(itinerary, feedback) {
  return request("/refine", { itinerary, feedback });
}

export function addToCalendar(itinerary, travel_date) {
  return request("/add-to-calendar", { itinerary, travel_date });
}

export function sendEmail(itinerary, user_email) {
  return request("/send-email", { itinerary, user_email });
}
