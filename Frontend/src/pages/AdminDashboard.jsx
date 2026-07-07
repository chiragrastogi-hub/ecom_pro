import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { adminApi, productApi, categoryApi } from "../services";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../api/client";
import Loader from "../components/Loader";

const TABS = [
  { key: "overview", label: "Overview" },
  { key: "products", label: "Products" },
  { key: "categories", label: "Categories" },
  { key: "orders", label: "Orders" },
];

export default function AdminDashboard() {
  const [searchParams, setSearchParams] = useSearchParams();
  const tab = searchParams.get("tab") || "overview";
  const setTab = (key) => setSearchParams(key === "overview" ? {} : { tab: key });

  return (
    <div className="admin-page">
      <div className="admin-header">
        <div>
          <h1>Admin console</h1>
          <p className="muted">Manage your store: products, categories and orders.</p>
        </div>
      </div>

      <div className="admin-tabs">
        {TABS.map((t) => (
          <button
            key={t.key}
            className={`admin-tab ${tab === t.key ? "active" : ""}`}
            onClick={() => setTab(t.key)}
          >
            {t.label}
          </button>
        ))}
      </div>

      {tab === "overview" && <Overview />}
      {tab === "products" && <ProductsTab />}
      {tab === "categories" && <CategoriesTab />}
      {tab === "orders" && <OrdersTab />}
    </div>
  );
}

/* -------------------------------- Overview -------------------------------- */
function Overview() {
  const toast = useToast();
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminApi
      .stats()
      .then(setStats)
      .catch((e) => toast.error(getErrorMessage(e)))
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (loading) return <Loader />;
  if (!stats) return null;

  return (
    <>
      <div className="stats-grid">
        <div className="stat-card card">
          <span className="muted">Customers & admins</span>
          <strong>{stats.total_users}</strong>
        </div>
        <div className="stat-card card">
          <span className="muted">Products</span>
          <strong>{stats.total_products}</strong>
        </div>
        <div className="stat-card card">
          <span className="muted">Orders</span>
          <strong>{stats.total_orders}</strong>
        </div>
        <div className="stat-card card">
          <span className="muted">Revenue</span>
          <strong>${stats.total_revenue.toFixed(2)}</strong>
        </div>
      </div>

      <div className="card">
        <h3>Low stock alerts</h3>
        {stats.low_stock_products.length === 0 ? (
          <p className="muted">All products are well stocked.</p>
        ) : (
          <ul className="lowstock-list">
            {stats.low_stock_products.map((p) => (
              <li key={p.id}>
                <span>{p.title}</span>
                <span className={`tag ${p.stock === 0 ? "tag-danger" : ""}`}>
                  {p.stock} left
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </>
  );
}

/* -------------------------------- Products -------------------------------- */
const BLANK_PRODUCT = {
  title: "",
  description: "",
  price: "",
  image_url: "",
  stock: "",
  brand: "",
  category_id: "",
};

function ProductsTab() {
  const toast = useToast();
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState(BLANK_PRODUCT);
  const [editingId, setEditingId] = useState(null);

  const load = async () => {
    setLoading(true);
    try {
      const [p, c] = await Promise.all([
        productApi.list({ page_size: 100 }),
        categoryApi.list(),
      ]);
      setProducts(p.items);
      setCategories(c);
    } catch (e) {
      toast.error(getErrorMessage(e));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const resetForm = () => {
    setForm(BLANK_PRODUCT);
    setEditingId(null);
  };

  const startEdit = (p) => {
    setEditingId(p.id);
    setForm({
      title: p.title,
      description: p.description,
      price: p.price,
      image_url: p.image_url,
      stock: p.stock,
      brand: p.brand || "",
      category_id: p.category_id || "",
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const submit = async (e) => {
    e.preventDefault();
    const payload = {
      title: form.title,
      description: form.description,
      price: Number(form.price),
      image_url: form.image_url,
      stock: Number(form.stock),
      brand: form.brand || null,
      category_id: form.category_id ? Number(form.category_id) : null,
    };
    try {
      if (editingId) {
        await productApi.update(editingId, payload);
        toast.success("Product updated");
      } else {
        await productApi.create(payload);
        toast.success("Product created");
      }
      resetForm();
      load();
    } catch (err) {
      toast.error(getErrorMessage(err));
    }
  };

  const remove = async (id) => {
    if (!window.confirm("Delete this product?")) return;
    try {
      await productApi.remove(id);
      toast.success("Product deleted");
      load();
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  if (loading) return <Loader />;

  return (
    <div className="admin-grid">
      <form className="card product-form" onSubmit={submit}>
        <h3>{editingId ? "Edit product" : "Add product"}</h3>
        <label>
          Title
          <input
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            required
          />
        </label>
        <label>
          Description
          <textarea
            rows="2"
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
        </label>
        <div className="form-row">
          <label>
            Price
            <input
              type="number"
              step="0.01"
              min="0.01"
              value={form.price}
              onChange={(e) => setForm({ ...form, price: e.target.value })}
              required
            />
          </label>
          <label>
            Stock
            <input
              type="number"
              min="0"
              value={form.stock}
              onChange={(e) => setForm({ ...form, stock: e.target.value })}
              required
            />
          </label>
        </div>
        <label>
          Image URL
          <input
            value={form.image_url}
            onChange={(e) => setForm({ ...form, image_url: e.target.value })}
          />
        </label>
        <label>
          Brand
          <input
            value={form.brand}
            onChange={(e) => setForm({ ...form, brand: e.target.value })}
          />
        </label>
        <label>
          Category
          <select
            value={form.category_id}
            onChange={(e) => setForm({ ...form, category_id: e.target.value })}
          >
            <option value="">None</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </label>
        <div className="form-actions">
          <button className="btn btn-primary" type="submit">
            {editingId ? "Update" : "Create"}
          </button>
          {editingId && (
            <button type="button" className="btn btn-ghost" onClick={resetForm}>
              Cancel
            </button>
          )}
        </div>
      </form>

      <div className="admin-products">
        <h3>Products ({products.length})</h3>
        <div className="admin-table">
          {products.map((p) => (
            <div key={p.id} className="admin-row card">
              <img src={p.image_url} alt={p.title} />
              <div className="admin-row-info">
                <strong>{p.title}</strong>
                <span className="muted small">
                  ${p.price.toFixed(2)} · stock {p.stock}
                  {p.category ? ` · ${p.category.name}` : ""}
                </span>
              </div>
              <div className="admin-row-actions">
                <button className="btn btn-ghost" onClick={() => startEdit(p)}>
                  Edit
                </button>
                <button className="btn btn-danger" onClick={() => remove(p.id)}>
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

/* ------------------------------- Categories ------------------------------- */
function CategoriesTab() {
  const toast = useToast();
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [form, setForm] = useState({ name: "", description: "" });
  const [editingId, setEditingId] = useState(null);

  const load = async () => {
    setLoading(true);
    try {
      setCategories(await categoryApi.list());
    } catch (e) {
      toast.error(getErrorMessage(e));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const resetForm = () => {
    setForm({ name: "", description: "" });
    setEditingId(null);
  };

  const submit = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await categoryApi.update(editingId, form);
        toast.success("Category updated");
      } else {
        await categoryApi.create(form);
        toast.success("Category created");
      }
      resetForm();
      load();
    } catch (err) {
      toast.error(getErrorMessage(err));
    }
  };

  const remove = async (id) => {
    if (!window.confirm("Delete this category?")) return;
    try {
      await categoryApi.remove(id);
      toast.success("Category deleted");
      load();
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  if (loading) return <Loader />;

  return (
    <div className="admin-grid">
      <form className="card" onSubmit={submit}>
        <h3>{editingId ? "Edit category" : "Add category"}</h3>
        <label>
          Name
          <input
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            required
          />
        </label>
        <label>
          Description
          <textarea
            rows="2"
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
        </label>
        <div className="form-actions">
          <button className="btn btn-primary" type="submit">
            {editingId ? "Update" : "Create"}
          </button>
          {editingId && (
            <button type="button" className="btn btn-ghost" onClick={resetForm}>
              Cancel
            </button>
          )}
        </div>
      </form>

      <div className="admin-products">
        <h3>Categories ({categories.length})</h3>
        <div className="admin-table">
          {categories.map((c) => (
            <div key={c.id} className="admin-row card">
              <div className="admin-row-info">
                <strong>{c.name}</strong>
                <span className="muted small">{c.description || "No description"}</span>
              </div>
              <div className="admin-row-actions">
                <button
                  className="btn btn-ghost"
                  onClick={() => {
                    setEditingId(c.id);
                    setForm({ name: c.name, description: c.description || "" });
                    window.scrollTo({ top: 0, behavior: "smooth" });
                  }}
                >
                  Edit
                </button>
                <button className="btn btn-danger" onClick={() => remove(c.id)}>
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

/* --------------------------------- Orders --------------------------------- */
const STATUSES = ["Pending", "Confirmed", "Shipped", "Delivered", "Cancelled"];

function OrdersTab() {
  const toast = useToast();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      setOrders(await adminApi.orders());
    } catch (e) {
      toast.error(getErrorMessage(e));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const changeStatus = async (order, status) => {
    try {
      await adminApi.updateOrderStatus(order.id, status);
      toast.success(`Order ${order.order_number} → ${status}`);
      setOrders((prev) =>
        prev.map((o) => (o.id === order.id ? { ...o, status } : o))
      );
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  if (loading) return <Loader />;

  if (orders.length === 0) {
    return (
      <div className="card">
        <p className="muted">No orders have been placed yet.</p>
      </div>
    );
  }

  return (
    <div className="order-list">
      {orders.map((order) => (
        <div key={order.id} className="order-card card">
          <div className="order-head">
            <div>
              <strong>{order.order_number}</strong>
              <span className="muted small">
                {" "}
                · {order.customer_name || order.customer_email} ({order.customer_email})
              </span>
              <div className="muted small">
                {new Date(order.created_at).toLocaleString()}
              </div>
            </div>
            <select
              value={order.status}
              onChange={(e) => changeStatus(order, e.target.value)}
              className="status-select"
            >
              {STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>
          <ul className="order-items">
            {order.items.map((item) => (
              <li key={item.id}>
                {item.product_title} × {item.quantity}
                <span className="muted"> — ${(item.price * item.quantity).toFixed(2)}</span>
              </li>
            ))}
          </ul>
          <div className="order-foot">
            <span>
              {order.shipping_address && (
                <span className="muted small">Ship to: {order.shipping_address}</span>
              )}
            </span>
            <span className="order-total">Total: ${order.total.toFixed(2)}</span>
          </div>
        </div>
      ))}
    </div>
  );
}
