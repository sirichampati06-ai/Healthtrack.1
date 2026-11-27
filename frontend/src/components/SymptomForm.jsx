
import { useState } from "react";

export default function SymptomForm({ onSubmit, saving }) {
  const [description, setDescription] = useState("");
  const [severity, setSeverity] = useState(5);

  async function handleSubmit(event) {
    event.preventDefault();

    const success = await onSubmit({
      description: description.trim(),
      severity,
    });

    if (success) {
      setDescription("");
      setSeverity(5);
    }
  }

  return (
    <section className="panel">
      <h2>Log a new symptom</h2>
      <p className="muted">
        Record how you are feeling today.
      </p>

      <form onSubmit={handleSubmit}>
        <label htmlFor="description">
          Symptom description
        </label>

        <textarea
          id="description"
          placeholder="e.g. Headache and mild fever"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          maxLength={500}
          required
        />

        <label htmlFor="severity">
          Severity: {severity}/10
        </label>

        <input
          id="severity"
          type="range"
          min="1"
          max="10"
          step="1"
          value={severity}
          onChange={(e) => setSeverity(Number(e.target.value))}
        />

        <div className="range-labels">
          <span>Mild</span>
          <span>Severe</span>
        </div>

        <button
          type="submit"
          disabled={saving || !description.trim()}
        >
          {saving ? "Saving..." : "+ Save symptom"}
        </button>
      </form>
    </section>
  );
}
