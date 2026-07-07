import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { productApi, wishlistApi } from "../services";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../api/client";
import Loader from "../components/Loader";

export default function ProductDetail() {
  const { id } = useParams();
  const { isAuthenticated } = useAuth();
  const { addItem } = useCart();
  const toast = useToast();

  const [product, setProduct] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [qty, setQty] = useState(1);
  const [form, setForm] = useState({ rating: 5, comment: "" });

  const load = async () => {
    setLoading(true);
    try {
      const [p, r] = await Promise.all([productApi.get(id), productApi.reviews(id)]);
      setProduct(p);
      setReviews(r);
    } catch (e) {
      toast.error(getErrorMessage(e));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const handleAdd = async () => {
    if (!isAuthenticated) return toast.info("Please log in to add to cart");
    try {
      await addItem(product.id, qty);
      toast.success("Added to cart");
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  const handleWishlist = async () => {
    if (!isAuthenticated) return toast.info("Please log in to use your wishlist");
    try {
      await wishlistApi.add(product.id);
      toast.success("Added to wishlist");
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  const submitReview = async (e) => {
    e.preventDefault();
    if (!isAuthenticated) return toast.info("Please log in to review");
    try {
      await productApi.addReview(id, { rating: Number(form.rating), comment: form.comment });
      toast.success("Review submitted");
      setForm({ rating: 5, comment: "" });
      load();
    } catch (err) {
      toast.error(getErrorMessage(err));
    }
  };

  if (loading) return <Loader />;
  if (!product) return null;

  const outOfStock = product.stock <= 0;

  return (
    <div className="product-detail">
      <div className="detail-grid">
        <div className="detail-media">
          <img src={product.image_url} alt={product.title} />
        </div>
        <div className="detail-info">
          <h1>{product.title}</h1>
          <div className="product-meta">
            <span className="rating">★ {product.rating.toFixed(1)}</span>
            <span className="muted">({product.review_count} reviews)</span>
            {product.category && <span className="tag">{product.category.name}</span>}
          </div>
          <p className="price price-lg">${product.price.toFixed(2)}</p>
          <p className="description">{product.description}</p>
          <p className={outOfStock ? "stock stock-out" : "stock stock-in"}>
            {outOfStock ? "Out of stock" : `${product.stock} in stock`}
          </p>

          {!outOfStock && (
            <div className="buy-row">
              <input
                type="number"
                min="1"
                max={product.stock}
                value={qty}
                onChange={(e) => setQty(Math.max(1, Number(e.target.value)))}
              />
              <button className="btn btn-primary" onClick={handleAdd}>
                Add to cart
              </button>
              <button className="btn btn-ghost" onClick={handleWishlist}>
                ♥ Wishlist
              </button>
            </div>
          )}
        </div>
      </div>

      <section className="reviews">
        <h2>Reviews</h2>
        {reviews.length === 0 ? (
          <p className="muted">No reviews yet. Be the first!</p>
        ) : (
          <ul className="review-list">
            {reviews.map((r) => (
              <li key={r.id} className="review-item">
                <div className="rating">{"★".repeat(r.rating)}{"☆".repeat(5 - r.rating)}</div>
                <p>{r.comment}</p>
                <span className="muted">{new Date(r.created_at).toLocaleDateString()}</span>
              </li>
            ))}
          </ul>
        )}

        {isAuthenticated && (
          <form className="review-form card" onSubmit={submitReview}>
            <h3>Write a review</h3>
            <label>
              Rating
              <select
                value={form.rating}
                onChange={(e) => setForm({ ...form, rating: e.target.value })}
              >
                {[5, 4, 3, 2, 1].map((n) => (
                  <option key={n} value={n}>
                    {n} star{n > 1 ? "s" : ""}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Comment
              <textarea
                rows="3"
                value={form.comment}
                onChange={(e) => setForm({ ...form, comment: e.target.value })}
                placeholder="Share your thoughts..."
              />
            </label>
            <button className="btn btn-primary" type="submit">
              Submit review
            </button>
          </form>
        )}
      </section>
    </div>
  );
}
