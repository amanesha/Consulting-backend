from django.db import models

PLAN_CHOICES = [
    ('30min', 'Quick Consult — 30 Minutes'),
    ('60min', 'Standard — 60 Minutes'),
    ('premium', 'Premium — 60 Minutes + Extras'),
]

PLAN_PRICES = {'30min': 8000, '60min': 16000, 'premium': 28000}  # Ethiopian Birr (ETB)

STATUS_CHOICES = [
    ('pending', 'Pending Verification'),
    ('verified', 'Payment Verified'),
    ('rejected', 'Payment Rejected'),
]


class Booking(models.Model):
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    service_plan = models.CharField(max_length=20, choices=PLAN_CHOICES)
    amount_due = models.DecimalField(max_digits=8, decimal_places=2)
    payment_slip = models.FileField(upload_to='payment_slips/')
    payment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    invoice_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'#{self.pk} — {self.full_name} ({self.get_service_plan_display()})'

    def save(self, *args, **kwargs):
        if not self.pk and not self.amount_due:
            self.amount_due = PLAN_PRICES.get(self.service_plan, 0)
        super().save(*args, **kwargs)
