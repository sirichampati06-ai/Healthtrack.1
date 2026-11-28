
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from sqlalchemy.orm import Session

from models import SymptomLog
from schemas import SymptomCreate


def create_symptom(db: Session, symptom: SymptomCreate):
    log = SymptomLog(**symptom.model_dump())

    try:
        db.add(log)
        db.commit()
        db.refresh(log)
        return log

    except Exception:
        db.rollback()
        raise


def get_patient_ids(db: Session):
    rows = (
        db.query(SymptomLog.patient_id)
        .distinct()
        .order_by(SymptomLog.patient_id.asc())
        .all()
    )
    return [row[0] for row in rows]


def get_patient_symptoms(db: Session, patient_id: str):
    return (
        db.query(SymptomLog)
        .filter(SymptomLog.patient_id == patient_id)
        .order_by(
            SymptomLog.timestamp.asc(),
            SymptomLog.id.asc()
        )
        .all()
    )


def get_severity_trends(db: Session, patient_id: str):
    today = datetime.now(timezone.utc).replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0,
        tzinfo=None
    )

    start_date = today - timedelta(days=29)
    end_date = today + timedelta(days=1)

    results = (
        db.query(
            func.date(SymptomLog.timestamp).label("date"),
            func.avg(SymptomLog.severity).label("average_severity"),
            func.count(SymptomLog.id).label("count")
        )
        .filter(
            SymptomLog.patient_id == patient_id,
            SymptomLog.timestamp >= start_date,
            SymptomLog.timestamp < end_date
        )
        .group_by(func.date(SymptomLog.timestamp))
        .order_by(func.date(SymptomLog.timestamp).asc())
        .all()
    )

    return [
        {
            "date": row.date,
            "average_severity": round(float(row.average_severity), 2),
            "count": row.count
        }
        for row in results
    ]
