from .models import Cart, CartItem

def get_or_create_cart(request):
    """Dual-mode: DB cart for authenticated users, session-keyed cart for guests."""
    if request.user and request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart
    sid = request.headers.get("X-Session-ID")
    if not sid:
        return None
    cart, _ = Cart.objects.get_or_create(session_id=sid, user__isnull=True)
    return cart

def merge_guest_cart(user, session_id):
    """On login, merge the guest cart into the user cart, summing quantities."""
    if not session_id:
        return
    try:
        guest = Cart.objects.get(session_id=session_id, user__isnull=True)
    except Cart.DoesNotExist:
        return
    user_cart, _ = Cart.objects.get_or_create(user=user)
    for gi in guest.items.all():
        ui, created = CartItem.objects.get_or_create(
            cart=user_cart, menu_item=gi.menu_item,
            defaults={"quantity": gi.quantity})
        if not created:
            ui.quantity += gi.quantity
            ui.save()
    guest.delete()
