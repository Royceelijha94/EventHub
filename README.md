# EventHub

A Django REST Framework API for browsing events, booking seats and cancelling reservations.

## Getting started

Use Python 3.12 or newer with a supported Django version.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The API root is http://127.0.0.1:8000/api/. SQLite is created by migration; it is not committed.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /api/events/ | List events ordered by date |
| POST | /api/events/ | Create an event |
| GET | /api/events/{id}/ | Retrieve an event |
| PUT/PATCH | /api/events/{id}/ | Update event details |
| DELETE | /api/events/{id}/ | Delete event and reservations |
| GET | /api/events/?status=upcoming&venue=bangalore | Filter events |
| GET | /api/reservations/ | List reservations |
| POST | /api/reservations/ | Book seats |
| GET | /api/reservations/{id}/ | Retrieve reservation |
| PUT/PATCH | /api/reservations/{id}/ | Update attendee details |
| DELETE | /api/reservations/{id}/ | Delete reservation, restoring confirmed seats |
| GET | /api/reservations/?event_id=1 | Filter reservations |
| POST | /api/reservations/{id}/cancel/ | Cancel and restore seats |

## Design decision

Seat deduction and reservation creation are kept in one serializer method, using a transaction and conditional database update. The seat deduction only succeeds if sufficient seats are still available, avoiding a stale read during simultaneous bookings. Cancellation similarly updates the status once and restores seats within one transaction. Existing reservations cannot change event or seat count; cancel and rebook instead. The event counter counts confirmed reservations, not individual seats.

This is a classroom API. Production use would also need authentication, authorization, production database concurrency testing, appropriate settings and rate limits.

## Testing

```bash
python manage.py test
```

Automated tests cover event creation, filters, reservation success, overbooking, cancellation, repeat cancellation, validation and middleware logging. Import the included Postman collection, start the server, then run these requests in order: Create Event, Successful Reservation, Overbooking Failure, Successful Cancellation. Capture the response status and body as screenshots for submission. No screenshots are claimed to have been captured.

The request logger prints method, path, status and duration in the server terminal.
