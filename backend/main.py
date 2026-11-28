
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, Path
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

import crud
import models
import schemas

from database import engine, Base, get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="HealthTrack API",
    description="API for tracking patient symptoms and severity trends",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)


@app.get("/")
def health_check():
    return {"message": "HealthTrack API is running"}


@app.post(
    "/api/symptoms",
    response_model=schemas.SymptomCreated,
    status_code=201
)
def create_symptom(
    symptom: schemas.SymptomCreate,
    db: Session = Depends(get_db)
):
    try:
        log = crud.create_symptom(db, symptom)

        return {
            "message": "Symptom logged successfully",
            "log": log
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Unable to save symptom"
        )


@app.get(
    "/api/patients",
    response_model=list[str]
)
def get_patients(db: Session = Depends(get_db)):
    try:
        return crud.get_patient_ids(db)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Unable to load patients"
        )


@app.get(
    "/api/symptoms/{patient_id}",
    response_model=list[schemas.SymptomResponse]
)
def get_symptoms(
    patient_id: str = Path(
        min_length=1,
        max_length=50,
        pattern=r"^[A-Za-z0-9_-]+$"
    ),
    db: Session = Depends(get_db)
):
    try:
        return crud.get_patient_symptoms(db, patient_id)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Unable to load symptom history"
        )


@app.get(
    "/api/trends/{patient_id}",
    response_model=list[schemas.TrendPoint]
)
def get_trends(
    patient_id: str = Path(
        min_length=1,
        max_length=50,
        pattern=r"^[A-Za-z0-9_-]+$"
    ),
    db: Session = Depends(get_db)
):
    try:
        return crud.get_severity_trends(db, patient_id)
    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Unable to load severity trends"
        )
