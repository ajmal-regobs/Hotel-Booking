from contextlib import asynccontextmanager
from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from bookings import (
    BookingError,
    add_room,
    book_room,
    cancel_booking,
    list_bookings,
)
from db import init_schema


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_schema()
    yield


app = FastAPI(title="Hotel Booking", lifespan=lifespan)


class RoomIn(BaseModel):
    number: str
    type: str
    price: float = Field(gt=0)


class BookingIn(BaseModel):
    room: str
    guest: str
    check_in: date
    check_out: date


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/rooms", status_code=201)
def create_room(body: RoomIn):
    room_id = add_room(body.number, body.type, body.price)
    return {"id": room_id, "number": body.number}


@app.post("/bookings", status_code=201)
def create_booking(body: BookingIn):
    try:
        booking_id = book_room(body.room, body.guest, body.check_in, body.check_out)
    except BookingError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"id": booking_id}


@app.delete("/bookings/{booking_id}")
def delete_booking(booking_id: int):
    try:
        cancel_booking(booking_id)
    except BookingError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"id": booking_id, "status": "cancelled"}


@app.get("/bookings")
def get_bookings(guest: str | None = None, include_cancelled: bool = False):
    rows = list_bookings(guest, include_cancelled=include_cancelled)
    return [
        {
            "id": b.id,
            "room": b.room_number,
            "guest": b.guest_name,
            "check_in": b.check_in.isoformat(),
            "check_out": b.check_out.isoformat(),
            "status": b.status,
        }
        for b in rows
    ]
