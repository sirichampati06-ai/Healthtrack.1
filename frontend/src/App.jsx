
import { useEffect, useState } from "react";
import { HeartPulse } from "lucide-react";

import {
  createSymptom,
  getPatientSymptoms,
  getSeverityTrends,
} from "./api";

import SymptomForm from "./components/SymptomForm";
import SymptomTable from "./components/SymptomTable";
import SeverityChart from "./components/SeverityChart";
import SummaryCards from "./components/SummaryCards";

import "./App.css";

export default function App() {
  const [patientInput, setPatientInput] = useState("PAT001");
  const [patientId, setPatientId] = useState("PAT001");

  const [logs, setLogs] = useState([]);
  const [trends, setTrends] = useState([]);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [refresh, setRefresh] = useState(0);

  useEffect(() => {
    let active = true;

    async function loadData() {
      setLoading(true);
      setError("");

      try {
        const [history, trendData] = await Promise.all([
          getPatientSymptoms(patientId),
          getSeverityTrends(patientId),
        ]);

        if (active) {
          setLogs(history);
          setTrends(trendData);
        }
      } catch (err) {
        if (active) setError(err.message);
      } finally {
        if (active) setLoading(false);
      }
    }

    loadData();

    return () => {
      active = false;
    };
  }, [patientId, refresh]);

  function changePatient(event) {
    event.preventDefault();

    const id = patientInput.trim();

    if (!/^[A-Za-z0-9_-]{1,50}$/.test(id)) {
      setError("Please enter a valid patient ID.");
      return;
    }

    setSuccess("");
    setError("");

    if (id !== patientId) {
      setLoading(true);
      setLogs([]);
      setTrends([]);
      setPatientId(id);
    } else {
      setRefresh((value) => value + 1);
    }
  }

  async function handleSubmit(symptom) {
    setError("");
    setSuccess("");
    setSaving(true);

    try {
      await createSymptom({
        patient_id: patientId,
        ...symptom,
      });

      setSuccess("Symptom saved successfully.");
      setRefresh((value) => value + 1);
      return true;
    } catch (err) {
      setError(err.message);
      return false;
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <header>
        <div className="brand">
          <HeartPulse size={30} />
          <div>
            <strong>HealthTrack</strong>
            <small>Personal symptom tracker</small>
          </div>
        </div>
      </header>

      <main>
        <div className="intro">
          <h1>Patient dashboard</h1>
          <p className="muted">
            Track your symptoms and understand your health trends.
          </p>
        </div>

        <form
          className="patient-selector panel"
          onSubmit={changePatient}
        >
          <div>
            <label htmlFor="patient">Patient ID</label>
            <input
              id="patient"
              value={patientInput}
              onChange={(e) => setPatientInput(e.target.value)}
              maxLength={50}
              disabled={saving || loading}
              required
            />
          </div>

          <button disabled={saving || loading}>
            Load patient
          </button>
        </form>

        <p className="muted">
          Viewing patient: <strong>{patientId}</strong>
        </p>

        {error && (
          <div className="alert error" role="alert">
            {error}
          </div>
        )}

        {success && (
          <div className="alert success" role="status">
            {success}
          </div>
        )}

        {loading ? (
          <p role="status">Loading patient records...</p>
        ) : (
          <SummaryCards logs={logs} />
        )}

        <div className="dashboard-grid">
          <SymptomForm
            key={patientId}
            onSubmit={handleSubmit}
            saving={saving || loading}
          />

          <SeverityChart trends={loading ? [] : trends} />
        </div>

        {!loading && <SymptomTable logs={logs} />}

        <footer>
          HealthTrack is a demonstration project.
          It does not provide medical diagnoses.
          Use fictional patient data only.
        </footer>
      </main>
    </>
  );
}
