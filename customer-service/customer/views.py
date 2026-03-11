import logging
import requests
from django.conf import settings
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from .models import Customer
from .serializers import CustomerSerializer, CustomerCreateSerializer, CustomerUpdateSerializer, LoginSerializer

logger = logging.getLogger(__name__)


def _create_cart_for_customer(customer_id: int) -> dict | None:
    """
    Gọi cart-service để tự động tạo giỏ hàng khi khách hàng đăng ký.
    """
    cart_service_url = getattr(settings, 'CART_SERVICE_URL', 'http://localhost:8006')
    try:
        response = requests.post(
            f"{cart_service_url}/api/carts/",
            json={'customer_id': customer_id},
            timeout=5
        )
        if response.status_code == 201:
            return response.json()
    except requests.RequestException as exc:
        logger.warning("Could not create cart for customer %s: %s", customer_id, exc)
    return None


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    Đăng ký khách hàng mới và tự động tạo giỏ hàng.
    """
    serializer = CustomerCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    customer = serializer.save()

    # Tự động tạo giỏ hàng tại cart-service
    cart_data = _create_cart_for_customer(customer.id)
    if cart_data:
        customer.cart_id = cart_data.get('id')
        customer.save(update_fields=['cart_id'])

    token, _ = Token.objects.get_or_create(user=customer)
    return Response({
        'token': token.key,
        'customer': CustomerSerializer(customer).data,
        'cart': cart_data,
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = authenticate(
        username=serializer.validated_data['username'],
        password=serializer.validated_data['password']
    )
    if not user:
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({
        'token': token.key,
        'customer': CustomerSerializer(user).data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me(request):
    return Response(CustomerSerializer(request.user).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    request.user.auth_token.delete()
    return Response({'message': 'Logged out successfully'})


class CustomerListView(generics.ListAPIView):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]


class CustomerDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Customer.objects.all()
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return CustomerUpdateSerializer
        return CustomerSerializer
