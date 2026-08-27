import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { toast } from "react-toastify";
import { useAuth } from "../context/AuthContext";

export default function StaffLogin() {
  const { staffLogin } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    try { await staffLogin(email, password); toast.success("Welcome back!"); nav("/dashboard"); }
    catch { toast.error("Invalid credentials"); }
    finally { setBusy(false); }
  }

  return (
    <div className="max-w-md mx-auto glass p-8">
      <h2 className="text-2xl font-bold mb-1">Staff Login</h2>
      <p className="text-slate-400 text-sm mb-5">Manager / Chef / Waiter / Cashier / Admin</p>
      <form onSubmit={submit} className="grid gap-3">
        <input className="input" type="email" placeholder="Email" value={email}
               onChange={(e) => setEmail(e.target.value)} required />
        <input className="input" type="password" placeholder="Password" value={password}
               onChange={(e) => setPassword(e.target.value)} required />
        <button className="btn btn-primary" disabled={busy}>{busy ? "…" : "Login"}</button>
      </form>
      <p className="text-slate-500 text-xs mt-4">
        Demo: manager@restomax.dev · chef@restomax.dev — password <b>Passw0rd!</b>
      </p>
      <p className="text-slate-400 text-sm mt-4">
        Customer? <Link to="/login" className="text-amber-400">Login with phone</Link>
      </p>
    </div>
  );
}
