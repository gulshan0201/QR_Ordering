from datetime import timedelta
from django.db.models import Sum, Count, F
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView
from apps.accounts.permissions import IsAdminOrManager
from apps.orders.models import Order, OrderItem
from apps.menu.models import MenuItem
from apps.inventory.models import InventoryItem

class DashboardView(APIView):
    permission_classes = [IsAdminOrManager]
    def get(self, request):
        orders = Order.objects.all()
        paid = orders.filter(payment_status=Order.PaymentStatus.PAID)
        today = timezone.now().date()

        # 9 KPIs
        kpis = {
            "total_orders": orders.count(),
            "total_revenue": float(paid.aggregate(s=Sum("total"))["s"] or 0),
            "pending_orders": orders.filter(status=Order.Status.PENDING).count(),
            "completed_orders": orders.filter(status=Order.Status.DELIVERED).count(),
            "cancelled_orders": orders.filter(status=Order.Status.CANCELLED).count(),
            "todays_orders": orders.filter(created_at__date=today).count(),
            "todays_revenue": float(paid.filter(created_at__date=today).aggregate(s=Sum("total"))["s"] or 0),
            "menu_items": MenuItem.objects.count(),
            "avg_order_value": float(paid.aggregate(a=Sum("total"))["a"] or 0) / (paid.count() or 1),
        }

        # status distribution
        status_dist = {row["status"]: row["c"] for row in
                       orders.values("status").annotate(c=Count("id"))}

        # low-stock alerts
        low_stock = [{"name": i.name, "quantity": float(i.quantity), "unit": i.unit}
                     for i in InventoryItem.objects.all() if i.is_low_stock]

        # top 5 best-sellers
        best = (OrderItem.objects.values("name")
                .annotate(qty=Sum("quantity")).order_by("-qty")[:5])
        best_sellers = [{"name": b["name"], "qty": b["qty"]} for b in best]

        # rolling 7-day revenue
        series = []
        for d in range(6, -1, -1):
            day = today - timedelta(days=d)
            rev = paid.filter(created_at__date=day).aggregate(s=Sum("total"))["s"] or 0
            series.append({"date": day.isoformat(), "revenue": float(rev)})

        return Response({
            "kpis": kpis, "status_distribution": status_dist,
            "low_stock_alerts": low_stock, "best_sellers": best_sellers,
            "revenue_series": series,
        })
