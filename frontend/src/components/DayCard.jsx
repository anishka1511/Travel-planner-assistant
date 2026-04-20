import ActivityItem from "./ActivityItem";

function DayCard({ day }) {
  return (
    <article className="day-card">
      <header className="day-header">
        <h3>Day {day.day}</h3>
        <p>{day.theme}</p>
      </header>

      <div className="activity-list">
        {day.activities?.map((activity, index) => (
          <ActivityItem key={`${activity.name}-${index}`} activity={activity} />
        ))}
      </div>
    </article>
  );
}

export default DayCard;
