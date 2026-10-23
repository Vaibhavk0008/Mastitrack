
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import SessionLocal
from models import Animal
from schemas import AnimalCreate

app = FastAPI(
    title="Mastitrack API",
    description="Backend API for bovine mastitis early warning",
    version="0.1.0",
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def root():
    return {
        "message": "Mastitrack backend is running",
        "status": "healthy",
    }


@app.post("/animals", status_code=201)
def create_animal(
    animal_data: AnimalCreate,
    db: Session = Depends(get_db),
):
    animal = Animal(**animal_data.model_dump())

    try:
        db.add(animal)
        db.commit()
        db.refresh(animal)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="An animal with this tag already exists.",
        )

    return {
        "id": animal.id,
        "animal_tag": animal.animal_tag,
        "species": animal.species,
        "breed": animal.breed,
        "age_months": animal.age_months,
    }
