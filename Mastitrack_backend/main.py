
from fastapi import FastAPI, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from zoneinfo import ZoneInfo
from database import SessionLocal
from models import Animal, MilkReading
from schemas import AnimalCreate, AnimalUpdate, MilkReadingCreate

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

@app.get("/animals")
def get_animals(db: Session = Depends(get_db)):
    animals = db.query(Animal).order_by(Animal.id).all()
    return [
        {
            "id": animal.id,
            "animal_tag": animal.animal_tag,
            "species": animal.species,
            "breed": animal.breed,
            "age_months": animal.age_months,
        }
        for animal in animals
    ]

@app.get("/animals/{animal_id}")
def get_animal(animal_id: int, db: Session = Depends(get_db)):
    animal = db.query(Animal).filter(Animal.id == animal_id).first()

    if animal is None:
        raise HTTPException(
            status_code=404,
            detail="Animal not found",
        )

    return {
        "id": animal.id,
        "animal_tag": animal.animal_tag,
        "species": animal.species,
        "breed": animal.breed,
        "age_months": animal.age_months,
    }

@app.put("/animals/{animal_id}")
def update_animal(
    animal_id: int,
    animal_data: AnimalUpdate,
    db: Session = Depends(get_db),
):
    animal = db.query(Animal).filter(
        Animal.id == animal_id
    ).first()

    if animal is None:
        raise HTTPException(
            status_code=404,
            detail="Animal not found",
        )

    for field, value in animal_data.model_dump().items():
        setattr(animal, field, value)

    try:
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


@app.delete(
    "/animals/{animal_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_animal(
    animal_id: int,
    db: Session = Depends(get_db),
):
    animal = db.query(Animal).filter(
        Animal.id == animal_id
    ).first()

    if animal is None:
        raise HTTPException(
            status_code=404,
            detail="Animal not found",
        )

    db.delete(animal)
    db.commit()

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )


@app.post(
    "/animals/{animal_id}/readings",
    status_code=201,
)
def create_milk_reading(
    animal_id: int,
    reading_data: MilkReadingCreate,
    db: Session = Depends(get_db),
):
    # Check whether the animal exists
    animal = db.query(Animal).filter(
        Animal.id == animal_id
    ).first()

    if animal is None:
        raise HTTPException(
            status_code=404,
            detail="Animal not found",
        )

    # Ensure the ID in the URL matches the submitted ID
    if reading_data.animal_id != animal_id:
        raise HTTPException(
            status_code=400,
            detail="Animal ID in the URL and request body must match.",
        )

    # Create the reading
    reading = MilkReading(
        animal_id=animal_id,
        ec=reading_data.ec,
        ph=reading_data.ph,
        temperature=reading_data.temperature,
    )

    db.add(reading)
    db.commit()
    db.refresh(reading)

    return {
        "id": reading.id,
        "animal_id": reading.animal_id,
        "ec": reading.ec,
        "ph": reading.ph,
        "temperature": reading.temperature,
        "recorded_at": reading.recorded_at.astimezone(
            ZoneInfo("Asia/Kolkata")
        ).isoformat(),
    }



@app.get("/animals/{animal_id}/readings")
def get_milk_readings(
    animal_id: int,
    limit: int = 1,
    history: bool = False,
    db: Session = Depends(get_db),
):
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=422,
            detail="Limit must be between 1 and 100",
        )

    animal = db.query(Animal).filter(
        Animal.id == animal_id
    ).first()

    if animal is None:
        raise HTTPException(
            status_code=404,
            detail="Animal not found",
        )

    query = (
        db.query(MilkReading)
        .filter(MilkReading.animal_id == animal_id)
        .order_by(MilkReading.recorded_at.desc())
    )

    # By default, return only the latest reading.
    # If history is requested, return up to 'limit' readings.
    if not history:
        query = query.limit(1)
    else:
        query = query.limit(limit)

    readings = query.all()

    return [
        {
            "id": reading.id,
            "animal_id": reading.animal_id,
            "ec": reading.ec,
            "ph": reading.ph,
            "temperature": reading.temperature,
            "recorded_at": reading.recorded_at.astimezone(
                ZoneInfo("Asia/Kolkata")
            ).isoformat(),
        }
        for reading in readings
    ]


@app.get("/animals/{animal_id}/latest-reading")
def get_latest_reading(
    animal_id: int,
    db: Session = Depends(get_db),
):
    animal = db.query(Animal).filter(
        Animal.id == animal_id
    ).first()

    if animal is None:
        raise HTTPException(
            status_code=404,
            detail="Animal not found",
        )

    reading = (
        db.query(MilkReading)
        .filter(MilkReading.animal_id == animal_id)
        .order_by(MilkReading.recorded_at.desc())
        .first()
    )

    if reading is None:
        raise HTTPException(
            status_code=404,
            detail="No milk readings found for this animal",
        )

    return {
        "id": reading.id,
        "animal_id": reading.animal_id,
        "ec": reading.ec,
        "ph": reading.ph,
        "temperature": reading.temperature,
        "recorded_at": reading.recorded_at.astimezone(
            ZoneInfo("Asia/Kolkata")
        ).isoformat(),
    }
