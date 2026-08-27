import random
from decimal import Decimal
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from .models import Order, OrderItem

# Very small demo coupon table
COUPONS = {"WELCOME10": Decimal("0.10"), "FLAT50": Decimal("50")}

def _apply_coupon(code, subtotal):
    if not code or code not in COUPONS:
        return Decimal("0")
    val = COUPONS[code]
    return (subtotal * val) if val < 1 else min(val, subtotal)

@transaction.atomic
def checkout(cart, user, order_type, table=None, coupon=""):
    """One coherent operation: build order, tax, coupon, table, loyalty, notify."""
    items = list(cart.items.select_related("menu_item").all())
    if not items:
        raise ValueError("Cart is empty.")

    order_number = f"ORD{timezone.now():%y%m%d}{random.randint(1000, 9999)}"
    subtotal = sum((i.menu_item.effective_price * i.quantity for i in items), Decimal("0"))
    discount = _apply_coupon(coupon, subtotal)
    taxable = subtotal - discount
    tax = (taxable * Decimal(str(settings.GST_RATE))).quantize(Decimal("0.01"))
    total = (taxable + tax).quantize(Decimal("0.01"))

    order = Order.objects.create(
        order_number=order_number, customer=user if user.is_authenticated else None,
        table=table, order_type=order_type, subtotal=subtotal, discount=discount,
        tax=tax, total=total, coupon=coupon)

    for i in items:
        OrderItem.objects.create(
            order=order, menu_item=i.menu_item, name=i.menu_item.name,
            unit_price=i.menu_item.effective_price, quantity=i.quantity)

    # mark table occupied for dine-in
    if order_type == Order.OrderType.DINE_IN and table:
        table.status = table.Status.OCCUPIED
        table.save(update_fields=["status"])

    cart.items.all().delete()  # clear cart

    # staff notification
    from apps.notifications.models import Notification
    Notification.objects.create(kind=Notification.Kind.NEW_ORDER,
                                message=f"New order {order_number} placed.")

    # loyalty points: 1 point per 100 spent
    if user.is_authenticated and hasattr(user, "customer_profile"):
        cp = user.customer_profile
        cp.loyalty_points += int(total // 100)
        cp.save(update_fields=["loyalty_points"])

    return order

def transition(order, new_status):
    """Guarded state change."""
    allowed = Order.TRANSITIONS.get(order.status, set())
    if new_status not in allowed:
        raise ValueError(f"Illegal transition {order.status} -> {new_status}")
    order.status = new_status
    order.save(update_fields=["status"])
    # release table on terminal states
    if new_status in (Order.Status.DELIVERED, Order.Status.CANCELLED) and order.table:
        order.table.status = order.table.Status.AVAILABLE
        order.table.save(update_fields=["status"])
    from apps.notifications.models import Notification
    Notification.objects.create(kind=Notification.Kind.ORDER_UPDATE,
                                message=f"Order {order.order_number} -> {new_status}")
    return order
