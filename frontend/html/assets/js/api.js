/* ================================================================
   api.js — API Client for BookStore Microservices
   All requests route through the API Gateway at localhost:8000
   ================================================================ */

const API_BASE = 'http://localhost:8000/api';

const api = {
  async _req(method, path, data = null, token = null) {
    const headers = { 'Content-Type': 'application/json' };
    if (token) headers['Authorization'] = `Token ${token}`;
    const opts = { method, headers };
    if (data) opts.body = JSON.stringify(data);
    const res = await fetch(API_BASE + path, opts);
    if (res.status === 204) return null;
    const json = await res.json().catch(() => ({}));
    if (!res.ok) { const e = Object.assign(new Error(), { data: json, status: res.status }); throw e; }
    return json;
  },

  // ── Authentication ──────────────────────────────────────────
  registerCustomer: (d) => api._req('POST', '/customers/register/', d),
  loginCustomer: (d) => api._req('POST', '/customers/login/', d),
  loginStaff: (d) => api._req('POST', '/staff/login/', d),
  registerStaff: (d) => api._req('POST', '/staff/register/', d),

  // ── Catalog ─────────────────────────────────────────────────
  listCategories: () => api._req('GET', '/catalog/'),
  createCategory: (d) => api._req('POST', '/catalog/', d),
  deleteCategory: (id) => api._req('DELETE', `/catalog/${id}/`),

  // ── Books ───────────────────────────────────────────────────
  listBooks: (q = '') => api._req('GET', `/books/${q}`),
  getBook: (id) => api._req('GET', `/books/${id}/`),
  createBook: (d, tok) => api._req('POST', '/books/', d, tok),
  updateBook: (id, d, tok) => api._req('PUT', `/books/${id}/`, d, tok),
  deleteBook: (id, tok) => api._req('DELETE', `/books/${id}/`, null, tok),

  // ── Cart ────────────────────────────────────────────────────
  createCart: (cid) => api._req('POST', '/carts/', { customer_id: cid }),
  getCartByCustomer: (cid) => api._req('GET', `/carts/customer/${cid}/`),
  getCart: (id) => api._req('GET', `/carts/${id}/`),
  addToCart: (cid, d) => api._req('POST', `/carts/${cid}/items/`, d),
  updateCartItem: (cid, iid, d) => api._req('PUT', `/carts/${cid}/items/${iid}/`, d),
  removeCartItem: (cid, iid) => api._req('DELETE', `/carts/${cid}/items/${iid}/`),

  // ── Orders ──────────────────────────────────────────────────
  createOrder: (d) => api._req('POST', '/orders/', d),
  getOrdersByCustomer: (cid) => api._req('GET', `/orders/customer/${cid}/`),
  getOrder: (id) => api._req('GET', `/orders/${id}/`),

  // ── Payment & Shipping ───────────────────────────────────────
  listPaymentMethods: () => api._req('GET', '/payment-methods/'),
  listShippingMethods: () => api._req('GET', '/shipping-methods/'),

  // ── Ratings ─────────────────────────────────────────────────
  getRatingsByBook: (bid) => api._req('GET', `/ratings/book/${bid}/`),
  addRating: (d) => api._req('POST', '/ratings/', d),

  // ── Recommendations ─────────────────────────────────────────
  getRecommendations: (cid) => api._req('GET', `/recommendations/${cid}/`),
};
