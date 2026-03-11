/* ================================================================
   auth.js — Auth helpers, Navbar renderer, Toast & Utilities
   ================================================================ */

// ── Storage keys ────────────────────────────────────────────────
const KEY_TOKEN = 'bs_token';
const KEY_USER = 'bs_user';
const KEY_TYPE = 'bs_userType';

const auth = {
  getToken() { return localStorage.getItem(KEY_TOKEN); },
  getUser() { const u = localStorage.getItem(KEY_USER); return u ? JSON.parse(u) : null; },
  getUserType() { return localStorage.getItem(KEY_TYPE); },

  setCustomer(token, customer) {
    localStorage.setItem(KEY_TOKEN, token);
    localStorage.setItem(KEY_USER, JSON.stringify(customer));
    localStorage.setItem(KEY_TYPE, 'customer');
  },
  setStaff(token, staff) {
    localStorage.setItem(KEY_TOKEN, token);
    localStorage.setItem(KEY_USER, JSON.stringify(staff));
    localStorage.setItem(KEY_TYPE, 'staff');
  },

  logout() {
    [KEY_TOKEN, KEY_USER, KEY_TYPE].forEach(k => localStorage.removeItem(k));
    window.location.href = 'login.html';
  },

  isLoggedIn() { return !!localStorage.getItem(KEY_TOKEN); },
  isCustomer() { return localStorage.getItem(KEY_TYPE) === 'customer'; },
  isStaff() { return localStorage.getItem(KEY_TYPE) === 'staff'; },

  requireCustomer() {
    if (!this.isLoggedIn() || !this.isCustomer()) {
      showToast('Vui lòng đăng nhập với tài khoản khách hàng', 'info');
      setTimeout(() => { window.location.href = 'login.html'; }, 1000);
      return false;
    }
    return true;
  },
  requireStaff() {
    if (!this.isLoggedIn() || !this.isStaff()) {
      window.location.href = 'login.html';
      return false;
    }
    return true;
  },
};

// ── Navbar renderer ─────────────────────────────────────────────
function renderNavbar() {
  const user = auth.getUser();
  const loggedIn = auth.isLoggedIn();
  const isCustomer = auth.isCustomer();
  const isStaff = auth.isStaff();
  const name = user ? esc(user.full_name || user.username) : '';

  const cartLink = isCustomer
    ? `<li class="nav-item">
         <a class="nav-link" href="cart.html">
           <i class="fas fa-shopping-cart me-1"></i>Giỏ hàng
           <span class="badge bg-danger rounded-pill ms-1" id="cartBadge" style="display:none;font-size:.7rem"></span>
         </a>
       </li>
       <li class="nav-item">
         <a class="nav-link" href="orders.html"><i class="fas fa-box me-1"></i>Đơn hàng</a>
       </li>` : '';

  const staffLink = isStaff
    ? `<li class="nav-item">
         <a class="nav-link" href="staff.html"><i class="fas fa-tools me-1"></i>Quản lý</a>
       </li>` : '';

  const userMenu = loggedIn
    ? `<li class="nav-item dropdown">
         <a class="nav-link dropdown-toggle" href="#" data-bs-toggle="dropdown">
           <i class="fas fa-user-circle me-1"></i>${name}
         </a>
         <ul class="dropdown-menu dropdown-menu-end">
           ${isCustomer ? '<li><a class="dropdown-item" href="cart.html"><i class="fas fa-shopping-cart me-2"></i>Giỏ hàng</a></li>' : ''}
           ${isCustomer ? '<li><a class="dropdown-item" href="orders.html"><i class="fas fa-box me-2"></i>Đơn hàng</a></li>' : ''}
           ${isStaff ? '<li><a class="dropdown-item" href="staff.html"><i class="fas fa-cog me-2"></i>Quản lý sách</a></li>' : ''}
           <li><hr class="dropdown-divider"></li>
           <li><a class="dropdown-item text-danger" href="#" onclick="auth.logout()"><i class="fas fa-sign-out-alt me-2"></i>Đăng xuất</a></li>
         </ul>
       </li>`
    : `<li class="nav-item"><a class="nav-link" href="login.html"><i class="fas fa-sign-in-alt me-1"></i>Đăng nhập</a></li>
       <li class="nav-item ms-1"><a class="btn btn-accent btn-sm" href="register.html">Đăng ký</a></li>`;

  const html = `
    <nav class="navbar navbar-expand-lg sticky-top">
      <div class="container">
        <a class="navbar-brand" href="index.html">📚 Book<span>Store</span></a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#mainNav"
                aria-controls="mainNav" aria-expanded="false" aria-label="Toggle navigation">
          <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="mainNav">
          <ul class="navbar-nav me-auto">
            <li class="nav-item"><a class="nav-link" href="index.html"><i class="fas fa-home me-1"></i>Trang chủ</a></li>
            ${cartLink}
            ${staffLink}
          </ul>
          <ul class="navbar-nav align-items-center">${userMenu}</ul>
        </div>
      </div>
    </nav>`;

  const el = document.getElementById('navbar-placeholder');
  if (el) el.innerHTML = html;

  // Highlight current page link
  const current = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-link').forEach(a => {
    if (a.getAttribute('href') === current) a.classList.add('active-link');
  });

  // Load cart badge count
  if (isCustomer) refreshCartBadge();
}

async function refreshCartBadge() {
  const user = auth.getUser();
  if (!user) return;
  try {
    const cart = await api.getCartByCustomer(user.id);
    const badge = document.getElementById('cartBadge');
    if (!badge) return;
    const total = (cart.items || []).reduce((s, i) => s + i.quantity, 0);
    badge.textContent = total;
    badge.style.display = total > 0 ? 'inline' : 'none';
  } catch (_) { }
}

// ── Toast ────────────────────────────────────────────────────────
const TOAST_ICONS = { success: 'check-circle', error: 'times-circle', info: 'info-circle', warning: 'exclamation-triangle' };
const TOAST_COLORS = { success: '#27ae60', error: '#e84855', info: '#3498db', warning: '#f39c12' };

function showToast(msg, type = 'info') {
  let c = document.getElementById('toastContainer');
  if (!c) {
    c = document.createElement('div');
    c.id = 'toastContainer';
    c.className = 'toast-container';
    document.body.appendChild(c);
  }
  const d = document.createElement('div');
  d.className = `toast-msg toast-${type}`;
  d.innerHTML = `<i class="fas fa-${TOAST_ICONS[type] || 'info-circle'}" style="color:${TOAST_COLORS[type]}"></i><span>${esc(msg)}</span>`;
  c.appendChild(d);
  setTimeout(() => { d.classList.add('hiding'); setTimeout(() => d.remove(), 320); }, 3200);
}

// ── Utilities ────────────────────────────────────────────────────
function esc(s) {
  return String(s ?? '')
    .replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function fmtPrice(p) {
  return Number(p).toLocaleString('vi-VN') + '₫';
}

function fmtDate(d) {
  return new Date(d).toLocaleDateString('vi-VN', { year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' });
}

function renderStars(avg, total) {
  const n = parseFloat(avg) || 0;
  let h = '';
  for (let i = 1; i <= 5; i++) {
    if (i <= Math.floor(n)) h += '<i class="fas fa-star text-warning"></i>';
    else if (i === Math.ceil(n) && n % 1 >= .5) h += '<i class="fas fa-star-half-alt text-warning"></i>';
    else h += '<i class="far fa-star" style="color:#ddd"></i>';
  }
  if (total != null) h += ` <small class="text-muted">(${total} đánh giá)</small>`;
  return h;
}

function errMsg(err) {
  if (!err || !err.data) return 'Đã có lỗi xảy ra';
  const d = err.data;
  if (typeof d === 'string') return d;
  const vals = Object.values(d).flat();
  return vals.length ? vals.join(' — ') : JSON.stringify(d);
}
