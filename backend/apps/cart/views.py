from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import CartItem
from .serializers import CartSerializer
from .services import get_or_create_cart, merge_guest_cart

class CartView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        cart = get_or_create_cart(request)
        if cart is None:
            return Response({"detail": "Provide X-Session-ID header for guest cart."}, status=400)
        return Response(CartSerializer(cart).data)

class AddToCartView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        cart = get_or_create_cart(request)
        if cart is None:
            return Response({"detail": "Provide X-Session-ID header."}, status=400)
        item_id = request.data.get("menu_item")
        qty = int(request.data.get("quantity", 1))
        obj, created = CartItem.objects.get_or_create(
            cart=cart, menu_item_id=item_id, defaults={"quantity": qty})
        if not created:
            obj.quantity += qty
            obj.save()
        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)

class UpdateCartItemView(APIView):
    permission_classes = [AllowAny]
    def patch(self, request, pk):
        cart = get_or_create_cart(request)
        try:
            item = cart.items.get(pk=pk)
        except CartItem.DoesNotExist:
            return Response({"detail": "Not found."}, status=404)
        qty = int(request.data.get("quantity", 1))
        if qty <= 0:
            item.delete()
        else:
            item.quantity = qty
            item.save()
        return Response(CartSerializer(cart).data)
    def delete(self, request, pk):
        cart = get_or_create_cart(request)
        cart.items.filter(pk=pk).delete()
        return Response(CartSerializer(cart).data)

class MergeCartView(APIView):
    def post(self, request):
        merge_guest_cart(request.user, request.data.get("session_id"))
        from .models import Cart
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return Response(CartSerializer(cart).data)
