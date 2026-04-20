function ActivityItem({ activity }) {
  const activityType = activity.type || "other";

  return (
    <div className="activity-item">
      <div className="activity-top-row">
        <span className="activity-time">{activity.time || "--:--"}</span>
        <span className={`type-badge type-${activityType.toLowerCase()}`}>{activityType}</span>
      </div>

      <div className="activity-main-line">
        <strong>{activity.name}</strong>
        <span className="activity-duration">{activity.duration_minutes || 0} min</span>
      </div>

      <p className="activity-notes">{activity.notes}</p>

      {activity.leaflet_embed_url && (
        <div className="activity-map-wrap">
          <iframe
            title={`Map for ${activity.name}`}
            src={activity.leaflet_embed_url}
            className="activity-map-frame"
            loading="lazy"
            referrerPolicy="no-referrer-when-downgrade"
          />
        </div>
      )}

      <div className="activity-meta-row">
        {activity.google_maps_url && (
          <a
            href={activity.google_maps_url}
            target="_blank"
            rel="noopener noreferrer"
            className="maps-link"
          >
            📍 View on Maps
          </a>
        )}

        {activity.verified === false && <span className="warn-badge">⚠️ Unverified</span>}
      </div>
    </div>
  );
}

export default ActivityItem;
