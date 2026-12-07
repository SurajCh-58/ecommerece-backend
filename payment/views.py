from payment.serializer import PaymentSerializer
from rest_framework.views import APIView
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from order.models import Order
from django.utils import timezone
from payment.models import Payment
from django.db import transaction

# Create your views here.
class PaymentView(APIView):
    permission_classes=[IsAuthenticated]

    @transaction.atomic
    def post(self,request):
        serilaizer=PaymentSerializer(data=request.data)
        serilaizer.is_valid(raise_exception=True)

        order_id=serilaizer.validated_data['order_id']
        payment_method=serilaizer.validated_data['payment_method']

        order=Order.objects.filter(id=order_id,user=request.user).first()
        if not order:
            raise ValidationError({'order':'order does not exist.'})

        payment=Payment.objects.filter(order=order).first()
        if not payment:
            Payment.objects.create(order=order,
                                   user=request.user,
                                   payment_method=payment_method,
                                   amount=order.total_amount,
                                   payment_status=Payment.PaymentStatus.COMPLETED,
                                   verified_at=timezone.now())
            
            order.payment_status=Order.PaymentStatus.PAID
            order.order_status=Order.OrderStatus.CONFIRMED
            order.save()

        return Response(
            {'message':'payment completed successfully.'}
        )