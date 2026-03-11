# 🚀 HƯỚNG DẪN CHẠY BOOKSTORE MICROSERVICES

## ❌ Lỗi thường gặp ngay lần đầu

```
open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.
```

**Nguyên nhân:** Docker Desktop chưa được khởi động.  
**Cách sửa:** Xem Bước 1 bên dưới.

---

## 📋 YÊU CẦU TRƯỚC KHI CHẠY

| Phần mềm       | Phiên bản   | Link tải                                        |
| -------------- | ----------- | ----------------------------------------------- |
| Docker Desktop | 4.x trở lên | https://www.docker.com/products/docker-desktop/ |
| (Tùy chọn) Git | Bất kỳ      | https://git-scm.com                             |

> **Windows:** Docker Desktop cần bật **WSL 2** hoặc **Hyper-V**.  
> Kiểm tra: Vào _Docker Desktop → Settings → General → Use WSL 2 based engine_ ✓

---

## 🟢 CÁC BƯỚC CHẠY HỆ THỐNG

### Bước 1 — Khởi động Docker Desktop

1. Tìm **Docker Desktop** trong Start Menu và mở nó
2. Đợi icon Docker ở system tray (góc phải taskbar) chuyển sang **màu trắng** (không còn loading)
3. Kiểm tra Docker đã sẵn sàng bằng lệnh:

```powershell
docker info
```

Nếu thấy thông tin server → Docker đã sẵn sàng ✅  
Nếu thấy lỗi → Docker Desktop chưa chạy xong, đợi thêm 30 giây rồi thử lại.

---

### Bước 2 — Mở Terminal và vào thư mục dự án

```powershell
cd c:\BookStore\book-store-micro
```

---

### Bước 3 — Build và chạy toàn bộ hệ thống

```powershell
docker-compose up --build
```

> ⏳ **Lần đầu chạy** sẽ mất **5–15 phút** để tải image và build 13 service.  
> Các lần sau sẽ nhanh hơn nhiều (dùng cache).

Khi thấy các dòng như:

```
api-gateway    | Starting development server at http://0.0.0.0:8000/
frontend       | ...start worker process
```

→ Hệ thống đã sẵn sàng ✅

---

### Bước 4 — Mở giao diện web

Mở trình duyệt và truy cập:

| Trang                              | URL                        |
| ---------------------------------- | -------------------------- |
| 🌐 **Giao diện chính (BookStore)** | **http://localhost:3000**  |
| 🔌 API Gateway                     | http://localhost:8000/api/ |
| Staff Service                      | http://localhost:8001      |
| Customer Service                   | http://localhost:8003      |
| Book Service                       | http://localhost:8005      |

---

## 👤 TÀI KHOẢN THỬ NGHIỆM

Vì đây là lần chạy đầu tiên, bạn cần **tự tạo tài khoản**:

### Tạo tài khoản khách hàng:

1. Vào http://localhost:3000/register.html
2. Điền đầy đủ thông tin
3. Nhấn **Tạo tài khoản** → Giỏ hàng sẽ được tạo tự động

### Tạo tài khoản nhân viên (qua API):

```powershell
# Tạo staff account
Invoke-RestMethod -Method POST -Uri "http://localhost:8000/api/staff/register/" `
  -ContentType "application/json" `
  -Body '{"username":"admin","password":"Admin@123","full_name":"Quản trị viên","email":"admin@bookstore.com"}'
```

---

## 📦 THÊM DỮ LIỆU MẪU

Sau khi hệ thống chạy, thêm danh mục và sách mẫu:

```powershell
# 1. Đăng nhập lấy token
$login = Invoke-RestMethod -Method POST -Uri "http://localhost:8000/api/staff/login/" `
  -ContentType "application/json" `
  -Body '{"username":"admin","password":"Admin@123"}'
$token = $login.token

# 2. Tạo danh mục
Invoke-RestMethod -Method POST -Uri "http://localhost:8000/api/catalog/" `
  -ContentType "application/json" `
  -Headers @{Authorization="Token $token"} `
  -Body '{"name":"Văn học Việt Nam"}'

Invoke-RestMethod -Method POST -Uri "http://localhost:8000/api/catalog/" `
  -ContentType "application/json" `
  -Headers @{Authorization="Token $token"} `
  -Body '{"name":"Khoa học - Công nghệ"}'

# 3. Tạo sách mẫu
Invoke-RestMethod -Method POST -Uri "http://localhost:8000/api/books/" `
  -ContentType "application/json" `
  -Headers @{Authorization="Token $token"} `
  -Body '{"title":"Dế Mèn Phiêu Lưu Ký","author":"Tô Hoài","price":85000,"stock":50,"is_available":true}'

Invoke-RestMethod -Method POST -Uri "http://localhost:8000/api/books/" `
  -ContentType "application/json" `
  -Headers @{Authorization="Token $token"} `
  -Body '{"title":"Số Đỏ","author":"Vũ Trọng Phụng","price":75000,"stock":30,"is_available":true}'
```

---

## 🛑 DỪNG HỆ THỐNG

```powershell
# Dừng nhưng giữ dữ liệu
docker-compose down

# Dừng và XÓA toàn bộ dữ liệu (reset hoàn toàn)
docker-compose down -v
```

---

## 🔄 CHẠY LẠI (sau khi đã build xong lần đầu)

```powershell
cd c:\BookStore\book-store-micro
docker-compose up
```

> Không cần `--build` nếu code không thay đổi → khởi động nhanh hơn.

---

## 🛠️ XỬ LÝ LỖI THƯỜNG GẶP

### Lỗi: `open //./pipe/dockerDesktopLinuxEngine`

**→** Docker Desktop chưa chạy. Mở Docker Desktop, đợi đến khi icon ổn định.

### Lỗi: `port is already allocated`

**→** Cổng đang bị chiếm. Chạy lệnh sau để tìm và dừng:

```powershell
# Xem process dùng port 3000
netstat -ano | findstr :3000
# Dừng process theo PID (thay 1234 bằng PID thực)
taskkill /PID 1234 /F
```

### Lỗi: `no space left on device`

**→** Docker hết dung lượng. Dọn dẹp:

```powershell
docker system prune -f
```

### Service không phản hồi (502 Bad Gateway)

**→** Service đang khởi động. Đợi 10–20 giây rồi thử lại.

### Lỗi CORS khi gọi API từ browser

**→** Kiểm tra API Gateway đang chạy trên cổng 8000:

```powershell
docker-compose ps
```

---

## 📊 KIẾN TRÚC HỆ THỐNG

```
Browser (http://localhost:3000)
        ↓
   [Frontend - nginx:3000]
        ↓
   [API Gateway :8000]  ← tất cả requests đi qua đây
        ↓ (proxy)
┌───────────────────────────────────────────────────────┐
│  staff:8001  │ manager:8002 │ customer:8003           │
│  catalog:8004│ book:8005    │ cart:8006               │
│  order:8007  │ ship:8008    │ pay:8009                │
│  comment:8010│ recommender:8011                       │
└───────────────────────────────────────────────────────┘
```

---

## 📁 CẤU TRÚC DỰ ÁN

```
book-store-micro/
├── docker-compose.yml        ← Khởi động tất cả service
├── api-gateway/              ← Cổng vào duy nhất (:8000)
├── frontend/                 ← Giao diện web (:3000)
├── staff-service/            ← Quản lý nhân viên (:8001)
├── customer-service/         ← Khách hàng + giỏ hàng auto (:8003)
├── book-service/             ← Quản lý sách (:8005)
├── cart-service/             ← Giỏ hàng (:8006)
├── order-service/            ← Đặt hàng (:8007)
├── pay-service/              ← Thanh toán (:8009)
├── ship-service/             ← Vận chuyển (:8008)
├── comment-rate-service/     ← Đánh giá sách (:8010)
└── recommender-ai-service/   ← Gợi ý sách (AI) (:8011)
```
