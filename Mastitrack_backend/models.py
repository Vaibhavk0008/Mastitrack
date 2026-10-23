
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Animal(Base):
    __tablename__ = "animals"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    animal_tag: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False
    )

    species: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    breed: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )

    age_months: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
