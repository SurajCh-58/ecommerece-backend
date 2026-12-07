from rest_framework import serializers
from payment.models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    order_id = serializers.IntegerField()

    payment_method = serializers.ChoiceField(
        choices=Payment.PaymentMethod.choices
    )

    class Meta:
        model = Payment
        fields = ['order_id', 'payment_method']