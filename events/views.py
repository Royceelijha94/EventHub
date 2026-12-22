from django.db import transaction
from django.db.models import F
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from .models import Event, Reservation
from .serializers import EventSerializer, ReservationSerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer

    def get_queryset(self):
        queryset = Event.objects.all()
        status_param = self.request.query_params.get('status')
        venue_param = self.request.query_params.get('venue')
        if status_param:
            queryset = queryset.filter(status=status_param)
        if venue_param:
            queryset = queryset.filter(venue__icontains=venue_param)
        return queryset


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer

    def get_queryset(self):
        queryset = Reservation.objects.all()
        event_id = self.request.query_params.get('event_id')
        if event_id:
            try:
                queryset = queryset.filter(event_id=int(event_id))
            except ValueError:
                raise ValidationError({'event_id': 'Must be an integer.'})
        return queryset

    @action(detail=True, methods=['post'])
    @transaction.atomic
    def cancel(self, request, pk=None):
        reservation = self.get_object()
        updated = Reservation.objects.filter(pk=reservation.pk, status='confirmed').update(status='cancelled')
        if not updated:
            return Response({'error': 'Already cancelled.'}, status=status.HTTP_400_BAD_REQUEST)
        # Give the seats back to the event.
        Event.objects.filter(pk=reservation.event_id).update(
            available_seats=F('available_seats') + reservation.seats_reserved)
        reservation.refresh_from_db()
        return Response(self.get_serializer(reservation).data)

    @transaction.atomic
    def perform_destroy(self, instance):
        updated = Reservation.objects.filter(pk=instance.pk, status='confirmed').update(status='cancelled')
        if updated:
            Event.objects.filter(pk=instance.event_id).update(
                available_seats=F('available_seats') + instance.seats_reserved)
        instance.delete()
