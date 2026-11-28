import test from "node:test";
import assert from "node:assert/strict";

import {
  createSymptom,
  getPatients,
  getPatientSymptoms,
  getSeverityTrends,
} from "./api.js";

test("getPatients requests /api/patients", async () => {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async (url) => {
    assert.equal(url, "http://localhost:8000/api/patients");
    return new Response(JSON.stringify(["DEMO001", "DEMO002"]), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    });
  };

  try {
    const result = await getPatients();
    assert.deepEqual(result, ["DEMO001", "DEMO002"]);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("createSymptom sends POST JSON and returns created payload", async () => {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async (url, options) => {
    assert.equal(url, "http://localhost:8000/api/symptoms");
    assert.equal(options.method, "POST");
    assert.equal(options.headers["Content-Type"], "application/json");
    assert.deepEqual(JSON.parse(options.body), {
      patient_id: "DEMO001",
      description: "Headache",
      severity: 6,
    });
    return new Response(
      JSON.stringify({ message: "Symptom logged successfully" }),
      { status: 201, headers: { "Content-Type": "application/json" } }
    );
  };

  try {
    const result = await createSymptom({
      patient_id: "DEMO001",
      description: "Headache",
      severity: 6,
    });
    assert.equal(result.message, "Symptom logged successfully");
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("getPatientSymptoms and getSeverityTrends encode patient ID", async () => {
  const originalFetch = globalThis.fetch;
  const requestedUrls = [];
  globalThis.fetch = async (url) => {
    requestedUrls.push(url);
    return new Response(JSON.stringify([]), {
      status: 200,
      headers: { "Content-Type": "application/json" },
    });
  };

  try {
    await getPatientSymptoms("PAT_01");
    await getSeverityTrends("PAT_01");
    assert.deepEqual(requestedUrls, [
      "http://localhost:8000/api/symptoms/PAT_01",
      "http://localhost:8000/api/trends/PAT_01",
    ]);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("request surfaces network failure cleanly", async () => {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async () => {
    throw new TypeError("Failed to fetch");
  };

  try {
    await assert.rejects(
      () => getPatientSymptoms("DEMO001"),
      /Cannot connect to the server/
    );
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test("request surfaces FastAPI validation and server error details", async () => {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async () =>
    new Response(
      JSON.stringify({
        detail: [{ msg: "Input should be greater than or equal to 1" }],
      }),
      { status: 422, headers: { "Content-Type": "application/json" } }
    );

  try {
    await assert.rejects(
      () => createSymptom({ patient_id: "DEMO001", description: "Test", severity: 0 }),
      /Input should be greater than or equal to 1/
    );
  } finally {
    globalThis.fetch = originalFetch;
  }
});
