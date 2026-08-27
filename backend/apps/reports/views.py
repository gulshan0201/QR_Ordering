import io
from datetime import timedelta
from django.db.models import Sum
from django.http import HttpResponse
from django.utils import timezone
from rest_framework.views import APIView
from apps.accounts.permissions import IsManager, IsAdminOrManager
from apps.orders.models import Order

def _period_orders(period):
    today = timezone.now().date()
    start = {"daily": today, "weekly": today - timedelta(days=7),
             "monthly": today - timedelta(days=30)}.get(period, today)
    return Order.objects.filter(payment_status=Order.PaymentStatus.PAID,
                                created_at__date__gte=start), start, today

class SalesPDFReport(APIView):
    permission_classes = [IsAdminOrManager]
    def get(self, request):
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table as RLTable, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        period = request.query_params.get("period", "daily")
        orders, start, end = _period_orders(period)
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4)
        styles = getSampleStyleSheet()
        elems = [Paragraph(f"RestoMax Sales Report ({period})", styles["Title"]),
                 Paragraph(f"{start} to {end}", styles["Normal"]), Spacer(1, 12)]
        data = [["Order #", "Type", "Status", "Total (Rs)"]]
        for o in orders[:200]:
            data.append([o.order_number, o.order_type, o.status, f"{o.total}"])
        total = orders.aggregate(s=Sum("total"))["s"] or 0
        data.append(["", "", "TOTAL", f"{total}"])
        t = RLTable(data, colWidths=[130, 90, 90, 90])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#fde68a")),
        ]))
        elems.append(t)
        doc.build(elems)
        buf.seek(0)
        resp = HttpResponse(buf, content_type="application/pdf")
        resp["Content-Disposition"] = f'attachment; filename="sales_{period}.pdf"'
        return resp

class SalesExcelReport(APIView):
    permission_classes = [IsAdminOrManager]
    def get(self, request):
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        period = request.query_params.get("period", "daily")
        orders, start, end = _period_orders(period)
        wb = Workbook(); ws = wb.active; ws.title = "Sales"
        headers = ["Order #", "Type", "Status", "Payment", "Total"]
        ws.append(headers)
        fill = PatternFill("solid", fgColor="1F2937")
        for c in ws[1]:
            c.font = Font(color="FFFFFF", bold=True); c.fill = fill
        for o in orders[:1000]:
            ws.append([o.order_number, o.order_type, o.status, o.payment_status, float(o.total)])
        total = orders.aggregate(s=Sum("total"))["s"] or 0
        ws.append(["", "", "", "TOTAL", float(total)])
        buf = io.BytesIO(); wb.save(buf); buf.seek(0)
        resp = HttpResponse(buf,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        resp["Content-Disposition"] = f'attachment; filename="sales_{period}.xlsx"'
        return resp
