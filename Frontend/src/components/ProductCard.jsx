import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../api/client";
import { wishlistApi } from "../services";

export default function ProductCard({ product }) {
  const { isAuthenticated } = useAuth();
  const { addItem } = useCart();
  const toast = useToast();

  const handleAdd = async () => {
    if (!isAuthenticated) {
      toast.info("Please log in to add items to your cart");
      return;
    }
    try {
      await addItem(product.id, 1);
      toast.success(`${product.title} added to cart`);
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  const handleWishlist = async () => {
    if (!isAuthenticated) {
      toast.info("Please log in to use your wishlist");
      return;
    }
    try {
      await wishlistApi.add(product.id);
      toast.success("Added to wishlist");
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  const outOfStock = product.stock <= 0;

  return (
    <div className="product-card">
      <Link to={`/products/${product.id}`} className="product-media">
        <img src={product.image_url} alt={product.title} loading="lazy" />
        {outOfStock && <span className="tag tag-danger">Out of stock</span>}
      </Link>
      <div className="product-body">
        <Link to={`/products/${product.id}`} className="product-title">
          {product.title}
        </Link>
        <div className="product-meta">
          <span className="rating">★ {product.rating?.toFixed(1) ?? "0.0"}</span>
          {product.category && <span className="muted">{product.category.name}</span>}
        </div>
        <div className="product-footer">
          <span className="price">${product.price.toFixed(2)}</span>
          <div className="product-actions">
            <button className="icon-btn" title="Wishlist" onClick={handleWishlist}>
              ♥
            </button>
            <button className="btn btn-primary" onClick={handleAdd} disabled={outOfStock}>
              Add
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
