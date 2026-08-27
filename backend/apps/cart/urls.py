from django.urls import path
from .views import CartView, AddToCartView, UpdateCartItemView, MergeCartView
urlpatterns = [
    path("", CartView.as_view()),
    path("add/", AddToCartView.as_view()),
    path("items/<int:pk>/", UpdateCartItemView.as_view()),
    path("merge/", MergeCartView.as_view()),
]
