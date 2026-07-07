import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { productApi, categoryApi } from "../services";
import ProductCard from "../components/ProductCard";
import Loader from "../components/Loader";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../api/client";

export default function Home() {
  const [featured, setFeatured] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  useEffect(() => {
    async function load() {
      try {
        const [prods, cats] = await Promise.all([
          productApi.list({ sort: "rating", page_size: 8 }),
          categoryApi.list(),
        ]);
        setFeatured(prods.items);
        setCategories(cats);
      } catch (e) {
        toast.error(getErrorMessage(e));
      } finally {
        setLoading(false);
      }
    }
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="home">
      <section className="hero">
        <div className="hero-content">
          <h1>Shop the essentials, delivered.</h1>
          <p>Quality products across electronics, fashion, home and more.</p>
          <Link to="/products" className="btn btn-primary btn-lg">
            Browse products
          </Link>
        </div>
      </section>

      {categories.length > 0 && (
        <section className="section">
          <h2>Shop by category</h2>
          <div className="category-grid">
            {categories.map((c) => (
              <Link key={c.id} to={`/products?category=${c.id}`} className="category-chip">
                {c.name}
              </Link>
            ))}
          </div>
        </section>
      )}

      <section className="section">
        <div className="section-head">
          <h2>Top rated</h2>
          <Link to="/products" className="link">
            View all →
          </Link>
        </div>
        {loading ? (
          <Loader />
        ) : (
          <div className="product-grid">
            {featured.map((p) => (
              <ProductCard key={p.id} product={p} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
