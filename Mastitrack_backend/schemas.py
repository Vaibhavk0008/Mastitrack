
from pydantic import BaseModel, Field
from typing import Literal


class AnimalCreate(BaseModel):
    animal_tag: str = Field(min_length=1, max_length=50)
    species: Literal["cow", "buffalo"]
    breed: str | None = Field(default=None, max_length=100)
    age_months: int | None = Field(default=None, ge=0)

class AnimalUpdate(BaseModel):
    animal_tag: str = Field(min_length=1, max_length=50)
    species: Literal["cow", "buffalo"]
    breed: str | None = Field(default=None, max_length=100)
    age_months: int | None = Field(default=None, ge=0)

class MilkReadingCreate(BaseModel):
    animal_id: int = Field(gt=0)
    ec: float = Field(ge=0, allow_inf_nan=False)
    ph: float = Field(ge=0, le=14, allow_inf_nan=False)
    temperature: float = Field(allow_inf_nan=False)
