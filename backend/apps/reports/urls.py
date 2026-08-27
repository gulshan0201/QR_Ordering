from django.urls import path
from .views import SalesPDFReport, SalesExcelReport
urlpatterns = [
    path("sales/pdf/", SalesPDFReport.as_view()),
    path("sales/excel/", SalesExcelReport.as_view()),
]
