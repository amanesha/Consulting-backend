from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.core.mail import EmailMessage
from django.conf import settings

from .models import Booking
from .serializers import BookingSerializer
from .invoice import generate_invoice_pdf


class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    parser_classes = [MultiPartParser, FormParser]
    http_method_names = ['get', 'post', 'patch', 'head', 'options']

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = serializer.save()
        self._send_invoice(booking)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def _send_invoice(self, booking):
        try:
            pdf = generate_invoice_pdf(booking)
            email = EmailMessage(
                subject=f'Bethlehem Consulting — Invoice #{booking.id:05d}',
                body=(
                    f'Dear {booking.full_name},\n\n'
                    'Thank you for booking with Bethlehem Consulting.\n\n'
                    'We have received your payment slip and will verify it within 24 hours.\n'
                    'Your invoice is attached to this email.\n\n'
                    'Once verified, you will receive a confirmation and can join your scheduled call.\n\n'
                    'Best regards,\nBethlehem Consulting Team\n'
                    'info@bethlehemconsulting.com'
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[booking.email],
            )
            email.attach(f'invoice-BC-{booking.id:05d}.pdf', pdf, 'application/pdf')
            email.send(fail_silently=False)
            booking.invoice_sent = True
            booking.save(update_fields=['invoice_sent'])
        except Exception:
            pass  # Don't fail the booking if email fails

    @action(detail=True, methods=['patch'], url_path='verify')
    def verify(self, request, pk=None):
        booking = self.get_object()
        new_status = request.data.get('payment_status', 'verified')
        if new_status not in ('verified', 'rejected'):
            return Response({'error': 'Invalid status.'}, status=status.HTTP_400_BAD_REQUEST)
        booking.payment_status = new_status
        booking.save(update_fields=['payment_status'])
        return Response(self.get_serializer(booking).data)
