import uuid
import string
import random
from django.db import models
from django.utils import timezone
from datetime import timedelta


# ✅ Voucher generator
def generate_voucher_code(length=8):
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=length))


class Package(models.Model):
    name = models.CharField(max_length=100)
    price_ksh = models.PositiveIntegerField()
    profile_name = models.CharField(max_length=100)
    data_limit_mb = models.PositiveIntegerField(null=True, blank=True)
    time_limit_hours = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    # 🚀 Add these properties to connect to your plans.html
    @property
    def data_gb(self):
        if self.data_limit_mb:
            # Matches your template: {{ pkg.data_gb }}
            return self.data_limit_mb / 1024
        return "Unlimited"

    @property
    def time_hours(self):
        # Matches your template: {% if pkg.time_hours == 24 %}
        return self.time_limit_hours

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['price_ksh']


class Payment(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("success", "Success"),
        ("failed", "Failed"),
    ]

    phone = models.CharField(max_length=15)
    package = models.ForeignKey(Package, on_delete=models.CASCADE)
    amount = models.PositiveIntegerField()

    checkout_request_id = models.CharField(max_length=100, blank=True, null=True)
    mpesa_receipt = models.CharField(max_length=50, blank=True, null=True)

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.phone} - {self.status}"


class Voucher(models.Model):
    code = models.CharField(max_length=12, unique=True, default=generate_voucher_code)
    package = models.ForeignKey(Package, on_delete=models.PROTECT)
    payment = models.OneToOneField(Payment, on_delete=models.CASCADE, null=True, blank=True)

    price_paid = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    sold_at = models.DateTimeField(null=True, blank=True)
    activated_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('sold', 'Sold'),
            ('active', 'Active'),
            ('used', 'Used'),
            ('expired', 'Expired')
        ],
        default='pending'
    )

    def __str__(self):
        return f"{self.code} - {self.package.name} ({self.status})"

    def activate(self):
        if self.status != 'active':
            return False

        self.activated_at = timezone.now()

        if self.package.time_limit_hours:
            self.expires_at = timezone.now() + timedelta(
                hours=self.package.time_limit_hours
            )

        self.status = 'used'
        self.save()
        return True