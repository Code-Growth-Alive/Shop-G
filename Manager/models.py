from django.db import models
from django.utils.translation import gettext_lazy as _
from Stock.models import Piece
from main.settings import AUTH_USER_MODEL
import random
import string
from datetime import datetime


class Bill(models.Model):
    customer_name = models.CharField(max_length=255, null=True, blank=True)
    customer_address = models.CharField(max_length=255, null=True, blank=True)
    customer_phone = models.CharField(max_length=255, null=True, blank=True)
    number = models.CharField(max_length=255, null=True, blank=True, unique=True, )
    compt = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True)
    payment_type = models.CharField(max_length=50, choices=[('Cash', 'Cash'), ('Électronique', 'Électronique'), ('Impayée', 'Impayée')], default='Impayée')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Bill #{self.id} - {self.customer_name}"

    def total_price(self):
        return sum(row.total_price() for row in self.billrow_set.all())

    def total_quantity(self):
        return sum(row.quantity for row in self.billrow_set.all())

    def total_items(self):
        return self.billrow_set.count()

    def generate_number(self):
        random_number = ''.join(random.choices(string.digits, k=3))
        date = datetime.now().month
        comptable_initials = ''.join([name[0] for name in (self.compt.username.split() if self.compt else "Unknown")]).upper()
        return f"{random_number}{date}{comptable_initials}"

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = self.generate_number()
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-created_at']

class BillRow(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE, related_name='billrow_set')
    item = models.ForeignKey(Piece, on_delete=models.SET_DEFAULT, related_name='billrow_set', null=True, default=None)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.get_item_name()} x{self.quantity} - Bill"

    def get_item_name(self):
        return self.item.name[:10]

    def total_price(self):
        return self.quantity * self.unit_price
    
    class Meta:
        ordering = ['-bill']
