from rest_framework import serializers
from .models import Booking, PLAN_PRICES  # prices in ETB


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = [
            'id', 'full_name', 'email', 'phone',
            'service_plan', 'amount_due', 'payment_slip',
            'payment_status', 'invoice_sent', 'created_at',
        ]
        read_only_fields = ['id', 'payment_status', 'invoice_sent', 'created_at']

    def validate_service_plan(self, value):
        if value not in PLAN_PRICES:
            raise serializers.ValidationError('Invalid plan.')
        return value

    def create(self, validated_data):
        plan = validated_data['service_plan']
        validated_data['amount_due'] = PLAN_PRICES[plan]
        return super().create(validated_data)
