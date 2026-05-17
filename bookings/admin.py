from django.contrib import admin
from django.utils.html import format_html
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'full_name', 'email', 'service_plan', 'amount_due', 'payment_status', 'invoice_sent', 'created_at']
    list_filter = ['payment_status', 'service_plan', 'invoice_sent']
    search_fields = ['full_name', 'email', 'phone']
    readonly_fields = ['created_at', 'invoice_sent', 'slip_preview']
    ordering = ['-created_at']

    fieldsets = [
        ('Client Info', {'fields': ['full_name', 'email', 'phone']}),
        ('Booking', {'fields': ['service_plan', 'amount_due']}),
        ('Payment', {'fields': ['payment_slip', 'slip_preview', 'payment_status', 'invoice_sent']}),
        ('Timestamps', {'fields': ['created_at']}),
    ]

    def slip_preview(self, obj):
        if obj.payment_slip:
            return format_html('<a href="{}" target="_blank">View Payment Slip</a>', obj.payment_slip.url)
        return '—'
    slip_preview.short_description = 'Slip Preview'
