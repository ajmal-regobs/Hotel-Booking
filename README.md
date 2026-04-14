# Hotel-Booking

Simple Python CLI for a hotel booking system backed by PostgreSQL.

## Features

- `book` — reserve a room for a date range (overlap-checked)
- `cancel` — cancel a booking by id
- `list` — list bookings, optionally filtered by guest

## Setup

The Postgres server is provisioned via DevLift (`hotel-booking-pg`, Stage/US).
The following env vars must be set (populated from DevLift env sync):

- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_HOST`
- `POSTGRES_PORT` (optional, default `5432`)
- `POSTGRES_DATABASE`

Install and initialize:

```bash
pip install -r requirements.txt
python app.py init-db
```

## Usage

```bash
# one-time: seed a room
python app.py add-room --number 101 --type deluxe --price 150

# book, list, cancel
python app.py book --room 101 --guest "Alice" --check-in 2026-05-01 --check-out 2026-05-04
python app.py list
python app.py list --guest "Alice" --all
python app.py cancel 1
```

## Deploying

The Postgres draft is created (`draft_id=66167fb9`) but not yet shipped.
Trigger deployment with DevLift when ready.
