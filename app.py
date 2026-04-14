import argparse
from datetime import date

from bookings import (
    BookingError,
    add_room,
    book_room,
    cancel_booking,
    list_bookings,
)
from db import init_schema


def _parse_date(s: str) -> date:
    return date.fromisoformat(s)


def main() -> int:
    parser = argparse.ArgumentParser(prog="hotel", description="Hotel booking CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init-db", help="Create database tables")

    p_room = sub.add_parser("add-room", help="Add or update a room")
    p_room.add_argument("--number", required=True)
    p_room.add_argument("--type", dest="room_type", required=True)
    p_room.add_argument("--price", type=float, required=True)

    p_book = sub.add_parser("book", help="Book a room")
    p_book.add_argument("--room", required=True)
    p_book.add_argument("--guest", required=True)
    p_book.add_argument("--check-in", type=_parse_date, required=True)
    p_book.add_argument("--check-out", type=_parse_date, required=True)

    p_cancel = sub.add_parser("cancel", help="Cancel a booking by id")
    p_cancel.add_argument("booking_id", type=int)

    p_list = sub.add_parser("list", help="List bookings")
    p_list.add_argument("--guest", default=None)
    p_list.add_argument("--all", action="store_true", help="Include cancelled")

    args = parser.parse_args()

    try:
        if args.cmd == "init-db":
            init_schema()
            print("Schema ready.")
        elif args.cmd == "add-room":
            room_id = add_room(args.number, args.room_type, args.price)
            print(f"Room saved (id={room_id}).")
        elif args.cmd == "book":
            booking_id = book_room(
                args.room, args.guest, args.check_in, args.check_out
            )
            print(f"Booked. id={booking_id}")
        elif args.cmd == "cancel":
            cancel_booking(args.booking_id)
            print(f"Booking {args.booking_id} cancelled.")
        elif args.cmd == "list":
            rows = list_bookings(args.guest, include_cancelled=args.all)
            if not rows:
                print("No bookings.")
                return 0
            print(f"{'ID':<5}{'ROOM':<8}{'GUEST':<20}{'IN':<12}{'OUT':<12}STATUS")
            for b in rows:
                print(
                    f"{b.id:<5}{b.room_number:<8}{b.guest_name:<20}"
                    f"{b.check_in!s:<12}{b.check_out!s:<12}{b.status}"
                )
    except BookingError as e:
        print(f"Error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
