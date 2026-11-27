
from datetime import datetime, timezone
from pydantic import (
    BaseModel, Field, ConfigDict,
    field_serializer
)


class SymptomCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    patient_id: str = Field(
        min_length=1,
        max_length=50,
        pattern=r"^[A-Za-z0-9_-]+$"
    )

    description: str = Field(
        min_length=1,
        max_length=500
    )

    severity: int = Field(
        ge=1,
        le=10,
        strict=True
    )


class SymptomResponse(SymptomCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    timestamp: datetime

    @field_serializer("timestamp")
    def serialize_timestamp(self, value):
        return value.replace(
            tzinfo=timezone.utc
        ).isoformat()


class SymptomCreated(BaseModel):
    message: str
    log: SymptomResponse


class TrendPoint(BaseModel):
    date: str
    average_severity: float
    count: int
