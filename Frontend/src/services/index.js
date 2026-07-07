import api from "../api/client";

// Auth
export const authApi = {
  register: (payload) => api.post("/auth/register", payload).then((r) => r.data),
  login: (email, password) => {
    const form = new URLSearchParams();
    form.append("username", email);
    form.append("password", password);
    return api
      .post("/auth/token", form, {
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
      })
      .then((r) => r.data);
  },
  me: () => api.get("/auth/me").then((r) => r.data),
  updateProfile: (payload) => api.put("/auth/me", payload).then((r) => r.data),
  changePassword: (payload) =>
    api.post("/auth/change-password", payload).then((r) => r.data),
};

// Products & categories
export const productApi = {
  list: (params) => api.get("/products", { params }).then((r) => r.data),
  get: (id) => api.get(`/products/${id}`).then((r) => r.data),
  create: (payload) => api.post("/products", payload).then((r) => r.data),
  update: (id, payload) => api.put(`/products/${id}`, payload).then((r) => r.data),
  remove: (id) => api.delete(`/products/${id}`).then((r) => r.data),
  reviews: (id) => api.get(`/products/${id}/reviews`).then((r) => r.data),
  addReview: (id, payload) =>
    api.post(`/products/${id}/reviews`, payload).then((r) => r.data),
};

export const categoryApi = {
  list: () => api.get("/categories").then((r) => r.data),
  create: (payload) => api.post("/categories", payload).then((r) => r.data),
  update: (id, payload) => api.put(`/categories/${id}`, payload).then((r) => r.data),
  remove: (id) => api.delete(`/categories/${id}`).then((r) => r.data),
};

// Cart
export const cartApi = {
  get: () => api.get("/cart").then((r) => r.data),
  add: (product_id, quantity = 1) =>
    api.post("/cart", { product_id, quantity }).then((r) => r.data),
  update: (itemId, quantity) =>
    api.put(`/cart/${itemId}`, { quantity }).then((r) => r.data),
  remove: (itemId) => api.delete(`/cart/${itemId}`).then((r) => r.data),
  clear: () => api.delete("/cart").then((r) => r.data),
};

// Wishlist
export const wishlistApi = {
  get: () => api.get("/wishlist").then((r) => r.data),
  add: (product_id) => api.post("/wishlist", { product_id }).then((r) => r.data),
  remove: (product_id) => api.delete(`/wishlist/${product_id}`).then((r) => r.data),
};

// Orders
export const orderApi = {
  checkout: (payload) => api.post("/orders", payload).then((r) => r.data),
  list: () => api.get("/orders").then((r) => r.data),
  get: (id) => api.get(`/orders/${id}`).then((r) => r.data),
  cancel: (id) => api.patch(`/orders/${id}/cancel`).then((r) => r.data),
};

// Admin
export const adminApi = {
  stats: () => api.get("/admin/stats").then((r) => r.data),
  orders: () => api.get("/admin/orders").then((r) => r.data),
  updateOrderStatus: (id, status) =>
    api.patch(`/admin/orders/${id}/status`, { status }).then((r) => r.data),
};
