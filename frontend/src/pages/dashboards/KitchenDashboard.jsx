import { useEffect, useState } from "react";
import { toast } from "react-toastify";
import api from "../../api/axios";

const COLUMNS = [
  { key: "ACCEPTED", title: "🆕 New / Accepted", next: "PREPARING", cta: "Start cooking", accent: "border-blue-500/40" },
  { key: "PREPARING", title: "🔥 Preparing", next: "READY", cta: "Mark ready", accent: "border-amber-500/40" },
  { key: "READY", title: "✅ Ready to serve", next: null, cta: null, accent: "border-green-500/40" },
];

function timeAgo(iso) {
  const mins = Math.floor((Date.now() - new Date(iso)) / 60000);
  if (mins < 1) return "just now";
  if (mins === 1) return "1 min ago";
  return `${mins} mins ago`;
}

export default function KitchenDashboard() {
  const [orders, setOrders] = useState([]);
  const [pulse, setPulse] = useState(false);

  async function load() {
    try {
      const { data } = await api.get("/orders/");
      setOrders(data.results || data);
    } catch (_) {}
  }
  useEffect(() => {
    load();
    const t = setInterval(() => { load(); setPulse((p) => !p); }, 6000);
    return () => clearInterval(t);
  }, []);

  async function move(o, status) {
    try {
      await api.post(`/orders/${o.id}/transition/`, { status });
      toast.success(`#${o.order_number} → ${status}`);
      load();
    } catch (e) { toast.error(e.response?.data?.detail || "Failed"); }
  }

  const byStatus = (k) => orders.filter((o) => o.status === k);

  return (
    <div className="grid gap-5">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold">Kitchen Display</h2>
          <p className="text-slate-400 text-sm">Live queue · auto-refreshes every 6s</p>
        </div>
        <div className="flex items-center gap-2 text-sm text-slate-400">
          <span className={`h-2.5 w-2.5 rounded-full ${pulse ? "bg-green-400" : "bg-green-600"}`} />
          Live
        </div>
      </div>

      <div className="grid md:grid-cols-3 gap-4">
        {COLUMNS.map((col) => {
          const list = byStatus(col.key);
          return (
            <div key={col.key} className={`glass p-4 border-t-2 ${col.accent}`}>
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-semibold">{col.title}</h3>
                <span className="text-xs bg-slate-700/60 rounded-full px-2 py-0.5">{list.length}</span>
              </div>
              <div className="grid gap-3">
                {list.length === 0 && <div className="text-slate-500 text-sm py-6 text-center">Nothing here</div>}
                {list.map((o) => (
                  <div key={o.id} className="rounded-xl bg-slate-800/50 p-4 border border-slate-700/50">
                    <div className="flex justify-between items-center">
                      <span className="font-semibold">{o.order_number}</span>
                      {o.table_number && <span className="text-xs bg-amber-500/15 text-amber-300 rounded px-2 py-0.5">T{o.table_number}</span>}
                    </div>
                    <div className="text-xs text-slate-400 mb-2">{timeAgo(o.created_at)} · {o.order_type}</div>
                    <ul className="text-sm text-slate-200 space-y-0.5 mb-3">
                      {o.items.map((it) => (
                        <li key={it.id} className="flex justify-between">
                          <span>{it.name}</span>
                          <span className="text-amber-300 font-semibold">×{it.quantity}</span>
                        </li>
                      ))}
                    </ul>
                    {col.next && (
                      <button className="btn btn-primary w-full text-sm" onClick={() => move(o, col.next)}>
                        {col.cta}
                      </button>
                    )}
                    {col.key === "READY" && (
                      <div className="text-center text-green-400 text-sm font-medium">Waiting for pickup</div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
