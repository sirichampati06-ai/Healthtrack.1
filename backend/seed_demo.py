
from datetime import datetime, timedelta, timezone

from database import Base, engine, SessionLocal
from models import SymptomLog

Base.metadata.create_all(bind=engine)

samples = [
    ("Fever", 7),
    ("Headache", 6),
    ("Body pain", 5),
    ("Cough", 4),
    ("Fatigue", 2),
]

with SessionLocal() as db:
    existing = db.query(SymptomLog).filter(
        SymptomLog.patient_id == "DEMO001"
    ).first()

    if existing:
        print("Demo records already exist.")

    else:
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        for i, (description, severity) in enumerate(samples):
            db.add(SymptomLog(
                patient_id="DEMO001",
                description=description,
                severity=severity,
                timestamp=now - timedelta(days=4 - i)
            ))

        db.commit()

        print("Five fictional demo records created.")
