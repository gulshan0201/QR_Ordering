from django.db import models
from apps.categories.models import Category
class MenuItem(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="items")
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    offer_price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    prep_time = models.PositiveIntegerField(default=15, help_text="minutes")
    ingredients = models.TextField(blank=True)
    calories = models.PositiveIntegerField(null=True, blank=True)
    is_veg = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    image = models.ImageField(upload_to="menu/", blank=True, null=True)
    image_url = models.URLField(blank=True, help_text="External image link (used if no uploaded image)")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["name"]
    def __str__(self): return self.name
    @property
    def effective_price(self):
        return self.offer_price if self.offer_price is not None else self.price
