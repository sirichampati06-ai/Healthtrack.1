from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import crud
from main import app
from database import Base, get_db
from models import SymptomLog


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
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


def test_health_check(client):
    api, _ = client

    response = api.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "HealthTrack API is running"}


def test_create_symptom(client):
    api, _ = client

    response = api.post(
        "/api/symptoms",
        json={
            "patient_id": "PAT001",
            "description": "Headache",
            "severity": 6,
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["message"] == "Symptom logged successfully"
    assert data["log"]["patient_id"] == "PAT001"
    assert data["log"]["description"] == "Headache"
    assert data["log"]["severity"] == 6
    assert "id" in data["log"]
    assert "timestamp" in data["log"]


@pytest.mark.parametrize("severity", [1, 10])
def test_create_symptom_boundary_severities(client, severity):
    api, _ = client

    response = api.post(
        "/api/symptoms",
        json={
            "patient_id": "PAT001",
            "description": "Boundary test",
            "severity": severity,
        },
    )

    assert response.status_code == 201
    assert response.json()["log"]["severity"] == severity


@pytest.mark.parametrize(
    "payload",
    [
        {"description": "Headache", "severity": 5},
        {"patient_id": "PAT001", "severity": 5},
        {"patient_id": "PAT001", "description": "Headache"},
        {"patient_id": "", "description": "Headache", "severity": 5},
        {"patient_id": "PAT@001", "description": "Headache", "severity": 5},
        {"patient_id": "P" * 51, "description": "Headache", "severity": 5},
        {"patient_id": "PAT001", "description": "", "severity": 5},
        {"patient_id": "PAT001", "description": "   \t\n  ", "severity": 5},
        {"patient_id": "PAT001", "description": "a" * 501, "severity": 5},
        {"patient_id": "PAT001", "description": "Headache", "severity": 0},
        {"patient_id": "PAT001", "description": "Headache", "severity": -1},
        {"patient_id": "PAT001", "description": "Headache", "severity": 11},
        {"patient_id": "PAT001", "description": "Headache", "severity": 5.5},
        {"patient_id": "PAT001", "description": "Headache", "severity": "5"},
        {"patient_id": "PAT001", "description": "Headache", "severity": True},
        {"patient_id": "PAT001", "description": "Headache", "severity": False},
        {"patient_id": "PAT001", "description": "Headache", "severity": None},
    ],
)
def test_invalid_input(client, payload):
    api, _ = client

    response = api.post("/api/symptoms", json=payload)

    assert response.status_code == 422

    history = api.get("/api/symptoms/PAT001")
    assert history.status_code == 200
    assert history.json() == []


def test_five_logs_sorted_and_tiebreaker(client):
    api, TestSession = client

    now = datetime.now(timezone.utc).replace(tzinfo=None)
    tied_time = now - timedelta(days=1)

    with TestSession() as db:
        for day in [3, 1, 4, 0, 2]:
            db.add(
                SymptomLog(
                    patient_id="PAT001",
                    description=f"Symptom {day}",
                    severity=day + 1,
                    timestamp=now - timedelta(days=day),
                )
            )
        db.add_all([
            SymptomLog(
                patient_id="PAT001",
                description="Tied first",
                severity=3,
                timestamp=tied_time,
            ),
            SymptomLog(
                patient_id="PAT001",
                description="Tied second",
                severity=4,
                timestamp=tied_time,
            ),
        ])
        db.commit()

    response = api.get("/api/symptoms/PAT001")
    assert response.status_code == 200

    logs = response.json()
    assert len(logs) == 7

    pairs = [
        (datetime.fromisoformat(log["timestamp"]), log["id"])
        for log in logs
    ]
    assert pairs == sorted(pairs)

    tied_descriptions = [
        log["description"]
        for log in logs
        if log["description"].startswith("Tied ")
    ]
    assert tied_descriptions == ["Tied first", "Tied second"]


def test_patient_isolation_and_listing(client):
    api, _ = client

    assert api.get("/api/patients").json() == []

    patients = [
        ("PAT002", "Stomach pain", 8),
        ("PAT001", "Headache", 5),
        ("PAT001", "Mild fatigue", 3),
    ]

    for patient_id, description, severity in patients:
        response = api.post(
            "/api/symptoms",
            json={
                "patient_id": patient_id,
                "description": description,
                "severity": severity,
            },
        )
        assert response.status_code == 201

    patient_list = api.get("/api/patients")
    assert patient_list.status_code == 200
    assert patient_list.json() == ["PAT001", "PAT002"]

    logs1 = api.get("/api/symptoms/PAT001").json()
    logs2 = api.get("/api/symptoms/PAT002").json()

    assert len(logs1) == 2
    assert len(logs2) == 1
    assert all(item["patient_id"] == "PAT001" for item in logs1)
    assert logs2[0]["patient_id"] == "PAT002"
    assert logs2[0]["description"] == "Stomach pain"

    trends1 = api.get("/api/trends/PAT001").json()
    trends2 = api.get("/api/trends/PAT002").json()

    assert trends1[0]["average_severity"] == 4.0
    assert trends2[0]["average_severity"] == 8.0


def test_empty_history_and_trends(client):
    api, _ = client

    response = api.get("/api/symptoms/UNKNOWN")
    assert response.status_code == 200
    assert response.json() == []

    trends = api.get("/api/trends/UNKNOWN")
    assert trends.status_code == 200
    assert trends.json() == []


def test_average_severity_multiple_days_and_missing_days(client):
    api, TestSession = client

    today_utc = datetime.now(timezone.utc).replace(
        hour=12, minute=0, second=0, microsecond=0, tzinfo=None
    )
    two_days_ago = today_utc - timedelta(days=2)

    with TestSession() as db:
        for severity in [3, 6, 9]:
            db.add(
                SymptomLog(
                    patient_id="PAT001",
                    description="Today symptom",
                    severity=severity,
                    timestamp=today_utc,
                )
            )
        db.add(
            SymptomLog(
                patient_id="PAT001",
                description="Earlier symptom",
                severity=4,
                timestamp=two_days_ago,
            )
        )
        db.commit()

    response = api.get("/api/trends/PAT001")
    assert response.status_code == 200

    trends = response.json()
    assert len(trends) == 2
    assert trends[0] == {
        "date": two_days_ago.date().isoformat(),
        "average_severity": 4.0,
        "count": 1,
    }
    assert trends[1] == {
        "date": today_utc.date().isoformat(),
        "average_severity": 6.0,
        "count": 3,
    }


def test_thirty_day_window_boundaries(client):
    api, TestSession = client

    today_start = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0, tzinfo=None
    )

    with TestSession() as db:
        db.add_all([
            SymptomLog(
                patient_id="PAT001",
                description="Day 29 included",
                severity=4,
                timestamp=today_start - timedelta(days=29),
            ),
            SymptomLog(
                patient_id="PAT001",
                description="Day 30 excluded",
                severity=9,
                timestamp=today_start - timedelta(days=30),
            ),
            SymptomLog(
                patient_id="PAT001",
                description="Day 40 excluded",
                severity=8,
                timestamp=today_start - timedelta(days=40),
            ),
        ])
        db.commit()

    trends = api.get("/api/trends/PAT001").json()
    assert len(trends) == 1
    assert trends[0]["date"] == (today_start - timedelta(days=29)).date().isoformat()
    assert trends[0]["average_severity"] == 4.0

    history = api.get("/api/symptoms/PAT001").json()
    assert len(history) == 3


def test_database_check_constraint_enforced(client):
    _, TestSession = client

    with TestSession() as db:
        db.add(
            SymptomLog(
                patient_id="PAT001",
                description="Invalid low",
                severity=0,
            )
        )
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


def test_database_error_handling_no_stack_trace(client, monkeypatch):
    api, _ = client

    def raise_db_error(*args, **kwargs):
        raise SQLAlchemyError("simulated internal connection failure")

    monkeypatch.setattr(crud, "create_symptom", raise_db_error)
    monkeypatch.setattr(crud, "get_patient_symptoms", raise_db_error)
    monkeypatch.setattr(crud, "get_severity_trends", raise_db_error)
    monkeypatch.setattr(crud, "get_patient_ids", raise_db_error)

    post_res = api.post(
        "/api/symptoms",
        json={"patient_id": "PAT001", "description": "Headache", "severity": 5},
    )
    assert post_res.status_code == 500
    assert post_res.json() == {"detail": "Unable to save symptom"}

    hist_res = api.get("/api/symptoms/PAT001")
    assert hist_res.status_code == 500
    assert hist_res.json() == {"detail": "Unable to load symptom history"}

    trend_res = api.get("/api/trends/PAT001")
    assert trend_res.status_code == 500
    assert trend_res.json() == {"detail": "Unable to load severity trends"}

    patients_res = api.get("/api/patients")
    assert patients_res.status_code == 500
    assert patients_res.json() == {"detail": "Unable to load patients"}


def test_file_backed_database_persistence(tmp_path):
    db_file = tmp_path / "persist_test.db"
    db_url = f"sqlite:///{db_file.as_posix()}"

    engine_1 = create_engine(db_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine_1)
    Session1 = sessionmaker(bind=engine_1)
    with Session1() as db:
        db.add(
            SymptomLog(
                patient_id="PERSIST1",
                description="Persisted symptom",
                severity=7,
            )
        )
        db.commit()
    engine_1.dispose()

    engine_2 = create_engine(db_url, connect_args={"check_same_thread": False})
    Session2 = sessionmaker(bind=engine_2)
    with Session2() as db:
        rows = crud.get_patient_symptoms(db, "PERSIST1")
        assert len(rows) == 1
        assert rows[0].description == "Persisted symptom"
        assert rows[0].severity == 7
    engine_2.dispose()
