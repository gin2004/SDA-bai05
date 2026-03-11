"""
API Gateway — Reverse Proxy / Router
=====================================
Tất cả requests đến :8000/api/... được forward đến service tương ứng.
Headers gốc (Authorization, Content-Type...) được giữ nguyên để
các service downstream có thể xác thực token.
"""
import logging
import requests
from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status as drf_status
from django.http import StreamingHttpResponse

logger = logging.getLogger(__name__)

# Mỗi prefix ánh xạ đến base URL của service
ROUTE_MAP = [
    ('staff/', settings.STAFF_SERVICE_URL + '/api/staff/'),
    ('managers/', settings.MANAGER_SERVICE_URL + '/api/managers/'),
    ('customers/', settings.CUSTOMER_SERVICE_URL + '/api/customers/'),
    ('catalog/', settings.CATALOG_SERVICE_URL + '/api/catalog/'),
    ('books/', settings.BOOK_SERVICE_URL + '/api/books/'),
    ('carts/', settings.CART_SERVICE_URL + '/api/carts/'),
    ('orders/', settings.ORDER_SERVICE_URL + '/api/orders/'),
    ('shipments/', settings.SHIP_SERVICE_URL + '/api/shipments/'),
    ('shipping-methods/', settings.SHIP_SERVICE_URL + '/api/shipping-methods/'),
    ('payments/', settings.PAY_SERVICE_URL + '/api/payments/'),
    ('payment-methods/', settings.PAY_SERVICE_URL + '/api/payment-methods/'),
    ('ratings/', settings.COMMENT_RATE_SERVICE_URL + '/api/ratings/'),
    ('recommendations/', settings.RECOMMENDER_SERVICE_URL + '/api/recommendations/'),
]


def _proxy(request, downstream_url: str):
    """Proxy request → downstream service, return response."""
    # Forward headers but strip host
    headers = {
        key: value
        for key, value in request.headers.items()
        if key.lower() not in ('host', 'content-length')
    }

    try:
        resp = requests.request(
            method=request.method,
            url=downstream_url,
            headers=headers,
            params=request.GET,
            data=request.body,
            timeout=10,
            allow_redirects=False,
        )
    except requests.ConnectionError:  
        return Response({'error': 'Service unavailable'}, status=drf_status.HTTP_503_SERVICE_UNAVAILABLE)
    except requests.Timeout:
        return Response({'error': 'Service timeout'}, status=drf_status.HTTP_504_GATEWAY_TIMEOUT)

    # Try JSON, fall back to raw text
    try:
        body = resp.json()
    except ValueError:
        body = resp.text

    return Response(body, status=resp.status_code)


@api_view(['GET', 'POST', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([AllowAny])
def proxy_view(request, path=''):
    """
    Single catch-all proxy view. Matches /api/<prefix><rest_of_path>.
    """
    for prefix, base_url in ROUTE_MAP:
        if path.startswith(prefix):
            suffix = path[len(prefix):]
            # Trailing slash normalisation
            if suffix and not suffix.endswith('/'):
                suffix += '/'
            downstream_url = base_url + suffix
            logger.info("GATEWAY %s %s → %s", request.method, path, downstream_url)
            return _proxy(request, downstream_url)

    return Response(
        {'error': f"No route found for path: /api/{path}"},
        status=drf_status.HTTP_404_NOT_FOUND,
    )
