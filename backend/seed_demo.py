from datetime import datetime, timedelta, timezone

from database import Base, engine, SessionLocal
from models import SymptomLog

Base.metadata.create_all(bind=engine)

DEMO_PATIENTS = {
    "DEMO001": [
        ("Fever", 7, timedelta(days=4, hours=4)),
        ("Headache", 6, timedelta(days=3, hours=3)),
        ("Body pain", 5, timedelta(days=2, hours=2)),
        ("Cough", 4, timedelta(days=1, hours=1)),
        ("Fatigue", 2, timedelta(hours=2)),
    ],
    "DEMO002": [
        ("Morning migraine", 8, timedelta(days=6, hours=5)),
        ("Nausea", 6, timedelta(days=6, hours=1)),
        ("Mild dizziness", 3, timedelta(days=4, hours=3)),
        ("Joint stiffness", 5, timedelta(days=2, hours=4)),
        ("Restless sleep", 4, timedelta(days=1, hours=2)),
        ("Mild sore throat", 2, timedelta(hours=1)),
    ],
}


def seed_demo_data():
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    with SessionLocal() as db:
        for patient_id, entries in DEMO_PATIENTS.items():
            existing = (
                db.query(SymptomLog)
                .filter(SymptomLog.patient_id == patient_id)
                .first()
            )
            if existing:
                print(f"Demo records for {patient_id} already exist.")
                continue

            for description, severity, offset in entries:
                db.add(
                    SymptomLog(
                        patient_id=patient_id,
                        description=description,
                        severity=severity,
                        timestamp=now - offset,
                    )
                )

            db.commit()
            print(f"Created {len(entries)} fictional demo records for {patient_id}.")


if __name__ == "__main__":
    seed_demo_data()
