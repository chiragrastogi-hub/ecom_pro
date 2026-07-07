export default function Footer() {
  return (
    <footer className="footer">
      <div className="container footer-inner">
        <p>© {new Date().getFullYear()} Golden Response. All rights reserved.</p>
        <p className="muted">A demo 3-tier e-commerce app — React · FastAPI · SQLite.</p>
      </div>
    </footer>
  );
}
