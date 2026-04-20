import { useState } from "react";
import ChatPanel from "./components/ChatPanel";
import ItineraryPanel from "./components/ItineraryPanel";

function App() {
  const [itinerary, setItinerary] = useState(null);
  const [loadingItinerary, setLoadingItinerary] = useState(false);
  const [apiError, setApiError] = useState("");
  const [tripMeta, setTripMeta] = useState({
    travelDate: "",
    userEmail: "",
  });

  return (
    <div className="app-shell">
      <aside className="left-panel">
        <ChatPanel
          itinerary={itinerary}
          onItineraryChange={setItinerary}
          onTripMetaChange={setTripMeta}
          loading={loadingItinerary}
          onLoadingChange={setLoadingItinerary}
          apiError={apiError}
          onApiError={setApiError}
        />
      </aside>

      <main className="right-panel">
        <ItineraryPanel
          itinerary={itinerary}
          travelDate={tripMeta.travelDate}
          userEmail={tripMeta.userEmail}
          loading={loadingItinerary}
          onApiError={setApiError}
        />
      </main>
    </div>
  );
}

export default App;
