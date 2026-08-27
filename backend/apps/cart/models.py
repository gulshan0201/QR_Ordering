from django.conf import settings
from django.db import models
from apps.menu.models import MenuItem

class Cart(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                null=True, blank=True, related_name="cart")
    session_id = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"Cart<{self.user or self.session_id}>"
    @property
    def subtotal(self):
        return sum((i.line_total for i in self.items.all()), 0)

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    class Meta: unique_together = ("cart", "menu_item")
    @property
    def line_total(self):
        return self.menu_item.effective_price * self.quantity
