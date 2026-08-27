import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

export default function Navbar() {
  const { user, table, logout, setTable } = useAuth();
  const { count } = useCart();
  const nav = useNavigate();

  function handleLogout() {
    logout();
    setTable(null);
    nav("/");
  }

  return (
    <nav className="glass sticky top-3 mx-4 my-3 px-5 py-3 flex items-center gap-4">
      <Link to="/" className="text-xl font-bold text-amber-400">Resto<span className="text-white">Max</span></Link>
      <Link to="/menu" className="text-slate-300 hover:text-white">Menu</Link>
      <Link to="/cart" className="text-slate-300 hover:text-white">
        Cart {count > 0 && <span className="ml-1 bg-amber-500 text-black text-xs rounded-full px-2">{count}</span>}
      </Link>
      {table && <span className="text-xs bg-amber-500/15 text-amber-300 rounded-full px-3 py-1">Table {table}</span>}
      <div className="ml-auto flex items-center gap-3">
        {user ? (
          <>
            <Link to="/dashboard" className="btn btn-ghost">
              {user.role === "CUSTOMER" ? (user.display_name || "My Orders") : user.role}
            </Link>
            <button className="btn btn-primary" onClick={handleLogout}>Logout</button>
          </>
        ) : (
          <>
            <Link to="/login" className="btn btn-primary">Login</Link>
            <Link to="/staff/login" className="text-slate-400 text-sm hover:text-white">Staff</Link>
          </>
        )}
      </div>
    </nav>
  );
}
