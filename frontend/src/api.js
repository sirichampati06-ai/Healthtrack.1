
const API_URL =
  import.meta.env?.VITE_API_URL || "http://localhost:8000";

async function request(path, options = {}) {
  let response;

  try {
    response = await fetch(`${API_URL}${path}`, options);
  } catch {
    throw new Error(
      "Cannot connect to the server. Please try again."
    );
  }

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));

    const message = Array.isArray(data.detail)
      ? data.detail.map((item) => item.msg).join(", ")
      : data.detail;

    throw new Error(
      message || "Something went wrong. Please try again."
    );
  }

  return response.json();
}

export function createSymptom(symptom) {
  return request("/api/symptoms", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(symptom),
  });
}

export function getPatients() {
  return request("/api/patients");
}

export function getPatientSymptoms(patientId) {
  return request(
    `/api/symptoms/${encodeURIComponent(patientId)}`
  );
}

export function getSeverityTrends(patientId) {
  return request(
    `/api/trends/${encodeURIComponent(patientId)}`
  );
}
