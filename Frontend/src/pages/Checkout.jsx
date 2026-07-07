import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useCart } from "../context/CartContext";
import { orderApi } from "../services";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../api/client";
import EmptyState from "../components/EmptyState";

export default function Checkout() {
  const { cart, refresh } = useCart();
  const toast = useToast();
  const navigate = useNavigate();

  const [address, setAddress] = useState("");
  const [coupon, setCoupon] = useState("");
  const [placing, setPlacing] = useState(false);

  if (cart.items.length === 0) {
    return (
      <EmptyState
        title="Nothing to check out"
        message="Your cart is empty."
        actionLabel="Shop products"
        actionTo="/products"
      />
    );
  }

  const placeOrder = async (e) => {
    e.preventDefault();
    if (!address.trim()) {
      toast.error("Please enter a shipping address");
      return;
    }
    setPlacing(true);
    try {
      const order = await orderApi.checkout({
        shipping_address: address,
        coupon_code: coupon.trim() || null,
      });
      await refresh();
      toast.success(`Order ${order.order_number} placed!`);
      navigate("/orders");
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setPlacing(false);
    }
  };

  return (
    <div className="checkout-page">
      <h1>Checkout</h1>
      <div className="checkout-layout">
        <form className="card checkout-form" onSubmit={placeOrder}>
          <h3>Shipping details</h3>
          <label>
            Shipping address
            <textarea
              rows="3"
              value={address}
              onChange={(e) => setAddress(e.target.value)}
              placeholder="Street, city, postal code, country"
              required
            />
          </label>
          <label>
            Coupon code (optional)
            <input
              type="text"
              value={coupon}
              onChange={(e) => setCoupon(e.target.value)}
              placeholder="e.g. WELCOME10"
            />
          </label>
          <p className="muted small">Payment is mocked for this demo — no card required.</p>
          <button className="btn btn-primary btn-block" type="submit" disabled={placing}>
            {placing ? "Placing order..." : `Place order · $${cart.total.toFixed(2)}`}
          </button>
        </form>

        <aside className="card cart-summary">
          <h3>Order summary</h3>
          {cart.items.map((i) => (
            <div key={i.id} className="summary-row">
              <span>
                {i.product.title} × {i.quantity}
              </span>
              <span>${(i.product.price * i.quantity).toFixed(2)}</span>
            </div>
          ))}
          <hr />
          <div className="summary-row">
            <span>Subtotal</span>
            <span>${cart.subtotal.toFixed(2)}</span>
          </div>
          <div className="summary-row">
            <span>Tax</span>
            <span>${cart.tax.toFixed(2)}</span>
          </div>
          <div className="summary-row">
            <span>Shipping</span>
            <span>{cart.shipping === 0 ? "Free" : `$${cart.shipping.toFixed(2)}`}</span>
          </div>
          <div className="summary-row summary-total">
            <span>Total</span>
            <span>${cart.total.toFixed(2)}</span>
          </div>
        </aside>
      </div>
    </div>
  );
}
