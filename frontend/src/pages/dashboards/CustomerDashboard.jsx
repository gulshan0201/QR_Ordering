import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../../api/axios";
import { useAuth } from "../../context/AuthContext";

const FLOW = ["PENDING", "ACCEPTED", "PREPARING", "READY", "DELIVERED"];
const LABEL = { PENDING: "Placed", ACCEPTED: "Accepted", PREPARING: "Cooking", READY: "Ready", DELIVERED: "Served" };

function Timeline({ status }) {
  if (status === "CANCELLED")
    return <span className="text-red-400 text-sm font-semibold">Cancelled</span>;
  const idx = FLOW.indexOf(status);
  return (
    <div className="flex items-center gap-1 mt-3">
      {FLOW.map((s, i) => (
        <div key={s} className="flex-1 flex flex-col items-center">
          <div className={`h-2 w-full rounded-full ${i <= idx ? "bg-amber-500" : "bg-slate-700"}`} />
          <span className={`text-[10px] mt-1 ${i <= idx ? "text-amber-300" : "text-slate-500"}`}>{LABEL[s]}</span>
        </div>
      ))}
    </div>
  );
}

export default function CustomerDashboard() {
  const { user, table } = useAuth();
  const [orders, setOrders] = useState([]);
  const nav = useNavigate();

  async function load() {
    try { const { data } = await api.get("/orders/"); setOrders(data.results || data); } catch (_) {}
  }
  useEffect(() => { load(); const t = setInterval(load, 7000); return () => clearInterval(t); }, []);

  const active = orders.filter((o) => !["DELIVERED", "CANCELLED"].includes(o.status));
  const past = orders.filter((o) => ["DELIVERED", "CANCELLED"].includes(o.status));
  const spent = orders.reduce((s, o) => s + Number(o.total), 0);

  return (
    <div className="grid gap-6">
      {/* hero */}
      <div className="glass p-6 flex items-center justify-between flex-wrap gap-4">
        <div>
          <div className="text-slate-400 text-sm">Welcome back</div>
          <h2 className="text-2xl font-bold">{user.display_name || "Guest"} 👋</h2>
          <div className="text-slate-400 text-sm mt-1">{user.phone}</div>
        </div>
        <div className="flex gap-3">
          {table && (
            <div className="text-center px-5 py-3 rounded-xl bg-amber-500/10">
              <div className="text-xs text-slate-400">Your table</div>
              <div className="text-2xl font-bold text-amber-400">#{table}</div>
            </div>
          )}
          <div className="text-center px-5 py-3 rounded-xl bg-slate-700/30">
            <div className="text-xs text-slate-400">Orders</div>
            <div className="text-2xl font-bold">{orders.length}</div>
          </div>
          <div className="text-center px-5 py-3 rounded-xl bg-slate-700/30">
            <div className="text-xs text-slate-400">Total spent</div>
            <div className="text-2xl font-bold">₹{spent.toFixed(0)}</div>
          </div>
        </div>
      </div>

      <div className="flex gap-3">
        <button className="btn btn-primary" onClick={() => nav("/menu")}>+ Order more</button>
        <button className="btn btn-ghost" onClick={() => nav("/cart")}>View cart</button>
      </div>

      {/* live orders */}
      <div>
        <h3 className="font-semibold mb-3">Live Orders</h3>
        {active.length === 0 ? (
          <div className="glass p-6 text-slate-400 text-sm">No active orders. Hungry? Hit “Order more”.</div>
        ) : (
          <div className="grid md:grid-cols-2 gap-4">
            {active.map((o) => (
              <div key={o.id} className="glass p-5">
                <div className="flex justify-between items-center">
                  <span className="font-semibold">{o.order_number}</span>
                  <span className="text-amber-400 font-bold">₹{o.total}</span>
                </div>
                <div className="text-slate-400 text-sm mt-1">
                  {o.items.map((it) => `${it.quantity}× ${it.name}`).join(", ")}
                </div>
                <Timeline status={o.status} />
              </div>
            ))}
          </div>
        )}
      </div>

      {/* history */}
      {past.length > 0 && (
        <div>
          <h3 className="font-semibold mb-3">Past Orders</h3>
          <div className="glass divide-y divide-slate-700/40">
            {past.map((o) => (
              <div key={o.id} className="flex items-center justify-between px-5 py-3">
                <div>
                  <div className="font-medium">{o.order_number}</div>
                  <div className="text-slate-400 text-xs">{o.items.length} items · {o.order_type}</div>
                </div>
                <div className="text-right">
                  <div className="text-amber-400">₹{o.total}</div>
                  <div className="text-xs text-slate-400">{o.status}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
