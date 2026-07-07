import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { wishlistApi } from "../services";
import { useCart } from "../context/CartContext";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../api/client";
import Loader from "../components/Loader";
import EmptyState from "../components/EmptyState";

export default function Wishlist() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const { addItem } = useCart();
  const toast = useToast();

  const load = async () => {
    setLoading(true);
    try {
      setItems(await wishlistApi.get());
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

  const remove = async (productId) => {
    try {
      setItems(await wishlistApi.remove(productId));
      toast.success("Removed from wishlist");
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  const moveToCart = async (productId) => {
    try {
      await addItem(productId, 1);
      await remove(productId);
      toast.success("Moved to cart");
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  if (loading) return <Loader />;

  if (items.length === 0) {
    return (
      <EmptyState
        title="Your wishlist is empty"
        message="Tap the heart on any product to save it here."
        actionLabel="Browse products"
        actionTo="/products"
      />
    );
  }

  return (
    <div className="wishlist-page">
      <h1>Wishlist</h1>
      <div className="wishlist-grid">
        {items.map((w) => (
          <div key={w.id} className="wishlist-item card">
            <Link to={`/products/${w.product.id}`}>
              <img src={w.product.image_url} alt={w.product.title} />
            </Link>
            <div className="wishlist-info">
              <Link to={`/products/${w.product.id}`} className="product-title">
                {w.product.title}
              </Link>
              <span className="price">${w.product.price.toFixed(2)}</span>
            </div>
            <div className="wishlist-actions">
              <button className="btn btn-primary" onClick={() => moveToCart(w.product.id)}>
                Add to cart
              </button>
              <button className="btn btn-ghost" onClick={() => remove(w.product.id)}>
                Remove
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
