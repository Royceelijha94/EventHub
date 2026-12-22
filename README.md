# EventHub

EventHub is a simple event booking API built with Django and Django REST Framework. It lets users view events, reserve seats and cancel bookings.

## Tech stack

- Python
- Django
- Django REST Framework
- SQLite
- Postman

## How to run

Clone the repository and go to the project folder:

```bash
git clone https://github.com/Royceelijha94/EventHub.git
cd EventHub
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/api/ in a browser.

## API endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | /api/events/ | View all events |
| POST | /api/events/ | Create an event |
| GET | /api/events/{id}/ | View one event |
| PUT/PATCH | /api/events/{id}/ | Update an event |
| DELETE | /api/events/{id}/ | Delete an event |
| GET | /api/events/?status=upcoming | Filter by status |
| GET | /api/events/?venue=bangalore | Filter by venue |
| GET | /api/reservations/ | View all reservations |
| POST | /api/reservations/ | Reserve seats |
| GET | /api/reservations/{id}/ | View one reservation |
| PUT/PATCH | /api/reservations/{id}/ | Update attendee details |
| DELETE | /api/reservations/{id}/ | Delete a reservation and restore seats if confirmed |
| GET | /api/reservations/?event_id=1 | View reservations for an event |
| POST | /api/reservations/{id}/cancel/ | Cancel a reservation |

## Booking logic

- Only upcoming and ongoing events can accept reservations.
- At least one seat must be reserved.
- If the requested seats are not available, the API returns 400.
- Cancelling a reservation adds the seats back to the event.
- A reservation cannot be cancelled twice. To change the event or seat count, cancel and book again.

## Design decision

The seat deduction is done in the serializer's create method because the reservation and the available seat count should be updated together. A database transaction and a conditional update help prevent two requests from booking the same last seat.

## Testing

Run the Django tests:

```bash
python manage.py test
```

For manual testing, import `EventHub.postman_collection.json` in Postman. Run Create Event, Successful Reservation, Overbooking Failure and Successful Cancellation in order.

Request details and response times are logged in the server terminal.

### Postman screenshots

The API was tested locally in Postman:

- [Successful reservation (201 Created)](screenshots/successful-reservation.jpg)
- [Overbooking failure (400 Bad Request)](screenshots/overbooking-failure.jpg)
- [Successful cancellation (200 OK)](screenshots/successful-cancellation.jpg)

[Automated Django and Postman collection test results](https://github.com/Royceelijha94/EventHub/actions/runs/51150620470).
