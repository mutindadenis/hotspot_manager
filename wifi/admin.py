from django.contrib import admin
from .models import Package, Payment, Voucher

@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    # These names now match your Model @properties and your Template
    list_display = ('name', 'price_ksh', 'data_gb', 'time_hours', 'is_active')
    list_editable = ('is_active',) 
    search_fields = ('name',)
    list_filter = ('is_active',)

    # Organizes the 'Add Package' form into clean sections
    fieldsets = (
        ('Visible on Website', {
            'fields': ('name', 'price_ksh', 'is_active')
        }),
        ('Technical Settings (Router/M-Pesa)', {
            'description': "Data in MB and Time in Hours for the system logic",
            'fields': ('profile_name', 'data_limit_mb', 'time_limit_hours'),
        }),
    )

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('phone', 'package', 'amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('phone', 'checkout_request_id', 'mpesa_receipt')
    readonly_fields = ('created_at', 'checkout_request_id')

@admin.register(Voucher)
class VoucherAdmin(admin.ModelAdmin):
    list_display = ('code', 'package', 'status', 'created_at', 'expires_at')
    list_filter = ('status', 'package')
    search_fields = ('code', 'payment__phone')
