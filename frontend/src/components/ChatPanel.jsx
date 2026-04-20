import { useMemo, useState } from "react";
import { planTrip, refineTrip } from "../api";

function ChatPanel({
  itinerary,
  onItineraryChange,
  onTripMetaChange,
  loading,
  onLoadingChange,
  apiError,
  onApiError,
}) {
  const [destination, setDestination] = useState("");
  const [days, setDays] = useState(3);
  const [preferences, setPreferences] = useState("");
  const [travelDate, setTravelDate] = useState("");
  const [userEmail, setUserEmail] = useState("");
  const [followup, setFollowup] = useState("");
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Share your trip details to generate a personalized itinerary.",
    },
  ]);

  const canSubmitFirst = useMemo(() => {
    return destination && Number(days) > 0 && travelDate && userEmail;
  }, [destination, days, travelDate, userEmail]);

  async function handleSubmit(event) {
    event.preventDefault();
    onApiError("");

    try {
      onLoadingChange(true);

      if (!itinerary) {
        if (!canSubmitFirst) {
          throw new Error("Please fill destination, days, start date, and email.");
        }

        setMessages((prev) => [
          ...prev,
          {
            role: "user",
            text: `Plan a ${days}-day trip to ${destination}. Preferences: ${preferences || "None"}`,
          },
        ]);

        const result = await planTrip(
          destination,
          Number(days),
          preferences,
          travelDate,
          userEmail
        );
        if (result.error) {
          throw new Error(result.error);
        }

        const data = result.data || {};

        onItineraryChange(data.itinerary);
        onTripMetaChange({ travelDate, userEmail });

        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            text: "Your itinerary is ready. You can ask me to refine it.",
          },
        ]);
      } else {
        const feedback = followup.trim();
        if (!feedback) {
          throw new Error("Enter a follow-up message to refine your itinerary.");
        }

        setMessages((prev) => [...prev, { role: "user", text: feedback }]);

        const result = await refineTrip(itinerary, feedback);
        if (result.error) {
          throw new Error(result.error);
        }

        const data = result.data || {};
        onItineraryChange(data.itinerary);

        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            text: "Updated. I refined your itinerary based on your feedback.",
          },
        ]);

        setFollowup("");
      }
    } catch (err) {
      const message = err.message || "Something went wrong.";
      onApiError(message);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: `I ran into an error: ${message}`,
        },
      ]);
    } finally {
      onLoadingChange(false);
    }
  }

  function handleFollowupKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      const form = event.currentTarget.form;
      if (form) {
        form.requestSubmit();
      }
    }
  }

  return (
    <section className="chat-panel card">
      <header className="panel-header">
        <h1>Travel Planner Assistant</h1>
        <p>Generate and refine your itinerary with chat-driven planning.</p>
      </header>

      <div className="messages">
        {messages.map((message, index) => (
          <div key={`${message.role}-${index}`} className={`bubble ${message.role}`}>
            {message.text}
          </div>
        ))}
        {loading && (
          <div className="loading-row">
            <span className="spinner" aria-hidden="true" />
            <span className="pulse-text">Planning your trip...</span>
          </div>
        )}
      </div>

      <form className="chat-form" onSubmit={handleSubmit}>
        <div className="field-grid">
          <label>
            Destination
            <input
              type="text"
              value={destination}
              onChange={(event) => setDestination(event.target.value)}
              placeholder="Tokyo"
              required={!itinerary}
              disabled={!!itinerary}
            />
          </label>

          <label>
            Number of Days
            <input
              type="number"
              min="1"
              value={days}
              onChange={(event) => setDays(event.target.value)}
              required={!itinerary}
              disabled={!!itinerary}
            />
          </label>

          <label>
            Travel Start Date
            <input
              type="date"
              value={travelDate}
              onChange={(event) => setTravelDate(event.target.value)}
              required={!itinerary}
              disabled={!!itinerary}
            />
          </label>

          <label>
            User Email
            <input
              type="email"
              value={userEmail}
              onChange={(event) => setUserEmail(event.target.value)}
              placeholder="you@example.com"
              required={!itinerary}
              disabled={!!itinerary}
            />
          </label>
        </div>

        <label>
          Preferences
          <textarea
            value={preferences}
            onChange={(event) => setPreferences(event.target.value)}
            placeholder="Food, budget, pace, neighborhoods, must-see places"
            rows="3"
            disabled={!!itinerary}
          />
        </label>

        {itinerary && (
          <label>
            Follow-up Message
            <textarea
              value={followup}
              onChange={(event) => setFollowup(event.target.value)}
              onKeyDown={handleFollowupKeyDown}
              placeholder="Refine day 2 to include more local food spots"
              rows="3"
            />
          </label>
        )}

        {apiError && <p className="error-text api-error-banner">{apiError}</p>}

        <button
          type="submit"
          className="primary-btn"
          disabled={loading}
          aria-label={itinerary ? "Refine itinerary" : "Plan trip"}
        >
          {loading ? "Please wait..." : itinerary ? "Refine Itinerary" : "Plan Trip"}
        </button>
      </form>
    </section>
  );
}

export default ChatPanel;
