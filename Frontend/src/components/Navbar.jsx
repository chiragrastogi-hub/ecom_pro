import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import { useTheme } from "../context/ThemeContext";

export default function Navbar() {
  const { isAuthenticated, isAdmin, user, logout } = useAuth();
  const { count } = useCart();
  const { theme, toggle } = useTheme();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <header className={`navbar ${isAdmin ? "navbar-admin" : ""}`}>
      <div className="navbar-inner container">
        <Link to={isAdmin ? "/admin" : "/"} className="brand">
          Golden<span>Response</span>
          {isAdmin && <em className="brand-badge">Admin</em>}
        </Link>

        {isAdmin ? (
          // --- Admin console navigation ---
          <nav className="nav-links">
            <NavLink to="/admin" end>
              Dashboard
            </NavLink>
            <NavLink to="/admin?tab=products">Products</NavLink>
            <NavLink to="/admin?tab=categories">Categories</NavLink>
            <NavLink to="/admin?tab=orders">Orders</NavLink>
          </nav>
        ) : (
          // --- Customer storefront navigation ---
          <nav className="nav-links">
            <NavLink to="/" end>
              Home
            </NavLink>
            <NavLink to="/products">Products</NavLink>
            {isAuthenticated && <NavLink to="/wishlist">Wishlist</NavLink>}
            {isAuthenticated && <NavLink to="/orders">My Orders</NavLink>}
          </nav>
        )}

        <div className="nav-actions">
          <button className="icon-btn" onClick={toggle} title="Toggle theme">
            {theme === "dark" ? "\u2600" : "\u263e"}
          </button>

          {/* Cart is a customer-only feature */}
          {!isAdmin && (
            <Link to="/cart" className="cart-link" title="Cart">
              Cart
              {count > 0 && <span className="badge">{count}</span>}
            </Link>
          )}

          {isAuthenticated ? (
            <div className="user-menu">
              <Link to="/profile" className="user-name">
                {user?.full_name || user?.username}
              </Link>
              <button className="btn btn-ghost" onClick={handleLogout}>
                Logout
              </button>
            </div>
          ) : (
            <>
              <Link to="/login" className="btn btn-ghost">
                Login
              </Link>
              <Link to="/register" className="btn btn-primary">
                Sign up
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
