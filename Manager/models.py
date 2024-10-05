from django.db import models
from django.utils.translation import gettext_lazy as _
from Stock.models import Piece
from main.settings import AUTH_USER_MODEL
import random
import string
from datetime import datetime


class Bill(models.Model):
    customer_name = models.CharField(max_length=255, null=True, blank=True)
    number = models.CharField(max_length=255, null=True, blank=True)
    compt = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.SET_NULL, blank=True, null=True)
    validation = models.BooleanField(default=False)
    payement_type = models.CharField(max_length=50, choices=[('cash', 'Cash'), ('electronique', 'Électronique')], default='cash')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Bill #{self.id} - {self.customer_name}"

    def total_price(self):
        return sum(row.total_price() for row in self.billrow_set.all())

    def validate_bill(self):
        """Mark the bill as validated and save it."""
        self.validation = True
        self.save()

    def total_quantity(self):
        """Get the total quantity of items in the bill."""
        return sum(row.quantity for row in self.billrow_set.all())

    def total_items(self):
        """Get the total number of unique items in the bill."""
        return self.billrow_set.count()

    def generate_number(self):
        """Generate a unique bill number."""
        random_number = ''.join(random.choices(string.digits, k=5))
        date_str = datetime.now().strftime('%Y%m%d')
        comptable_initials = ''.join([name[0] for name in (self.compt.username.split() if self.compt else "Unknown")]).upper()
        return f"{random_number}{date_str}{comptable_initials}"

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = self.generate_number()
        super().save(*args, **kwargs)


class BillRow(models.Model):
    bill = models.ForeignKey(Bill, on_delete=models.CASCADE)
    item = models.ForeignKey(Piece, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    def __str__(self):
        return f"{self.get_item_name()} x{self.quantity} - Bill #{self.bill.id}"

    def get_item_name(self):
        """Get the shortened item name."""
        return self.item.name[:10]

    def unit_price(self):
        """Get the unit price from the associated item."""
        return self.item.price

    def total_price(self):
        """Calculate the total price for this row."""
        return self.quantity * self.unit_price
