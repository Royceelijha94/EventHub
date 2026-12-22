from rest_framework.test import APITestCase
from .models import Event

class EventHubTests(APITestCase):
    def setUp(self):
        self.event = Event.objects.create(title='PyCon', venue='Bangalore', date='2027-09-20',
                                          total_seats=3, available_seats=3)
        self.booking = dict(event=self.event.pk, attendee_name='Priya Sharma',
                            attendee_email='priya@example.com', seats_reserved=2)

    def test_event_creation_and_filters(self):
        response = self.client.post('/api/events/', dict(title='Other', venue='Delhi',
            date='2027-10-01', total_seats=4, available_seats=4, status='completed'), format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(self.client.get('/api/events/').data), 2)
        self.assertEqual(len(self.client.get('/api/events/?status=upcoming').data), 1)
        self.assertEqual(len(self.client.get('/api/events/?venue=bangalore').data), 1)

    def test_booking_overbooking_and_cancellation(self):
        response = self.client.post('/api/reservations/', self.booking, format='json')
        self.assertEqual(response.status_code, 201)
        reservation_id = response.data['id']
        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 1)
        self.assertEqual(self.client.get(f'/api/events/{self.event.pk}/').data['reservations_count'], 1)
        response = self.client.post('/api/reservations/', self.booking, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['non_field_errors'][0], 'Only 1 seat(s) available.')
        self.assertEqual(len(self.client.get(f'/api/reservations/?event_id={self.event.pk}').data), 1)
        url = f'/api/reservations/{reservation_id}/cancel/'
        response = self.client.post(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'cancelled')
        self.assertEqual(self.client.post(url).status_code, 400)
        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 3)

    def test_invalid_booking_and_capacity(self):
        self.assertEqual(self.client.post('/api/reservations/',
            {**self.booking, 'seats_reserved': 0}, format='json').status_code, 400)
        self.event.status = 'completed'
        self.event.save()
        self.assertEqual(self.client.post('/api/reservations/', self.booking, format='json').status_code, 400)
        self.assertEqual(self.client.patch(f'/api/events/{self.event.pk}/',
            {'available_seats': 10}, format='json').status_code, 400)

    def test_logging(self):
        with self.assertLogs('events.middleware', level='INFO') as captured:
            self.client.get('/api/events/')
        self.assertIn('GET /api/events/ - 200', captured.output[0])
