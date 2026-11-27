
from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, DateTime,
    CheckConstraint, Index
)
from database import Base


class SymptomLog(Base):
    __tablename__ = "symptom_logs"

    id = Column(Integer, primary_key=True)
    patient_id = Column(String(50), nullable=False)
    description = Column(String(500), nullable=False)
    severity = Column(Integer, nullable=False)

    timestamp = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "severity >= 1 AND severity <= 10",
            name="valid_severity"
        ),
        Index(
            "ix_patient_timestamp",
            "patient_id",
            "timestamp"
        ),
    )
