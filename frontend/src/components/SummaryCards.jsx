import { Activity, CalendarDays, ClipboardList, HeartPulse } from "lucide-react";

export default function SummaryCards({ logs }) {
  const average = logs.length
    ? (
        logs.reduce((sum, log) => sum + log.severity, 0) / logs.length
      ).toFixed(1)
    : "—";

  const latest = logs.length
    ? `${logs[logs.length - 1].severity}/10`
    : "—";

  const trackedDays = new Set(
    logs.map((log) => String(log.timestamp).slice(0, 10))
  ).size;

  const cards = [
    {
      label: "Total symptom logs",
      value: logs.length,
      Icon: ClipboardList,
    },
    {
      label: "Average severity (all logs)",
      value: average,
      Icon: Activity,
    },
    {
      label: "Latest severity",
      value: latest,
      Icon: HeartPulse,
    },
    {
      label: "Tracked days (all logs)",
      value: trackedDays,
      Icon: CalendarDays,
    },
  ];

  return (
    <div className="summary-grid">
      {cards.map(({ label, value, Icon }) => (
        <article className="panel summary" key={label}>
          <Icon size={24} color="#0d9488" />
          <p>{label}</p>
          <strong>{value}</strong>
        </article>
      ))}
    </div>
  );
}
