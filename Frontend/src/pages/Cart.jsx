import { useNavigate } from "react-router-dom";
import { useCart } from "../context/CartContext";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../api/client";
import EmptyState from "../components/EmptyState";
import Loader from "../components/Loader";

export default function Cart() {
  const { cart, loading, updateItem, removeItem, clear } = useCart();
  const toast = useToast();
  const navigate = useNavigate();

  if (loading) return <Loader />;

  if (cart.items.length === 0) {
    return (
      <EmptyState
        title="Your cart is empty"
        message="Browse our catalog and add something you like."
        actionLabel="Shop products"
        actionTo="/products"
      />
    );
  }

  const changeQty = async (item, quantity) => {
    if (quantity < 1) return;
    try {
      await updateItem(item.id, quantity);
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  const remove = async (item) => {
    try {
      await removeItem(item.id);
      toast.success("Item removed");
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  return (
    <div className="cart-page">
      <div className="page-head">
        <h1>Your cart</h1>
        <button className="btn btn-ghost" onClick={() => clear().catch(() => {})}>
          Clear cart
        </button>
      </div>

      <div className="cart-layout">
        <div className="cart-items">
          {cart.items.map((item) => (
            <div key={item.id} className="cart-item">
              <img src={item.product.image_url} alt={item.product.title} />
              <div className="cart-item-info">
                <p className="cart-item-title">{item.product.title}</p>
                <span className="muted">${item.product.price.toFixed(2)} each</span>
              </div>
              <div className="qty-control">
                <button onClick={() => changeQty(item, item.quantity - 1)}>−</button>
                <span>{item.quantity}</span>
                <button onClick={() => changeQty(item, item.quantity + 1)}>+</button>
              </div>
              <span className="cart-item-total">
                ${(item.product.price * item.quantity).toFixed(2)}
              </span>
              <button className="icon-btn" title="Remove" onClick={() => remove(item)}>
                ✕
              </button>
            </div>
          ))}
        </div>

        <aside className="cart-summary card">
          <h3>Order summary</h3>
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
          <button className="btn btn-primary btn-block" onClick={() => navigate("/checkout")}>
            Proceed to checkout
          </button>
        </aside>
      </div>
    </div>
  );
}
