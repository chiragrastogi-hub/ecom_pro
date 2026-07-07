import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { productApi, categoryApi } from "../services";
import ProductCard from "../components/ProductCard";
import Pagination from "../components/Pagination";
import Loader from "../components/Loader";
import EmptyState from "../components/EmptyState";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../api/client";

export default function ProductList() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [data, setData] = useState({ items: [], total: 0, page: 1, pages: 1 });
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const toast = useToast();

  const [search, setSearch] = useState(searchParams.get("search") || "");
  const category = searchParams.get("category") || "";
  const sort = searchParams.get("sort") || "newest";
  const page = parseInt(searchParams.get("page") || "1", 10);

  useEffect(() => {
    categoryApi.list().then(setCategories).catch(() => {});
  }, []);

  useEffect(() => {
    async function load() {
      setLoading(true);
      try {
        const params = { sort, page, page_size: 9 };
        if (searchParams.get("search")) params.search = searchParams.get("search");
        if (category) params.category = category;
        const result = await productApi.list(params);
        setData(result);
      } catch (e) {
        toast.error(getErrorMessage(e));
      } finally {
        setLoading(false);
      }
    }
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchParams]);

  const update = (patch) => {
    const next = Object.fromEntries(searchParams);
    Object.entries(patch).forEach(([k, v]) => {
      if (v === "" || v == null) delete next[k];
      else next[k] = v;
    });
    if (!("page" in patch)) next.page = "1";
    setSearchParams(next);
  };

  const submitSearch = (e) => {
    e.preventDefault();
    update({ search, page: "1" });
  };

  return (
    <div className="product-list-page">
      <div className="toolbar">
        <form className="search-bar" onSubmit={submitSearch}>
          <input
            type="text"
            placeholder="Search products..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <button className="btn btn-primary" type="submit">
            Search
          </button>
        </form>

        <div className="filters">
          <select value={category} onChange={(e) => update({ category: e.target.value })}>
            <option value="">All categories</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
          <select value={sort} onChange={(e) => update({ sort: e.target.value })}>
            <option value="newest">Newest</option>
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
            <option value="rating">Top rated</option>
          </select>
        </div>
      </div>

      {loading ? (
        <Loader />
      ) : data.items.length === 0 ? (
        <EmptyState title="No products found" message="Try adjusting your search or filters." />
      ) : (
        <>
          <p className="muted result-count">{data.total} product(s)</p>
          <div className="product-grid">
            {data.items.map((p) => (
              <ProductCard key={p.id} product={p} />
            ))}
          </div>
          <Pagination page={data.page} pages={data.pages} onChange={(p) => update({ page: String(p) })} />
        </>
      )}
    </div>
  );
}
