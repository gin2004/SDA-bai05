from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer, CartItemAddSerializer, CartItemUpdateSerializer


class CartListCreateView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        carts = Cart.objects.all()
        return Response(CartSerializer(carts, many=True).data)

    def post(self, request):
        customer_id = request.data.get('customer_id')
        if not customer_id:
            return Response({'error': 'customer_id is required'}, status=status.HTTP_400_BAD_REQUEST)
        cart, created = Cart.objects.get_or_create(customer_id=customer_id)
        code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(CartSerializer(cart).data, status=code)


@api_view(['GET'])
def cart_by_customer(request, customer_id):
    cart = get_object_or_404(Cart, customer_id=customer_id)
    return Response(CartSerializer(cart).data)


class CartDetailView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        cart = get_object_or_404(Cart, pk=pk)
        return Response(CartSerializer(cart).data)

    def delete(self, request, pk):
        cart = get_object_or_404(Cart, pk=pk)
        cart.items.all().delete()
        return Response({'message': 'Cart cleared'})


class CartItemListCreateView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, cart_pk):
        cart = get_object_or_404(Cart, pk=cart_pk)
        items = cart.items.all()
        return Response(CartItemSerializer(items, many=True).data)

    def post(self, request, cart_pk):
        cart = get_object_or_404(Cart, pk=cart_pk)
        serializer = CartItemAddSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            book_id=data['book_id'],
            defaults={
                'book_title': data.get('book_title', ''),
                'unit_price': data['unit_price'],
                'quantity': data['quantity'],
            }
        )
        if not created:
            item.quantity += data['quantity']
            item.save(update_fields=['quantity'])

        code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(CartItemSerializer(item).data, status=code)


class CartItemDetailView(APIView):
    permission_classes = [AllowAny]

    def put(self, request, cart_pk, item_pk):
        get_object_or_404(Cart, pk=cart_pk)
        item = get_object_or_404(CartItem, pk=item_pk, cart_id=cart_pk)
        serializer = CartItemUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item.quantity = serializer.validated_data['quantity']
        item.save(update_fields=['quantity'])
        return Response(CartItemSerializer(item).data)

    def delete(self, request, cart_pk, item_pk):
        get_object_or_404(Cart, pk=cart_pk)
        item = get_object_or_404(CartItem, pk=item_pk, cart_id=cart_pk)
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
