from django.db import models
from apps.suppliers.models import Supplier
class InventoryItem(models.Model):
    name = models.CharField(max_length=120)
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    unit = models.CharField(max_length=20, default="kg")
    purchase_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    low_stock_threshold = models.DecimalField(max_digits=10, decimal_places=2, default=5)
    class Meta: ordering = ["name"]
    def __str__(self): return self.name
    @property
    def is_low_stock(self): return self.quantity <= self.low_stock_threshold
