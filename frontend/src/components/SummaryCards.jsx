
import { Activity, ClipboardList, HeartPulse } from "lucide-react";

export default function SummaryCards({ logs }) {
  const average = logs.length
    ? (
        logs.reduce((sum, log) => sum + log.severity, 0)
        / logs.length
      ).toFixed(1)
    : "—";

  const latest = logs.length
    ? `${logs[logs.length - 1].severity}/10`
    : "—";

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
