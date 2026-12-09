"""HotelSync - point d'entrée de l'API."""
from datetime import date

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app import models, schemas
from app.db import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="HotelSync", version="0.1.0")


@app.get("/health")
def health():
    """Sonde de santé utilisée par Kubernetes et le load balancer (US6)."""
    return {"status": "ok"}


# --- US1 : chambres -------------------------------------------------------
@app.post("/rooms", response_model=schemas.RoomOut, status_code=201)
def create_room(room: schemas.RoomCreate, db: Session = Depends(get_db)):
    if db.scalar(select(models.Room).where(models.Room.number == room.number)):
        raise HTTPException(status_code=409, detail="Cette chambre existe déjà")
    db_room = models.Room(**room.model_dump())
    db.add(db_room)
    db.commit()
    db.refresh(db_room)
    return db_room


@app.get("/rooms", response_model=list[schemas.RoomOut])
def list_rooms(db: Session = Depends(get_db)):
    return db.scalars(select(models.Room)).all()


def _get_room_or_404(db: Session, room_id: int) -> models.Room:
    room = db.get(models.Room, room_id)
    if room is None:
        raise HTTPException(status_code=404, detail="Chambre introuvable")
    return room


# --- US2 : disponibilités --------------------------------------------------
@app.put("/rooms/{room_id}/availability/{day}", response_model=schemas.AvailabilityOut)
def set_availability(room_id: int, day: date, body: schemas.AvailabilityIn,
                     db: Session = Depends(get_db)):
    _get_room_or_404(db, room_id)
    avail = db.get(models.Availability, (room_id, day))
    if avail is None:
        avail = models.Availability(room_id=room_id, day=day, count=body.count)
        db.add(avail)
    else:
        avail.count = body.count
    db.commit()
    return avail


@app.get("/rooms/{room_id}/availability/{day}", response_model=schemas.AvailabilityOut)
def get_availability(room_id: int, day: date, db: Session = Depends(get_db)):
    _get_room_or_404(db, room_id)
    avail = db.get(models.Availability, (room_id, day))
    count = avail.count if avail else 0
    return {"room_id": room_id, "day": day, "count": count}


# --- US3 / US4 : réservations sans surréservation ---------------------------
@app.post("/reservations", response_model=schemas.ReservationOut, status_code=201)
def create_reservation(res: schemas.ReservationCreate, db: Session = Depends(get_db)):
    _get_room_or_404(db, res.room_id)
    # Décrément ATOMIQUE : la mise à jour ne réussit que s'il reste au moins
    # une chambre. Deux requêtes simultanées ne peuvent pas vendre la même
    # dernière chambre (protection contre la surréservation, US4).
    result = db.execute(
        update(models.Availability)
        .where(models.Availability.room_id == res.room_id,
               models.Availability.day == res.day,
               models.Availability.count > 0)
        .values(count=models.Availability.count - 1)
    )
    if result.rowcount == 0:
        db.rollback()
        raise HTTPException(status_code=409, detail="Aucune disponibilité pour cette date")
    reservation = models.Reservation(**res.model_dump())
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    return reservation
