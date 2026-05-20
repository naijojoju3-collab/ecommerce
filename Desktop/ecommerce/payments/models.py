from django.db import models

from orders.models import Order


class Payment(models.Model):
    PROVIDER_RAZORPAY = "razorpay"
    PROVIDER_STRIPE = "stripe"
    STATUS_CREATED = "created"
    STATUS_SUCCESS = "success"
    STATUS_FAILED = "failed"

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="payment")
    provider = models.CharField(max_length=20, choices=[(PROVIDER_RAZORPAY, "Razorpay"), (PROVIDER_STRIPE, "Stripe")])
    provider_reference = models.CharField(max_length=120, blank=True)
    status = models.CharField(
        max_length=20,
        choices=[(STATUS_CREATED, "Created"), (STATUS_SUCCESS, "Success"), (STATUS_FAILED, "Failed")],
        default=STATUS_CREATED,
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.provider} payment for {self.order_id}"

# Create your models here.
