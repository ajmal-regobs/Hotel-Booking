from dataclasses import dataclass
from datetime import date
from typing import Optional

from db import connect


class BookingError(Exception):
    pass


@dataclass
class Booking:
    id: int
    room_number: str
    guest_name: str
    check_in: date
    check_out: date
    status: str


def book_room(
    room_number: str,
    guest_name: str,
    check_in: date,
    check_out: date,
) -> int:
    if check_out <= check_in:
        raise BookingError("check_out must be after check_in")

    with connect() as conn, conn.cursor() as cur:
        cur.execute("SELECT id FROM rooms WHERE room_number = %s", (room_number,))
        row = cur.fetchone()
        if not row:
            raise BookingError(f"Room {room_number!r} does not exist")
        room_id = row[0]

        cur.execute(
            """
            SELECT 1 FROM bookings
            WHERE room_id = %s
              AND status = 'confirmed'
              AND check_in < %s
              AND check_out > %s
            LIMIT 1
            """,
            (room_id, check_out, check_in),
        )
        if cur.fetchone():
            raise BookingError(
                f"Room {room_number} is already booked for that date range"
            )

        cur.execute(
            """
            INSERT INTO bookings (room_id, guest_name, check_in, check_out)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            """,
            (room_id, guest_name, check_in, check_out),
        )
        booking_id = cur.fetchone()[0]
        return booking_id


def cancel_booking(booking_id: int) -> None:
    with connect() as conn, conn.cursor() as cur:
        cur.execute(
            """
            UPDATE bookings
            SET status = 'cancelled'
            WHERE id = %s AND status = 'confirmed'
            """,
            (booking_id,),
        )
        if cur.rowcount == 0:
            raise BookingError(
                f"No active booking with id {booking_id} to cancel"
            )


def list_bookings(
    guest_name: Optional[str] = None,
    include_cancelled: bool = False,
) -> list[Booking]:
    sql = [
        """
        SELECT b.id, r.room_number, b.guest_name,
               b.check_in, b.check_out, b.status
        FROM bookings b
        JOIN rooms r ON r.id = b.room_id
        """
    ]
    clauses = []
    params: list = []
    if guest_name:
        clauses.append("b.guest_name ILIKE %s")
        params.append(guest_name)
    if not include_cancelled:
        clauses.append("b.status = 'confirmed'")
    if clauses:
        sql.append("WHERE " + " AND ".join(clauses))
    sql.append("ORDER BY b.check_in ASC, b.id ASC")

    with connect() as conn, conn.cursor() as cur:
        cur.execute("\n".join(sql), params)
        return [Booking(*row) for row in cur.fetchall()]


def add_room(room_number: str, room_type: str, price_per_night: float) -> int:
    with connect() as conn, conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO rooms (room_number, room_type, price_per_night)
            VALUES (%s, %s, %s)
            ON CONFLICT (room_number) DO UPDATE
                SET room_type = EXCLUDED.room_type,
                    price_per_night = EXCLUDED.price_per_night
            RETURNING id
            """,
            (room_number, room_type, price_per_night),
        )
        return cur.fetchone()[0]
