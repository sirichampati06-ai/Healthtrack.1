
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
              </tr>
            </thead>

            <tbody>
              {logs.map((log) => (
                <tr key={log.id}>
                  <td>
                    {new Date(log.timestamp).toLocaleString()}
                  </td>
                  <td>{log.description}</td>
                  <td>
                    <span className={
                      `severity ${
                        log.severity >= 7
                          ? "high"
                          : log.severity >= 4
                          ? "medium"
                          : "low"
                      }`
                    }>
                      {log.severity}/10
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
