from django.conf import settings
from django.db import models

from catalog.models import Product


class CartItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cart_items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "product")

    @property
    def line_total(self):
        return self.product.selling_price * self.quantity

    def __str__(self):
        return f"{self.user} - {self.product} x {self.quantity}"

# Create your models here.
