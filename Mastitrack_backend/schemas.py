
from pydantic import BaseModel, Field
from typing import Literal


class AnimalCreate(BaseModel):
    animal_tag: str = Field(min_length=1, max_length=50)
    species: Literal["cow", "buffalo"]
    breed: str | None = Field(default=None, max_length=100)
    age_months: int | None = Field(default=None, ge=0)
