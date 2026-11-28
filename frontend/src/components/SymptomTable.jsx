function getSeverityInfo(severity) {
  if (severity >= 7) return { label: "High", className: "high" };
  if (severity >= 4) return { label: "Moderate", className: "medium" };
  return { label: "Low", className: "low" };
}

export default function SymptomTable({ logs }) {
  return (
    <section className="panel">
      <h2>Symptom history</h2>
      <p className="muted">
        Your records, from oldest to newest.
      </p>

      {logs.length === 0 ? (
        <p className="empty">
          No symptoms recorded yet.
        </p>
      ) : (
        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>Date and time</th>
                <th>Symptom</th>
                <th>Severity</th>
                <th>Category</th>
              </tr>
            </thead>

            <tbody>
              {logs.map((log) => {
                const { label, className } = getSeverityInfo(log.severity);
                return (
                  <tr key={log.id}>
                    <td>
                      {new Date(log.timestamp).toLocaleString()}
                    </td>
                    <td>{log.description}</td>
                    <td>{log.severity}/10</td>
                    <td>
                      <span className={`severity ${className}`}>
                        {label}
                      </span>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
