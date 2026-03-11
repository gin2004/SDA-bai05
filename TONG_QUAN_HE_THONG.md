# Tổng quan hệ thống BookStore Microservices

## 1. Kiến trúc tổng thể

```
Trình duyệt (localhost:3000)
        │
        ▼
┌───────────────┐
│   Frontend    │  nginx phục vụ HTML/CSS/JS tĩnh
│  (port 3000)  │
└───────┬───────┘
        │ HTTP /api/*
        ▼
┌───────────────┐
│  API Gateway  │  Django – nhận toàn bộ request, proxy đến đúng service
│  (port 8000)  │  (không có DB, không xác thực – chỉ forward)
└───────┬───────┘
        │ HTTP nội bộ (Docker network)
        ▼
┌─────────────────────────────────────────────────────────────┐
│                     11 Microservices                        │
│  staff(8001) │ manager(8002) │ customer(8003) │ catalog(8004)│
│  book(8005) │ cart(8006) │ order(8007) │ ship(8008)          │
│  pay(8009) │ comment-rate(8010) │ recommender-ai(8011)       │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Cơ sở dữ liệu

**Mỗi service dùng một file SQLite riêng biệt** — không có server DB trung tâm.

| Service                | File DB                | Volume Docker       |
| ---------------------- | ---------------------- | ------------------- |
| staff-service          | `/app/data/db.sqlite3` | `staff_data`        |
| manager-service        | `/app/data/db.sqlite3` | `manager_data`      |
| customer-service       | `/app/data/db.sqlite3` | `customer_data`     |
| catalog-service        | `/app/data/db.sqlite3` | `catalog_data`      |
| book-service           | `/app/data/db.sqlite3` | `book_data`         |
| cart-service           | `/app/data/db.sqlite3` | `cart_data`         |
| order-service          | `/app/data/db.sqlite3` | `order_data`        |
| ship-service           | `/app/data/db.sqlite3` | `ship_data`         |
| pay-service            | `/app/data/db.sqlite3` | `pay_data`          |
| comment-rate-service   | `/app/data/db.sqlite3` | `comment_rate_data` |
| recommender-ai-service | Không có DB            | `recommender_data`  |

> **Lưu ý:** Dữ liệu được **giữ lại giữa các lần restart** nhờ Docker volumes.  
> Chạy `docker-compose down -v` sẽ **xóa toàn bộ dữ liệu**.

---

## 3. Vai trò từng service

### 🔐 staff-service (8001)

- Quản lý tài khoản nhân viên (`Staff` model – AbstractBaseUser)
- Xác thực bằng Token (DRF authtoken)
- Endpoints: `POST /staff/register/`, `POST /staff/login/`, `GET /staff/me/`

### 🏢 manager-service (8002)

- Quản lý tài khoản quản lý cấp cao (`Manager` model)
- Có 3 level: `manager`, `senior_manager`, `director`
- Endpoints tương tự staff

### 👤 customer-service (8003)

- Đăng ký / đăng nhập khách hàng (`Customer` model)
- Tự động tạo giỏ hàng khi đăng ký (gọi cart-service)
- Endpoints: `POST /customers/register/`, `POST /customers/login/`

### 📂 catalog-service (8004)

- Quản lý danh mục sách (`Category` model)
- Không yêu cầu xác thực (AllowAny)
- Endpoints: `GET/POST /catalog/`, `GET/PUT/DELETE /catalog/<id>/`

### 📚 book-service (8005)

- Quản lý sách (`Book` model)
- Lưu `category_id` (số nguyên, không FK thực sự – loosely coupled)
- Endpoints: `GET /books/`, `POST /books/`, `PUT/DELETE /books/<id>/`

### 🛒 cart-service (8006)

- Quản lý giỏ hàng (`Cart` + `CartItem`)
- Mỗi customer có 1 cart (unique `customer_id`)
- Khi thêm vào giỏ: gọi book-service để kiểm tra sách tồn tại
- Endpoints: `POST /carts/`, `GET /carts/customer/<id>/`, `POST /carts/<id>/items/`

### 📦 order-service (8007)

- Tạo và theo dõi đơn hàng (`Order` + `OrderItem`)
- Gọi cart-service, book-service, pay-service, ship-service khi tạo đơn
- Trạng thái: `pending → confirmed → shipping → delivered`
- Endpoints: `POST /orders/`, `GET /orders/customer/<id>/`

### 🚚 ship-service (8008)

- Quản lý phương thức vận chuyển và lịch sử giao hàng
- Có sẵn 3 phương thức mặc định (fixture): Giao hàng tiêu chuẩn, Nhanh, Hỏa tốc
- Endpoints: `GET /shipping-methods/`, `POST /shipments/`

### 💳 pay-service (8009)

- Quản lý phương thức thanh toán và lịch sử thanh toán
- Có sẵn 4 phương thức mặc định (fixture): COD, VNPay, Momo, Thẻ ngân hàng
- Endpoints: `GET /payment-methods/`, `POST /payments/`

### ⭐ comment-rate-service (8010)

- Đánh giá và bình luận sách (`Rating` model)
- Rating từ 1–5 sao, unique theo (customer_id, book_id)
- Endpoints: `GET /ratings/book/<id>/`, `POST /ratings/`

### 🤖 recommender-ai-service (8011)

- Gợi ý sách dựa trên lịch sử mua hàng
- **Không có DB riêng** – truy vấn order-service và book-service qua HTTP
- Endpoints: `GET /recommendations/<customer_id>/`

---

## 4. Luồng hoạt động chính

### Luồng đăng ký & mua hàng

```
1. Khách hàng đăng ký
   Frontend → POST /api/customers/register/
   → customer-service tạo Customer
   → customer-service gọi cart-service tạo Cart
   → Trả về token + thông tin customer

2. Xem danh sách sách
   Frontend → GET /api/books/
   → api-gateway → book-service
   → Trả về danh sách Book

3. Thêm vào giỏ hàng
   Frontend → POST /api/carts/<cart_id>/items/
   → api-gateway → cart-service
   → cart-service gọi book-service kiểm tra sách
   → Thêm CartItem

4. Đặt hàng
   Frontend → POST /api/orders/
   → api-gateway → order-service
   → order-service đọc Cart từ cart-service
   → Tạo Order + OrderItems
   → Gọi pay-service tạo Payment record
   → Gọi ship-service tạo Shipment record

5. Gợi ý sách
   Frontend → GET /api/recommendations/<customer_id>/
   → api-gateway → recommender-ai-service
   → Gọi order-service lấy lịch sử mua
   → Gọi book-service lấy sách cùng danh mục
   → Trả về danh sách gợi ý
```

### Luồng quản lý của Staff

```
Staff đăng nhập → POST /api/staff/login/ → nhận Token
Token lưu trong localStorage

Thêm sách mới:
Staff → POST /api/books/ (kèm Authorization: Token xxx)
→ api-gateway → book-service
→ Lưu Book vào SQLite của book-service

Thêm danh mục:
Staff → POST /api/catalog/
→ api-gateway → catalog-service (AllowAny, không cần token)
→ Lưu Category vào SQLite của catalog-service
```

---

## 5. Xác thực (Authentication)

| Loại tài khoản | Cơ chế         | Lưu token                    |
| -------------- | -------------- | ---------------------------- |
| Customer       | DRF Token Auth | `localStorage.customerToken` |
| Staff          | DRF Token Auth | `localStorage.staffToken`    |
| Manager        | DRF Token Auth | `localStorage.managerToken`  |

- Token được gửi trong header: `Authorization: Token <key>`
- API Gateway **không kiểm tra token** – chuyển thẳng header đến service
- Mỗi service tự xác thực token của mình

---

## 6. Giao tiếp giữa các service

Các service giao tiếp với nhau qua **HTTP REST** (không dùng message queue):

```
customer-service  ──► cart-service         (tạo cart khi đăng ký)
cart-service      ──► book-service         (kiểm tra sách khi thêm vào giỏ)
order-service     ──► cart-service         (đọc giỏ hàng)
order-service     ──► book-service         (lấy thông tin sách)
order-service     ──► pay-service          (tạo bản ghi thanh toán)
order-service     ──► ship-service         (tạo bản ghi vận chuyển)
recommender       ──► order-service        (lịch sử mua hàng)
recommender       ──► book-service         (thông tin sách gợi ý)
```

---

## 7. Cấu trúc URL (qua API Gateway :8000)

| Prefix                                     | Service                     |
| ------------------------------------------ | --------------------------- |
| `/api/staff/`                              | staff-service:8001          |
| `/api/managers/`                           | manager-service:8002        |
| `/api/customers/`                          | customer-service:8003       |
| `/api/catalog/`                            | catalog-service:8004        |
| `/api/books/`                              | book-service:8005           |
| `/api/carts/`                              | cart-service:8006           |
| `/api/orders/`                             | order-service:8007          |
| `/api/shipping-methods/` `/api/shipments/` | ship-service:8008           |
| `/api/payment-methods/` `/api/payments/`   | pay-service:8009            |
| `/api/ratings/`                            | comment-rate-service:8010   |
| `/api/recommendations/`                    | recommender-ai-service:8011 |

---

## 8. Lệnh hay dùng

```bash
# Khởi động toàn bộ hệ thống
docker-compose up --build

# Dừng (giữ dữ liệu)
docker-compose down

# Dừng + XÓA toàn bộ dữ liệu
docker-compose down -v

# Xem log của 1 service
docker-compose logs -f book-service

# Rebuild 1 service duy nhất
docker-compose up --build -d book-service

# Truy cập shell của service
docker-compose exec staff-service bash

# Xem tất cả container
docker-compose ps
```

---

## 9. Các công việc đã thực hiện

- Phân tích và thiết kế kiến trúc hệ thống theo mô hình Microservices, chia hệ thống thành 13 thành phần độc lập gồm 11 dịch vụ nghiệp vụ (Microservices), 1 API Gateway và 1 ứng dụng Frontend.
- Xây dựng hệ thống Backend bằng Django REST Framework (DRF), phát triển và triển khai 11 dịch vụ chức năng bao gồm: Staff Service, Manager Service, Customer Service, Catalog Service, Book Service, Cart Service, Order Service, Shipping Service, Payment Service, Comment/Rate Service và Recommender AI Service.
- Phát triển hệ thống API Gateway trung tâm bằng Django, đóng vai trò làm điểm tiếp nhận duy nhất (Single Point of Entry) giúp định tuyến và forward toàn bộ request từ người dùng đến chính xác các service xử lý nội bộ.
- Phát triển giao diện người dùng (Frontend) dưới dạng ứng dụng tĩnh (HTML/CSS/JS) phục vụ qua Nginx, bao gồm các chức năng như: xác thực người dùng, duyệt danh mục sách, quản lý giỏ hàng, đặt hàng, xem gợi ý sách thông minh và bảng luồng quản trị hệ thống dành cho Nhân viên/Quản lý.
- Thiết kế cơ sở dữ liệu theo mô hình Database per Service (Cơ sở dữ liệu độc lập cho từng dịch vụ), sử dụng SQLite cục bộ cho mỗi service kết hợp với Docker Volumes nhằm đảm bảo tính toàn vẹn và duy trì dữ liệu bền vững qua các lần khởi động.
- Xây dựng các API và thiết kế luồng giao tiếp liên dịch vụ (Inter-service Communication) qua HTTP REST, xử lý các nghiệp vụ phức tạp như: luồng đặt hàng (giao tiếp giữa Order, Cart, Book, Payment và Shipping), luồng gợi ý sách dựa trên lịch sử mua hàng.
- Container hóa (Dockerize) toàn bộ hệ thống bằng Docker và Docker Compose, thiết lập mạng nội bộ (Docker Network) ẩn để các dịch vụ giao tiếp an toàn với nhau, tối ưu hóa quá trình deploy và khởi động đồng loạt.
- Hoàn thiện hệ thống tài liệu dự án, bao gồm cấu trúc dự án tổng quan, sơ đồ luồng hoạt động các thành phần và bộ tài liệu liệt kê chi tiết các Endpoints (API Documentation).
