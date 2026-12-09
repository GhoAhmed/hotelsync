"""Schémas de validation des entrées / sorties (Pydantic)."""
from datetime import date

from pydantic import BaseModel, Field


class RoomCreate(BaseModel):
    number: str = Field(min_length=1, max_length=10, examples=["101"])
    room_type: str = Field(examples=["double"])
    price: float = Field(gt=0, examples=[180.0])


class RoomOut(RoomCreate):
    id: int


class AvailabilityIn(BaseModel):
    count: int = Field(ge=0, examples=[3])


class AvailabilityOut(AvailabilityIn):
    room_id: int
    day: date


class ReservationCreate(BaseModel):
    room_id: int
    day: date = Field(examples=["2027-08-15"])
    guest_name: str = Field(min_length=1, max_length=100, examples=["Amira Ben Salah"])


class ReservationOut(ReservationCreate):
    id: int
