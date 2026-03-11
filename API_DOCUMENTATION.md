# Tài liệu API BookStore Microservices

Tài liệu dưới đây thống kê các endpoint của hệ thống **BookStore Microservices**. Toàn bộ hệ thống được định tuyến thông qua **API Gateway** tại cổng `8000`.

## Base URL (API Gateway)
Tất cả các requests nên được gửi qua API Gateway:
```
http://localhost:8000/api/
```

## Xác thực (Authentication)
Hệ thống sử dụng **Token Authentication** của Django REST Framework. Các request yêu cầu xác thực cần truyền token vào HTTP Header:
```http
Authorization: Token <your_token>
```
*Lưu ý: Header `Authorization` sẽ được API Gateway trực tiếp chuyển tiếp (forward) đến thẳng từng service xử lý phía sau.*

---

## 1. Khách hàng (Customer Service) - Cổng nội bộ: `8003`

Quản lý thông tin, đăng ký và đăng nhập của khách hàng.

* **Đăng ký tài khoản (Tự động tạo giỏ hàng)**
  * **URL:** `/api/customers/register/`
  * **Method:** `POST`
  * **Auth Required:** No
  * **Body (JSON):** Thông tin đăng ký (username, password, email,...).
  * **Response (201 Created):** Trả về token, thông tin customer và thông tin giỏ hàng (cart).

* **Đăng nhập**
  * **URL:** `/api/customers/login/`
  * **Method:** `POST`
  * **Auth Required:** No
  * **Body (JSON):** `{"username": "...", "password": "..."}`
  * **Response (200 OK):** Trả về `token` và thông tin account khách.

* **Lấy thông tin tài khoản hiện tại**
  * **URL:** `/api/customers/me/`
  * **Method:** `GET`
  * **Auth Required:** Yes (Token)
  * **Response (200 OK):** Thông tin chi tiết khách hàng.

* **Đăng xuất**
  * **URL:** `/api/customers/logout/`
  * **Method:** `POST`
  * **Auth Required:** Yes (Token)
  * **Response (200 OK):** Xóa token khỏi hệ thống.

---

## 2. Nhân viên (Staff Service) - Cổng nội bộ: `8001`

Quản lý thông tin, tài khoản nhân viên.

* **Đăng ký**
  * **URL:** `/api/staff/register/`
  * **Method:** `POST`
  * **Auth Required:** No (Hoặc quyền được cho phép tuỳ setup đăng ký nội bộ)
  * **Body (JSON):** `username`, `password`...

* **Đăng nhập**
  * **URL:** `/api/staff/login/`
  * **Method:** `POST`
  * **Auth Required:** No
  * **Body (JSON):** `username`, `password`

* **Thông tin Staff**
  * **URL:** `/api/staff/me/`
  * **Method:** `GET`
  * **Auth Required:** Yes (Staff Token)

---

## 3. Quản lý (Manager Service) - Cổng nội bộ: `8002`

Tài khoản cấp cao với 3 level (`manager`, `senior_manager`, `director`).

* **Đăng ký**
  * **URL:** `/api/managers/register/`
  * **Method:** `POST`

* **Đăng nhập**
  * **URL:** `/api/managers/login/`
  * **Method:** `POST`

* **Thông tin Manager**
  * **URL:** `/api/managers/me/`
  * **Method:** `GET`
  * **Auth Required:** Yes (Manager Token)

---

## 4. Danh mục sách (Catalog Service) - Cổng nội bộ: `8004`

Các API quản lý Category sách.

* **Lấy danh sách danh mục sách**
  * **URL:** `/api/catalog/`
  * **Method:** `GET`
  * **Auth Required:** No
  * **Response (200 OK):** Mảng các thông tin Category.

* **Tạo và Cập nhật danh mục**
  * **URL:** `/api/catalog/` (Method `POST`) 
  * **URL:** `/api/catalog/<id>/` (Method `GET`, `PUT`, `DELETE`)
  * **Auth Required:** No (Cho phép AllowAny theo thiết lập hiện tại)

---

## 5. Sách (Book Service) - Cổng nội bộ: `8005`

* **Lấy danh sách sách / Tìm kiếm sách**
  * **URL:** `/api/books/`
  * **Method:** `GET`
  * **Auth Required:** No
  * **Query Params:**
    * `category_id` (optional): Lọc theo danh mục.
    * `search` (optional): Tìm kiếm gần đúng theo tựa sách (title) hoặc tác giả (author).

* **Lấy chi tiết cấu trúc sách**
  * **URL:** `/api/books/<id>/`
  * **Method:** `GET`
  * **Auth Required:** No

* **Tạo / Cập nhật / Xóa Sách**
  * **URL:** `/api/books/` (Method `POST`)
  * **URL:** `/api/books/<id>/` (Method `PUT`, `DELETE`)
  * **Auth Required:** Tuỳ vào thiết lập quyền hạn (Thông thường nên bị Admin/Staff kiểm soát).

---

## 6. Giỏ hàng (Cart Service) - Cổng nội bộ: `8006`

* **Tạo/Nhận giỏ hàng cho khách**
  * **URL:** `/api/carts/`
  * **Method:** `POST`
  * **Body:** `{"customer_id": <id>}`
  * **Lưu ý:** Gateway `customer-service` sẽ gọi API này ở backend ngầm ngay khi đăng ký.

* **Xem cấu trúc giỏ hàng khách hàng**
  * **URL:** `/api/carts/customer/<customer_id>/`
  * **Method:** `GET`
  * **Auth Required:** Yes
  * **Response:** Thông tin chi tiết giỏ hàng và danh sách sản phẩm (CartItems).

* **Thêm sản phẩm vào giỏ hàng**
  * **URL:** `/api/carts/<cart_id>/items/`
  * **Method:** `POST`
  * **Body:** `{"book_id": <id>, "quantity": <số lượng>}`
  * **Auth Required:** Yes

---

## 7. Đơn hàng (Order Service) - Cổng nội bộ: `8007`

* **Tạo đơn hàng**
  * **URL:** `/api/orders/`
  * **Method:** `POST`
  * **Body:** `{"cart_id": <id>, "payment_method_id": <id>, "shipping_method_id": <id>, "shipping_address": "..."}`
  * **Auth Required:** Yes
  * **Logic ngầm:** Dịch vụ sẽ gọi cart-service lấy dữ liệu, giảm item tồn kho ở book-service, gọi record pay-service, ship-service và clear cart.

* **Xem lịch sử mua hàng của khách**
  * **URL:** `/api/orders/customer/<customer_id>/`
  * **Method:** `GET`
  * **Auth Required:** Yes

---

## 8. Vận chuyển (Ship Service) - Cổng nội bộ: `8008`

* **Lấy các phương thức vận chuyển**
  * **URL:** `/api/shipping-methods/`
  * **Method:** `GET`
  * **Auth Required:** No
  * **Response:** Danh sách 3 phương thức có sẵn (Tiêu chuẩn, Nhanh, Hỏa tốc).

* **Theo dõi/Tạo lịch sử vận chuyển đơn**
  * **URL:** `/api/shipments/`
  * **Method:** `POST`

---

## 9. Thanh toán (Pay Service) - Cổng nội bộ: `8009`

* **Lấy các phương thức thanh toán**
  * **URL:** `/api/payment-methods/`
  * **Method:** `GET`
  * **Auth Required:** No
  * **Response:** Danh sách phương thức (COD, VNPay, Momo, Thẻ ngân hàng...).

* **Tạo/Xác nhận thanh toán**
  * **URL:** `/api/payments/`
  * **Method:** `POST`

---

## 10. Đánh giá và bình luận (Comment/Rate Service) - Cổng nội bộ: `8010`

* **Lấy danh sách đánh giá của một quyển sách**
  * **URL:** `/api/ratings/book/<book_id>/`
  * **Method:** `GET`
  * **Auth Required:** No

* **Tạo đánh giá**
  * **URL:** `/api/ratings/`
  * **Method:** `POST`
  * **Auth Required:** Yes (Token)
  * **Body (JSON):** `{"book_id": <id>, "customer_id": <id>, "rating": 5, "comment": "Sách hay!"}` (Mỗi khách hàng được vote 1 sách tối đa 1 lần).

---

## 11. Gợi ý sách AI (Recommender AI Service) - Cổng nội bộ: `8011`

* **Lấy gợi ý sách cho một khách hàng**
  * **URL:** `/api/recommendations/<customer_id>/`
  * **Method:** `GET`
  * **Auth Required:** Yes / No (Phụ thuộc tuỳ chọn)
  * **Response:** Mảng danh sách các thông tin cấu trúc Sách mang tính logic với người mua (Phân tích ngầm từ lịch sử qua Order & Book).
