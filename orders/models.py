# orders/models.py

from django.db import models
from django.conf import settings


class Order(models.Model):
    """Order for musical instruments"""

    STATUS_CHOICES = [
        ('pending', 'Pending - በመጠባበቅ ላይ'),
        ('confirmed', 'Confirmed - ተረጋግጧል'),
        ('processing', 'Processing - በሂደት ላይ'),
        ('shipped', 'Shipped - ተልኳል'),
        ('delivered', 'Delivered - ደርሷል'),
        ('cancelled', 'Cancelled - ተሰርዟል'),
    ]

    PAYMENT_CHOICES = [
        ('telebirr', 'TeleBirr'),
        ('cbe', 'CBE Birr'),
        ('bank_transfer', 'Bank Transfer'),
        ('western_union', 'Western Union'),
        ('paypal', 'PayPal'),
        ('cash', 'Cash on Delivery'),
    ]

    CONTACT_METHOD_CHOICES = [
        ('phone', 'Phone - ስልክ'),
        ('whatsapp', 'WhatsApp'),
        ('telegram', 'Telegram'),
        ('imo', 'Imo'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='orders', null=True, blank=True
    )
    # Guest order info
    guest_name = models.CharField(max_length=200, blank=True)
    guest_phone = models.CharField(max_length=20, blank=True)
    guest_email = models.EmailField(blank=True)

    order_number = models.CharField(max_length=20, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Shipping details
    shipping_country = models.ForeignKey(
        'shipping.ShippingCountry', on_delete=models.SET_NULL,
        null=True, blank=True
    )
    shipping_address = models.TextField()
    shipping_city = models.CharField(max_length=100)

    # Contact preference
    preferred_contact = models.CharField(
        max_length=20, choices=CONTACT_METHOD_CHOICES, default='phone'
    )
    contact_number = models.CharField(max_length=20)

    # Payment
    payment_method = models.CharField(
        max_length=20, choices=PAYMENT_CHOICES, default='telebirr'
    )
    is_paid = models.BooleanField(default=False)

    # Teaching enrollment (if ordering teaching service)
    is_teaching_order = models.BooleanField(default=False)
    is_group_discount = models.BooleanField(default=False)

    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order {self.order_number}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            import uuid
            self.order_number = f"ETM-{uuid.uuid4().hex[:8].upper()}"
        # Calculate total
        self.total = self.subtotal + self.shipping_cost - self.discount_amount
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    """Individual items in an order"""

    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name='items'
    )
    product = models.ForeignKey(
        'products.Product', on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        self.total = self.price * self.quantity
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.quantity}x {self.product.name}"