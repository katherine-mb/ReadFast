from django.contrib.auth.models import User
from django.db import models

from catalogue.models import Item


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    created_at = models.DateTimeField(auto_now_add=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    # The ReadFast Plus 10% discount, stored so the order history shows it
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Order #{self.id} by {self.user.username}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="order_items")
    # SET_NULL so deleting a product from the shop doesn't delete old orders
    item = models.ForeignKey(
        Item, on_delete=models.SET_NULL, null=True, related_name="order_items"
    )
    # Copied at checkout so the order stays correct if the product changes later
    title_at_purchase = models.CharField(max_length=200)
    price_at_purchase = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.title_at_purchase}"