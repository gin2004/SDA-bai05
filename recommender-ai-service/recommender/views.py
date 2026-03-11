"""
Recommender AI Service
======================
Thuật toán gợi ý sách dựa trên:
1. Lịch sử đặt hàng (order-service): các sách khách đã mua
2. Đánh giá (comment-rate-service): các sách khách đã rate cao (>=4)
3. Collaborative filtering đơn giản: tìm những khách khác đã mua
   sách giống → gợi ý sách họ đã mua nhưng khách chưa mua

Không dùng DB riêng vì dữ liệu lấy real-time từ các service khác.
"""
import logging
import requests
from collections import defaultdict
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

logger = logging.getLogger(__name__)


def _safe_get(url, timeout=5):
    try:
        r = requests.get(url, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as exc:
        logger.warning("GET %s failed: %s", url, exc)
        return None


def _get_customer_book_ids(customer_id: int) -> set[int]:
    """Lấy tất cả book_id mà khách đã đặt."""
    data = _safe_get(f"{settings.ORDER_SERVICE_URL}/api/orders/customer/{customer_id}/")
    if not data:
        return set()
    book_ids = set()
    for order in data:
        for item in order.get('items', []):
            book_ids.add(item['book_id'])
    return book_ids


def _get_high_rated_book_ids(customer_id: int, min_rating: int = 4) -> set[int]:
    """Lấy book_id mà khách đã đánh giá cao."""
    data = _safe_get(f"{settings.COMMENT_RATE_SERVICE_URL}/api/ratings/customer/{customer_id}/")
    if not data:
        return set()
    return {r['book_id'] for r in data if r['rating'] >= min_rating}


def _get_all_orders() -> list:
    data = _safe_get(f"{settings.ORDER_SERVICE_URL}/api/orders/list/")
    return data if data else []


def _get_popular_books(exclude_ids: set, limit: int = 5) -> list[int]:
    """Fallback: lấy sách phổ biến nhất dựa trên toàn bộ đơn hàng."""
    all_orders = _get_all_orders()
    book_count = defaultdict(int)
    for order in all_orders:
        for item in order.get('items', []):
            bid = item['book_id']
            if bid not in exclude_ids:
                book_count[bid] += item['quantity']
    sorted_books = sorted(book_count.items(), key=lambda x: x[1], reverse=True)
    return [bid for bid, _ in sorted_books[:limit]]


def _collaborative_filter(customer_id: int, customer_books: set, limit: int = 5) -> list[int]:
    """
    Collaborative filtering đơn giản:
    - Tìm các orders của khách khác có cùng sách
    - Gợi ý sách từ những khách đó mà customer chưa có
    """
    if not customer_books:
        return []

    all_orders = _get_all_orders()
    # Nhóm book_ids theo customer_id từ đơn hàng
    customer_map = defaultdict(set)
    for order in all_orders:
        cid = order['customer_id']
        if cid == customer_id:
            continue
        for item in order.get('items', []):
            customer_map[cid].add(item['book_id'])

    # Tính overlap
    candidate_count = defaultdict(int)
    for cid, books in customer_map.items():
        overlap = len(customer_books & books)
        if overlap > 0:
            new_books = books - customer_books
            for bid in new_books:
                candidate_count[bid] += overlap

    sorted_candidates = sorted(candidate_count.items(), key=lambda x: x[1], reverse=True)
    return [bid for bid, _ in sorted_candidates[:limit]]


@api_view(['GET'])
def recommend(request, customer_id):
    """
    GET /api/recommendations/{customer_id}/
    Trả về danh sách book_id được gợi ý.
    """
    limit = int(request.query_params.get('limit', 10))

    purchased = _get_customer_book_ids(customer_id)
    high_rated = _get_high_rated_book_ids(customer_id)
    known_books = purchased | high_rated

    # Collaborative filtering
    cf_books = _collaborative_filter(customer_id, known_books, limit=limit)

    # Fallback: nếu CF không đủ, bổ sung bằng popular
    if len(cf_books) < limit:
        popular = _get_popular_books(exclude_ids=known_books | set(cf_books), limit=limit - len(cf_books))
        cf_books = cf_books + popular

    return Response({
        'customer_id': customer_id,
        'recommended_book_ids': cf_books[:limit],
        'based_on': {
            'purchased_book_count': len(purchased),
            'highly_rated_book_count': len(high_rated),
        }
    })
