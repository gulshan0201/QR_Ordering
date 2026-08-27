import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import api from "../api/axios";
import { useCart } from "../context/CartContext";
import { useAuth } from "../context/AuthContext";

export default function Cart() {
  const { cart, update, remove, refresh } = useCart();
  const { user, table } = useAuth();
  const [coupon, setCoupon] = useState("");
  const [type, setType] = useState("DINE_IN");
  const nav = useNavigate();

  async function checkout() {
    if (!user) { toast.info("Login to place your order"); nav("/login"); return; }
    try {
      const { data } = await api.post("/orders/checkout/", { order_type: type, coupon });
      toast.success(`Order ${data.order_number} placed! ₹${data.total}`);
      await refresh();
      nav("/dashboard");
    } catch (e) {
      toast.error(e.response?.data?.detail || "Checkout failed");
    }
  }

  if (!cart.items?.length)
    return <div className="glass p-10 text-center text-slate-300">Your cart is empty.</div>;

  return (
    <div className="grid md:grid-cols-3 gap-6">
      <div className="md:col-span-2 glass p-5">
        <h2 className="font-semibold mb-4">Your Cart {table && <span className="text-amber-400 text-sm">· Table {table}</span>}</h2>
        {cart.items.map((it) => (
          <div key={it.id} className="flex items-center gap-3 py-3 border-b border-slate-700/50">
            <div className="flex-1">
              <div className="font-medium">{it.name}</div>
              <div className="text-slate-400 text-sm">₹{it.price} each</div>
            </div>
            <input type="number" min="1" value={it.quantity} className="input w-16"
              onChange={(e) => update(it.id, Number(e.target.value))} />
            <div className="w-20 text-right text-amber-400">₹{it.line_total}</div>
            <button className="btn btn-ghost" onClick={() => remove(it.id)}>✕</button>
          </div>
        ))}
      </div>
      <div className="glass p-5 h-fit">
        <h3 className="font-semibold mb-3">Checkout</h3>
        <label className="text-sm text-slate-400">Order type</label>
        <select className="input mb-3" value={type} onChange={(e) => setType(e.target.value)}>
          <option value="DINE_IN">Dine-In</option>
          <option value="TAKE_AWAY">Take Away</option>
          <option value="DELIVERY">Home Delivery</option>
        </select>
        <label className="text-sm text-slate-400">Coupon (try WELCOME10)</label>
        <input className="input mb-4" value={coupon} onChange={(e) => setCoupon(e.target.value)} placeholder="Coupon code" />
        <div className="flex justify-between mb-2"><span>Subtotal</span><span>₹{cart.subtotal}</span></div>
        <p className="text-xs text-slate-500 mb-4">GST (5%) applied at checkout. {type === "DINE_IN" && table ? `Billed to Table ${table}.` : ""}</p>
        <button className="btn btn-primary w-full" onClick={checkout}>Place Order</button>
      </div>
    </div>
  );
}
