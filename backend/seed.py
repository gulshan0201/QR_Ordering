"""Seed RestoMax with representative demo data.  Run: python manage.py shell < seed.py"""
import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
try:
    django.setup()
except Exception:
    pass

from apps.accounts.models import User
from apps.categories.models import Category
from apps.menu.models import MenuItem
from apps.tables.models import Table
from apps.suppliers.models import Supplier
from apps.inventory.models import InventoryItem

# --- staff + customer accounts (one per role) ---
staff = [
    ("admin@restomax.dev", User.Role.ADMIN, "Aarav", "Admin"),
    ("manager@restomax.dev", User.Role.MANAGER, "Meera", "Manager"),
    ("chef@restomax.dev", User.Role.CHEF, "Chetan", "Chef"),
    ("waiter@restomax.dev", User.Role.WAITER, "Wasim", "Waiter"),
    ("cashier@restomax.dev", User.Role.CASHIER, "Kavya", "Cashier"),
    ("customer@restomax.dev", User.Role.CUSTOMER, "Ravi", "Kumar"),
]
for email, role, fn, ln in staff:
    u, created = User.objects.get_or_create(
        email=email, defaults={"role": role, "first_name": fn, "last_name": ln, "phone": None})
    if created:
        u.set_password("Passw0rd!")
        if role == User.Role.ADMIN:
            u.is_staff = u.is_superuser = True
        u.save()
print(f"Users: {User.objects.count()}")

# --- categories + menu ---
cats = {}
for name, desc in [("Starters", "Begin the meal"), ("Main Course", "Hearty mains"),
                   ("Breads", "Fresh from tandoor"), ("Beverages", "Drinks"),
                   ("Desserts", "Sweet endings")]:
    cats[name], _ = Category.objects.get_or_create(name=name, defaults={"description": desc})

menu = [
    # (category, name, price, offer, veg, prep, image_url, available)
    ("Starters", "Paneer Tikka", 220, 199, True, 12,
     "https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?w=500", True),
    ("Starters", "Chicken 65", 260, None, False, 15,
     "https://images.unsplash.com/photo-1610057099443-fde8c4d50f91?w=500", True),
    ("Main Course", "Paneer Butter Masala", 280, 249, True, 20,
     "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=500", True),
    ("Main Course", "Butter Chicken", 340, None, False, 22,
     "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=500", True),
    ("Main Course", "Veg Biryani", 240, 219, True, 25,
     "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=500", True),
    ("Breads", "Butter Naan", 45, None, True, 6,
     "https://images.unsplash.com/photo-1626074353765-517a681e40be?w=500", True),
    ("Breads", "Garlic Naan", 60, None, True, 7,
     "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=500", True),
    ("Beverages", "Masala Chai", 40, None, True, 5,
     "https://images.unsplash.com/photo-1571934811356-5cc061b6821f?w=500", True),
    ("Beverages", "Fresh Lime Soda", 70, 60, True, 4,
     "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?w=500", True),
    ("Desserts", "Gulab Jamun", 90, None, True, 3,
     "https://images.unsplash.com/photo-1601303516361-2b0efb6dfb84?w=500", False),
]
for cat, name, price, offer, veg, prep, img, avail in menu:
    obj, _ = MenuItem.objects.get_or_create(
        name=name,
        defaults=dict(category=cats[cat], price=price, offer_price=offer,
                      is_veg=veg, prep_time=prep, rating=4.3,
                      image_url=img, is_available=avail))
    # upsert display fields so re-running seed refreshes images/availability
    obj.category = cats[cat]; obj.price = price; obj.offer_price = offer
    obj.is_veg = veg; obj.prep_time = prep; obj.rating = 4.3
    obj.image_url = img; obj.is_available = avail
    obj.save()
print(f"Menu items: {MenuItem.objects.count()}")

# --- tables (QR auto-generated on save) ---
for n in range(1, 9):
    Table.objects.get_or_create(number=n, defaults={"capacity": 2 + (n % 4) * 2})
print(f"Tables: {Table.objects.count()}")

# --- suppliers + inventory ---
sup, _ = Supplier.objects.get_or_create(name="FreshFarm Supplies",
        defaults={"contact_person": "Suresh", "phone": "9000000000"})
for name, qty, unit, thr in [("Paneer", 3, "kg", 5), ("Chicken", 12, "kg", 8),
                             ("Basmati Rice", 40, "kg", 15), ("Milk", 4, "l", 10)]:
    InventoryItem.objects.get_or_create(name=name,
        defaults=dict(supplier=sup, quantity=qty, unit=unit, low_stock_threshold=thr))
print(f"Inventory: {InventoryItem.objects.count()}")
print("Seed complete. Login with any *@restomax.dev / Passw0rd!")
