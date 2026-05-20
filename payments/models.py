from django.db import models

from orders.models import Order


class Payment(models.Model):
    PROVIDERS = [
        ('stripe', 'Stripe'),
        ('razorpay', 'Razorpay'),
        ('cod', 'Cash on Delivery'),
    ]
    STATUSES = [
        ('created', 'Created'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='payment')
    provider = models.CharField(max_length=20, choices=PROVIDERS, default='cod')
    status = models.CharField(max_length=20, choices=STATUSES, default='created')
    transaction_id = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.provider} payment for order #{self.order_id}'

# Create your models here.
