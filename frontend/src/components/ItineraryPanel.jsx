import { useEffect, useState } from "react";
import { addToCalendar, sendEmail } from "../api";
import DayCard from "./DayCard";

function ItineraryPanel({ itinerary, travelDate, userEmail, loading, onApiError }) {
  const [toast, setToast] = useState(null);
  const [busyAction, setBusyAction] = useState("");

  useEffect(() => {
    if (!toast) {
      return undefined;
    }

    const id = window.setTimeout(() => setToast(null), 3200);
    return () => window.clearTimeout(id);
  }, [toast]);

  async function handleCalendar() {
    if (!itinerary || !travelDate) {
      setToast({ type: "error", message: "Missing itinerary or travel date." });
      return;
    }

    try {
      setBusyAction("calendar");
      const result = await addToCalendar(itinerary, travelDate);
      if (result.error) {
        throw new Error(result.error);
      }

      const data = result.data || {};
      setToast({
        type: "success",
        message: data.message || "Events added to Google Calendar",
      });
    } catch (err) {
      onApiError(err.message || "Could not add events to calendar.");
      setToast({
        type: "error",
        message: err.message || "Could not add events to calendar.",
      });
    } finally {
      setBusyAction("");
    }
  }

  async function handleEmail() {
    if (!itinerary || !userEmail) {
      setToast({ type: "error", message: "Missing itinerary or user email." });
      return;
    }

    try {
      setBusyAction("email");
      const result = await sendEmail(itinerary, userEmail);
      if (result.error) {
        throw new Error(result.error);
      }

      const data = result.data || {};
      setToast({
        type: "success",
        message: data.message || `Itinerary sent to ${userEmail}`,
      });
    } catch (err) {
      onApiError(err.message || "Could not send itinerary email.");
      setToast({
        type: "error",
        message: err.message || "Could not send itinerary email.",
      });
    } finally {
      setBusyAction("");
    }
  }

  return (
    <section className="itinerary-panel card">
      <div className="panel-toolbar">
        <h2>Itinerary</h2>
        <div className="toolbar-actions">
          <button
            type="button"
            className="secondary-btn"
            onClick={handleCalendar}
            disabled={!itinerary || busyAction === "calendar"}
            aria-label="Add itinerary to Google Calendar"
          >
            {busyAction === "calendar" ? "Adding..." : "Add to Google Calendar"}
          </button>

          <button
            type="button"
            className="primary-btn"
            onClick={handleEmail}
            disabled={!itinerary || busyAction === "email"}
            aria-label="Send itinerary to Gmail"
          >
            {busyAction === "email" ? "Sending..." : "Send to Gmail"}
          </button>
        </div>
      </div>

      {toast && (
        <div className={`toast ${toast.type === "success" ? "toast-success" : "toast-error"}`}>
          {toast.message}
        </div>
      )}

      {loading ? (
        <div className="skeleton-list" aria-hidden="true">
          {[1, 2, 3].map((item) => (
            <div key={item} className="skeleton-card">
              <div className="skeleton-line skeleton-line-title" />
              <div className="skeleton-line" />
              <div className="skeleton-line" />
              <div className="skeleton-line skeleton-line-short" />
            </div>
          ))}
        </div>
      ) : !itinerary ? (
        <div className="empty-state">
          <p>Your itinerary will appear here after you generate your first plan.</p>
        </div>
      ) : (
        <div className="day-list">
          {itinerary.days?.map((day) => (
            <DayCard key={day.day} day={day} />
          ))}
        </div>
      )}
    </section>
  );
}

export default ItineraryPanel;
