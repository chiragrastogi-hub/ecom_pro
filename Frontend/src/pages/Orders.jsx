import { useEffect, useState } from "react";
import { orderApi } from "../services";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../api/client";
import Loader from "../components/Loader";
import EmptyState from "../components/EmptyState";

const STATUS_CLASS = {
  Pending: "status-pending",
  Confirmed: "status-confirmed",
  Shipped: "status-shipped",
  Delivered: "status-delivered",
  Cancelled: "status-cancelled",
};

export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  const load = async () => {
    setLoading(true);
    try {
      setOrders(await orderApi.list());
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

  const cancel = async (order) => {
    try {
      await orderApi.cancel(order.id);
      toast.success("Order cancelled");
      load();
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  if (loading) return <Loader />;

  if (orders.length === 0) {
    return (
      <EmptyState
        title="No orders yet"
        message="When you place an order it will appear here."
        actionLabel="Start shopping"
        actionTo="/products"
      />
    );
  }

  return (
    <div className="orders-page">
      <h1>Your orders</h1>
      <div className="order-list">
        {orders.map((order) => (
          <div key={order.id} className="order-card card">
            <div className="order-head">
              <div>
                <strong>{order.order_number}</strong>
                <span className="muted small">
                  {" "}
                  · {new Date(order.created_at).toLocaleDateString()}
                </span>
              </div>
              <span className={`status ${STATUS_CLASS[order.status] || ""}`}>
                {order.status}
              </span>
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
                {order.coupon_code && (
                  <span className="tag">Coupon: {order.coupon_code}</span>
                )}
              </span>
              <span className="order-total">Total: ${order.total.toFixed(2)}</span>
            </div>
            {order.status === "Pending" && (
              <button className="btn btn-ghost" onClick={() => cancel(order)}>
                Cancel order
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
