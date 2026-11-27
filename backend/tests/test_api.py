
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_db
from models import SymptomLog


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestSession = sessionmaker(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client, TestSession
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_create_symptom(client):
    api, _ = client

    response = api.post(
        "/api/symptoms",
        json={
            "patient_id": "PAT001",
            "description": "Headache",
            "severity": 6
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["message"] == "Symptom logged successfully"
    assert data["log"]["patient_id"] == "PAT001"
    assert data["log"]["description"] == "Headache"
    assert data["log"]["severity"] == 6
    assert "id" in data["log"]
    assert "timestamp" in data["log"]


@pytest.mark.parametrize(
    "changes",
    [
        {"patient_id": ""},
        {"patient_id": "PAT@001"},
        {"description": ""},
        {"description": "   "},
        {"severity": 0},
        {"severity": 11},
        {"severity": "5"},
    ]
)
def test_invalid_input(client, changes):
    api, _ = client

    payload = {
        "patient_id": "PAT001",
        "description": "Headache",
        "severity": 5
    }

    payload.update(changes)

    response = api.post(
        "/api/symptoms",
        json=payload
    )

    assert response.status_code == 422

    history = api.get("/api/symptoms/PAT001")
    assert history.status_code == 200
    assert history.json() == []


def test_five_logs_sorted(client):
    api, TestSession = client

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    with TestSession() as db:
        for day in [3, 1, 4, 0, 2]:
            db.add(
                SymptomLog(
                    patient_id="PAT001",
                    description=f"Symptom {day}",
                    severity=day + 1,
                    timestamp=now - timedelta(days=day)
                )
            )

        db.commit()

    response = api.get("/api/symptoms/PAT001")

    assert response.status_code == 200

    logs = response.json()

    assert len(logs) == 5

    timestamps = [
        datetime.fromisoformat(log["timestamp"])
        for log in logs
    ]

    assert timestamps == sorted(timestamps)


def test_patient_isolation(client):
    api, _ = client

    patients = [
        ("PAT001", "Headache", 5),
        ("PAT002", "Stomach pain", 8)
    ]

    for patient_id, description, severity in patients:
        response = api.post(
            "/api/symptoms",
            json={
                "patient_id": patient_id,
                "description": description,
                "severity": severity
            }
        )

        assert response.status_code == 201

    response1 = api.get("/api/symptoms/PAT001")
    response2 = api.get("/api/symptoms/PAT002")

    assert response1.status_code == 200
    assert response2.status_code == 200

    logs1 = response1.json()
    logs2 = response2.json()

    assert len(logs1) == 1
    assert len(logs2) == 1

    assert logs1[0]["patient_id"] == "PAT001"
    assert logs2[0]["patient_id"] == "PAT002"

    assert logs1[0]["description"] == "Headache"
    assert logs2[0]["description"] == "Stomach pain"

    trends1 = api.get("/api/trends/PAT001")
    trends2 = api.get("/api/trends/PAT002")

    assert trends1.status_code == 200
    assert trends2.status_code == 200

    assert len(trends1.json()) == 1
    assert len(trends2.json()) == 1

    assert trends1.json()[0]["average_severity"] == 5
    assert trends2.json()[0]["average_severity"] == 8


def test_empty_history(client):
    api, _ = client

    response = api.get("/api/symptoms/UNKNOWN")

    assert response.status_code == 200
    assert response.json() == []

    trends = api.get("/api/trends/UNKNOWN")

    assert trends.status_code == 200
    assert trends.json() == []


def test_average_severity(client):
    api, TestSession = client

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    with TestSession() as db:
        for severity in [3, 6, 9]:
            db.add(
                SymptomLog(
                    patient_id="PAT001",
                    description="Test symptom",
                    severity=severity,
                    timestamp=now
                )
            )

        db.commit()

    response = api.get("/api/trends/PAT001")

    assert response.status_code == 200

    trends = response.json()

    assert len(trends) == 1
    assert trends[0]["date"] == now.date().isoformat()
    assert trends[0]["average_severity"] == 6.0
    assert trends[0]["count"] == 3


def test_old_records_excluded(client):
    api, TestSession = client

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    with TestSession() as db:
        db.add_all([
            SymptomLog(
                patient_id="PAT001",
                description="Recent symptom",
                severity=4,
                timestamp=now - timedelta(days=2)
            ),
            SymptomLog(
                patient_id="PAT001",
                description="Old symptom",
                severity=9,
                timestamp=now - timedelta(days=40)
            )
        ])

        db.commit()

    response = api.get("/api/trends/PAT001")

    assert response.status_code == 200

    trends = response.json()

    assert len(trends) == 1
    assert trends[0]["average_severity"] == 4.0
    assert trends[0]["count"] == 1

    history = api.get("/api/symptoms/PAT001")

    assert history.status_code == 200
    assert len(history.json()) == 2
