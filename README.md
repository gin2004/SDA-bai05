# BookStore Microservices — Assignment 05

## Kiến trúc hệ thống

```
                        ┌─────────────────────────────────────────────────────────────────────┐
                        │                       API GATEWAY :8000                             │
                        │      (Proxy + Route tất cả requests đến đúng service)               │
                        └──────────────────────────────┬──────────────────────────────────────┘
                                                       │
           ┌───────────┬───────────┬───────────┬───────┴───────┬───────────┬───────────┐
           ▼           ▼           ▼           ▼               ▼           ▼           ▼
     staff :8001  manager :8002  customer :8003  catalog :8004  book :8005  cart :8006  ...
           │                         │                           │           │
           │                         └──── auto create cart ─────────────────►
           │                                                     │
           └──── manage books ────────────────────────────────────►
                                                                 │
                                               ┌─────────────────┴──────────────────────┐
                                          order :8007 ──► pay :8009  ──► ship :8008
                                               │
                                     comment-rate :8010
                                               │
                                     recommender :8011
```

## 12 Services

| Service                | Port | Mô tả                                          |
| ---------------------- | ---- | ---------------------------------------------- |
| api-gateway            | 8000 | Routing & proxy tất cả requests                |
| staff-service          | 8001 | Quản lý nhân viên, xác thực staff              |
| manager-service        | 8002 | Quản lý cấp cao, xác thực manager              |
| customer-service       | 8003 | Đăng ký/đăng nhập khách hàng, tự động tạo cart |
| catalog-service        | 8004 | Quản lý danh mục (category) sách               |
| book-service           | 8005 | CRUD sách, quản lý tồn kho                     |
| cart-service           | 8006 | Giỏ hàng, thêm/sửa/xóa item                    |
| order-service          | 8007 | Đặt hàng, kích hoạt thanh toán & vận chuyển    |
| ship-service           | 8008 | Phương thức vận chuyển, theo dõi đơn hàng      |
| pay-service            | 8009 | Phương thức thanh toán, xử lý payment          |
| comment-rate-service   | 8010 | Đánh giá & bình luận sách                      |
| recommender-ai-service | 8011 | Gợi ý sách dựa trên lịch sử                    |

## Luồng nghiệp vụ chính

### 1. Khách hàng đăng ký → Tự động tạo giỏ hàng

```
POST /api/customers/register/
  → customer-service tạo Customer
  → customer-service gọi cart-service: POST /api/carts/
  → Trả về { customer, cart_id, token }
```

### 2. Nhân viên quản lý sách

```
POST /api/staff/login/       → Lấy token
POST /api/books/             → Tạo sách mới  (cần token staff)
PUT  /api/books/{id}/        → Cập nhật sách (cần token staff)
DELETE /api/books/{id}/      → Xóa sách      (cần token staff)
```

### 3. Khách hàng thêm sách vào giỏ

```
GET  /api/carts/customer/{customer_id}/    → Xem giỏ hàng
POST /api/carts/{cart_id}/items/           → Thêm sách vào giỏ
PUT  /api/carts/{cart_id}/items/{id}/      → Cập nhật số lượng
DELETE /api/carts/{cart_id}/items/{id}/    → Xóa item khỏi giỏ
```

### 4. Đặt hàng → Thanh toán + Vận chuyển

```
POST /api/orders/
  Body: { cart_id, customer_id, payment_method_id, shipping_method_id, shipping_address }
  → order-service tạo Order từ cart
  → order-service gọi pay-service: POST /api/payments/
  → order-service gọi ship-service: POST /api/shipments/
  → Trả về { order, payment, shipment }
```

### 5. Đánh giá sách

```
POST /api/ratings/
  Body: { customer_id, book_id, rating(1-5), comment }
```

### 6. Gợi ý sách

```
GET /api/recommendations/{customer_id}/
  → recommender-ai-service lấy lịch sử mua hàng + đánh giá
  → Trả về danh sách book_id gợi ý
```

## Chạy với Docker Compose

```bash
# Build và khởi động tất cả services
docker-compose up --build

# Chỉ chạy một số service
docker-compose up api-gateway customer-service cart-service book-service

# Dừng tất cả
docker-compose down

# Xem logs
docker-compose logs -f <service-name>
```

## Chạy local (không Docker)

```bash
# Cài dependencies cho từng service
cd staff-service && pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8001

# Tương tự cho các service khác với port tương ứng
```

## API Endpoints qua Gateway (port 8000)

```
# Auth
POST   /api/staff/login/
POST   /api/staff/register/
POST   /api/managers/login/
POST   /api/managers/register/
POST   /api/customers/register/
POST   /api/customers/login/

# Catalog
GET    /api/catalog/
POST   /api/catalog/

# Books
GET    /api/books/
POST   /api/books/
GET    /api/books/{id}/
PUT    /api/books/{id}/
DELETE /api/books/{id}/

# Cart
GET    /api/carts/customer/{customer_id}/
POST   /api/carts/{cart_id}/items/
PUT    /api/carts/{cart_id}/items/{item_id}/
DELETE /api/carts/{cart_id}/items/{item_id}/

# Shipping Methods
GET    /api/shipping-methods/

# Payment Methods
GET    /api/payment-methods/

# Orders
POST   /api/orders/
GET    /api/orders/{id}/
GET    /api/orders/customer/{customer_id}/

# Ratings
POST   /api/ratings/
GET    /api/ratings/book/{book_id}/

# Recommendations
GET    /api/recommendations/{customer_id}/
```
