import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";

export default function SeverityChart({ trends }) {
  return (
    <section className="panel">
      <h2>Severity trends</h2>
      <p className="muted">
        Daily average severity over the last 30 days (UTC).
      </p>

      {trends.length === 0 ? (
        <p className="empty">
          Log symptoms to see your severity trends.
        </p>
      ) : (
        <ResponsiveContainer width="100%" height={280}>
          <LineChart
            data={trends}
            margin={{ top: 10, right: 16, left: 4, bottom: 20 }}
          >
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis
              dataKey="date"
              fontSize={11}
              label={{
                value: "Date (UTC)",
                position: "insideBottom",
                offset: -12,
                fontSize: 12,
                fill: "#64748b",
              }}
            />
            <YAxis
              domain={[0, 10]}
              ticks={[0, 2, 4, 6, 8, 10]}
              label={{
                value: "Avg Severity",
                angle: -90,
                position: "insideLeft",
                fontSize: 12,
                fill: "#64748b",
              }}
            />
            <Tooltip
              formatter={(value, name) => [`${value}/10`, name]}
              labelFormatter={(label) => `Date (UTC): ${label}`}
            />
            <Line
              type="linear"
              dataKey="average_severity"
              name="Average severity"
              stroke="#0d9488"
              strokeWidth={3}
              dot={{ r: 4 }}
            />
          </LineChart>
        </ResponsiveContainer>
      )}
    </section>
  );
}
