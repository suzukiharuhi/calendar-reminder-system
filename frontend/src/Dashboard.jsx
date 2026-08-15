import { useEffect, useState } from "react";

const API = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
const req = (path, options = {}) =>
  fetch(`${API}${path}`, { credentials: "include", ...options });

const PERIODS = [
  { key: "today", label: "今日" },
  { key: "week", label: "今週" },
  { key: "month", label: "今月" },
];

const WEEKDAYS = ["日", "月", "火", "水", "木", "金", "土"];

function formatDateTime(value, allDay) {
  if (!value) return "";
  const d = new Date(value);
  const md = `${d.getMonth() + 1}/${d.getDate()}(${WEEKDAYS[d.getDay()]})`;
  if (allDay) return md;
  const hh = String(d.getHours()).padStart(2, "0");
  const mm = String(d.getMinutes()).padStart(2, "0");
  return `${md} ${hh}:${mm}`;
}

function EventList({ events, calendars, emptyText }) {
  if (events.length === 0) return <p style={{ color: "#888" }}>{emptyText}</p>;
  const nameOf = (id) => calendars.find((c) => c.calendar_id === id)?.display_name || id;
  return (
    <ul style={{ paddingLeft: 20 }}>
      {events.map((e) => (
        <li key={e.id} style={{ marginBottom: 4 }}>
          {formatDateTime(e.start, e.all_day)}　{e.title}
          <span style={{ color: "#999", fontSize: 12 }}> ({nameOf(e.calendar_id)})</span>
        </li>
      ))}
    </ul>
  );
}

export default function Dashboard() {
  const [events, setEvents] = useState(null);
  const [calendars, setCalendars] = useState([]);
  const [period, setPeriod] = useState("week");
  const [calendarFilter, setCalendarFilter] = useState("all");

  useEffect(() => {
    req("/api/calendars").then((r) => r.json()).then(setCalendars);
  }, []);

  useEffect(() => {
    setEvents(null);
    req(`/api/events?period=${period}`).then((r) => r.json()).then(setEvents);
  }, [period]);

  if (events === null) return <p>読み込み中...</p>;

  const visible = calendarFilter === "all"
    ? events
    : events.filter((e) => e.calendar_id === calendarFilter);

  const related = visible.filter((e) => e.is_related);
  const others = visible.filter((e) => !e.is_related);

  return (
    <div style={{ maxWidth: 640, margin: "0 auto", textAlign: "left" }}>
      <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 16 }}>
        {PERIODS.map((p) => (
          <button
            key={p.key}
            onClick={() => setPeriod(p.key)}
            style={{
              fontWeight: period === p.key ? "bold" : "normal",
              textDecoration: period === p.key ? "underline" : "none",
            }}
          >
            {p.label}
          </button>
        ))}
        <select
          value={calendarFilter}
          onChange={(e) => setCalendarFilter(e.target.value)}
          style={{ marginLeft: "auto" }}
        >
          <option value="all">すべてのカレンダー</option>
          {calendars.filter((c) => c.is_active).map((c) => (
            <option key={c.calendar_id} value={c.calendar_id}>{c.display_name}</option>
          ))}
        </select>
      </div>

      <section style={{ marginBottom: 24 }}>
        <h2 style={{ fontSize: 18, borderBottom: "2px solid #333", paddingBottom: 4 }}>
          ■ 自分に関係のある予定
        </h2>
        <EventList events={related} calendars={calendars} emptyText="該当する予定はありません" />
      </section>

      <section>
        <h2 style={{ fontSize: 18, borderBottom: "2px solid #ccc", paddingBottom: 4, color: "#666" }}>
          ■ その他の予定
        </h2>
        <EventList events={others} calendars={calendars} emptyText="該当する予定はありません" />
      </section>
    </div>
  );
}