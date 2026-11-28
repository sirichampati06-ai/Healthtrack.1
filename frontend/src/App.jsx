import { useCallback, useEffect, useRef, useState } from "react";
import { HeartPulse } from "lucide-react";

import {
  createSymptom,
  getPatients,
  getPatientSymptoms,
  getSeverityTrends,
} from "./api";

import SymptomForm from "./components/SymptomForm";
import SymptomTable from "./components/SymptomTable";
import SeverityChart from "./components/SeverityChart";
import SummaryCards from "./components/SummaryCards";

import "./App.css";

const DEFAULT_PATIENT_ID = "DEMO001";

export default function App() {
  const [patientInput, setPatientInput] = useState(DEFAULT_PATIENT_ID);
  const [patientId, setPatientId] = useState(DEFAULT_PATIENT_ID);
  const [patients, setPatients] = useState([]);

  const [logs, setLogs] = useState([]);
  const [trends, setTrends] = useState([]);
  const [loadedPatientId, setLoadedPatientId] = useState(null);

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [refreshError, setRefreshError] = useState("");

  const requestSeqRef = useRef(0);

  const loadPatientData = useCallback(async (targetId) => {
    const seq = ++requestSeqRef.current;

    try {
      const [history, trendData] = await Promise.all([
        getPatientSymptoms(targetId),
        getSeverityTrends(targetId),
      ]);

      if (seq !== requestSeqRef.current) return false;

      setLogs(history);
      setTrends(trendData);
      setLoadedPatientId(targetId);
      setError("");
      setRefreshError("");
      return true;
    } catch (err) {
      if (seq !== requestSeqRef.current) return false;
      setError(err.message);
      return false;
    } finally {
      if (seq === requestSeqRef.current) {
        setLoading(false);
      }
    }
  }, []);

  function reloadPatient(targetId) {
    setLoading(true);
    setError("");
    setRefreshError("");
    return loadPatientData(targetId);
  }

  useEffect(() => {
    let active = true;

    getPatients()
      .then((list) => {
        if (active && Array.isArray(list)) {
          setPatients(list);
        }
      })
      .catch(() => {
        // Patient history request surfaces connection errors.
      });

    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      loadPatientData(patientId);
    }, 0);
    return () => clearTimeout(timer);
  }, [patientId, loadPatientData]);

  function selectPatient(nextId) {
    setSuccess("");
    setError("");
    setRefreshError("");
    setPatientInput(nextId);

    if (nextId !== patientId) {
      setLoading(true);
      setLogs([]);
      setTrends([]);
      setLoadedPatientId(null);
      setPatientId(nextId);
    } else {
      reloadPatient(nextId);
    }
  }

  function changePatient(event) {
    event.preventDefault();

    const id = patientInput.trim();

    if (!/^[A-Za-z0-9_-]{1,50}$/.test(id)) {
      setError(
        "Please enter a valid patient ID (letters, numbers, - or _)."
      );
      return;
    }

    selectPatient(id);
  }

  async function handleSubmit(symptom) {
    const targetId = patientId;
    setError("");
    setSuccess("");
    setRefreshError("");
    setSaving(true);

    try {
      await createSymptom({
        patient_id: targetId,
        ...symptom,
      });
    } catch (err) {
      setError(err.message);
      setSaving(false);
      return false;
    }

    setPatients((prev) =>
      prev.includes(targetId) ? prev : [...prev, targetId].sort()
    );

    const seq = ++requestSeqRef.current;
    try {
      const [history, trendData] = await Promise.all([
        getPatientSymptoms(targetId),
        getSeverityTrends(targetId),
      ]);

      if (seq === requestSeqRef.current) {
        setLogs(history);
        setTrends(trendData);
        setLoadedPatientId(targetId);
        setSuccess("Symptom saved successfully.");
      }
    } catch {
      if (seq === requestSeqRef.current) {
        setSuccess("Symptom saved successfully.");
        setRefreshError(
          "Your symptom was saved, but the dashboard could not refresh."
        );
      }
    } finally {
      setSaving(false);
    }

    return true;
  }

  const hasDataForCurrentPatient = loadedPatientId === patientId;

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
          {patients.length > 0 && (
            <div className="patient-select-group">
              <label htmlFor="patient-select">Existing patients</label>
              <select
                id="patient-select"
                value={patients.includes(patientId) ? patientId : ""}
                onChange={(e) => {
                  if (e.target.value) selectPatient(e.target.value);
                }}
                disabled={saving || loading}
              >
                <option value="">Select a patient...</option>
                {patients.map((id) => (
                  <option key={id} value={id}>
                    {id}
                  </option>
                ))}
              </select>
            </div>
          )}

          <div>
            <label htmlFor="patient">Patient ID</label>
            <input
              id="patient"
              value={patientInput}
              onChange={(e) => setPatientInput(e.target.value)}
              placeholder="e.g. DEMO001 or PAT001"
              maxLength={50}
              disabled={saving || loading}
              required
            />
          </div>

          <button type="submit" disabled={saving || loading}>
            Load patient
          </button>
        </form>

        <p className="muted">
          Viewing patient: <strong>{patientId}</strong>
        </p>

        {error && (
          <div className="alert error" role="alert">
            <span>{error}</span>
            {!hasDataForCurrentPatient && !loading && (
              <button
                type="button"
                className="retry-button"
                onClick={() => reloadPatient(patientId)}
              >
                Retry
              </button>
            )}
          </div>
        )}

        {success && (
          <div className="alert success" role="status">
            {success}
          </div>
        )}

        {refreshError && (
          <div className="alert warning" role="alert">
            <span>{refreshError}</span>
            <button
              type="button"
              className="retry-button"
              onClick={() => reloadPatient(patientId)}
              disabled={loading}
            >
              Retry refresh
            </button>
          </div>
        )}

        {loading ? (
          <p role="status">Loading patient records...</p>
        ) : (
          hasDataForCurrentPatient && <SummaryCards logs={logs} />
        )}

        <div className="dashboard-grid">
          <SymptomForm
            key={patientId}
            onSubmit={handleSubmit}
            saving={saving || loading}
          />

          <SeverityChart
            trends={hasDataForCurrentPatient ? trends : []}
          />
        </div>

        {!loading && hasDataForCurrentPatient && (
          <SymptomTable logs={logs} />
        )}

        <footer>
          HealthTrack is a demonstration project.
          It does not provide medical diagnoses.
          Use fictional patient data only.
        </footer>
      </main>
    </>
  );
}
