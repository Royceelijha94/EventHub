from django.db import transaction
from django.db.models import F, Sum
from rest_framework import serializers
from .models import Event, Reservation

class EventSerializer(serializers.ModelSerializer):
    reservations_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = ['id', 'title', 'venue', 'date', 'total_seats', 'available_seats',
                  'status', 'created_at', 'reservations_count']

    def get_reservations_count(self, obj):
        return obj.reservations.filter(status='confirmed').count()

    def validate(self, data):
        available = data.get('available_seats', getattr(self.instance, 'available_seats', 0))
        total = data.get('total_seats', getattr(self.instance, 'total_seats', 0))
        if available > total:
            raise serializers.ValidationError('available_seats cannot exceed total_seats.')
        if self.instance:
            reserved = self.instance.reservations.filter(status='confirmed').aggregate(
                total=Sum('seats_reserved'))['total'] or 0
            if available + reserved > total:
                raise serializers.ValidationError('Available and reserved seats cannot exceed capacity.')
        return data

class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ['id', 'event', 'attendee_name', 'attendee_email', 'seats_reserved',
                  'status', 'created_at']
        read_only_fields = ['status', 'created_at']

    def validate_seats_reserved(self, value):
        if value < 1:
            raise serializers.ValidationError('Must reserve at least 1 seat.')
        return value

    def validate(self, data):
        if self.instance:
            # Keep allocated seats consistent: cancel and rebook to change them.
            for field in ('event', 'seats_reserved'):
                if field in data and data[field] != getattr(self.instance, field):
                    raise serializers.ValidationError({field: 'Cancel and rebook to change this field.'})
            return data
        event = data['event']
        if event.status not in ('upcoming', 'ongoing'):
            raise serializers.ValidationError(f'Cannot reserve seats for a {event.status} event.')
        if data['seats_reserved'] > event.available_seats:
            raise serializers.ValidationError(f'Only {event.available_seats} seat(s) available.')
        return data

    @transaction.atomic
    def create(self, validated_data):
        event = validated_data['event']
        seats = validated_data['seats_reserved']
        # A single conditional UPDATE prevents a stale availability check
        # from allowing two bookings to consume the same seats.
        changed = Event.objects.filter(
            pk=event.pk, status__in=('upcoming', 'ongoing'), available_seats__gte=seats
        ).update(available_seats=F('available_seats') - seats)
        if not changed:
            event.refresh_from_db()
            if event.status not in ('upcoming', 'ongoing'):
                raise serializers.ValidationError(f'Cannot reserve seats for a {event.status} event.')
            raise serializers.ValidationError(f'Only {event.available_seats} seat(s) available.')
        return Reservation.objects.create(**validated_data)
