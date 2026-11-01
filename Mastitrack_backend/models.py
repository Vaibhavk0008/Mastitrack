
from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import String, Integer, Float, DateTime, ForeignKey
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


class MilkReading(Base):
    __tablename__ = "milk_readings"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    animal_id: Mapped[int] = mapped_column(
        ForeignKey("animals.id"), nullable=False, index=True
    )

    ec: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    ph: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    temperature: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(ZoneInfo("Asia/Kolkata")),
    )
