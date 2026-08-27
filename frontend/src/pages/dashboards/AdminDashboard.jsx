import { useEffect, useState } from "react";
import { Line } from "react-chartjs-2";
import { toast } from "react-toastify";
import {
  Chart, CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, Filler,
} from "chart.js";
import api from "../../api/axios";

Chart.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, Filler);

function KpiCard({ icon, label, value, accent }) {
  return (
    <div className="glass p-4 relative overflow-hidden">
      <div className={`absolute -right-3 -top-3 text-5xl opacity-20`}>{icon}</div>
      <div className="text-slate-400 text-xs uppercase tracking-wide">{label}</div>
      <div className={`text-2xl font-bold mt-1 ${accent || "text-amber-400"}`}>{value}</div>
    </div>
  );
}

export default function AdminDashboard() {
  const [d, setD] = useState(null);
  const [pending, setPending] = useState([]);

  async function loadDash() {
    try { const { data } = await api.get("/dashboard/"); setD(data); } catch (_) {}
  }
  async function loadPending() {
    try { const { data } = await api.get("/orders/?status=PENDING"); setPending(data.results || data); } catch (_) {}
  }
  useEffect(() => {
    loadDash(); loadPending();
    const t = setInterval(() => { loadDash(); loadPending(); }, 7000);
    return () => clearInterval(t);
  }, []);

  async function decide(order, status) {
    try {
      await api.post(`/orders/${order.id}/transition/`, { status });
      toast.success(status === "ACCEPTED" ? `Approved — sent to kitchen` : `Order rejected`);
      loadPending(); loadDash();
    } catch (e) { toast.error(e.response?.data?.detail || "Failed"); }
  }

  function downloadReport(fmt) {
    const url = `${import.meta.env.VITE_API_BASE || "/api"}/reports/sales/${fmt}/?period=weekly`;
    api.get(url, { responseType: "blob" }).then(({ data }) => {
      const href = URL.createObjectURL(data);
      const a = document.createElement("a");
      a.href = href; a.download = `sales_weekly.${fmt === "pdf" ? "pdf" : "xlsx"}`; a.click();
      URL.revokeObjectURL(href);
    });
  }

  if (!d)
    return <div className="grid md:grid-cols-4 gap-4">{Array.from({ length: 8 }).map((_, i) => <div key={i} className="skeleton h-20" />)}</div>;

  const k = d.kpis;
  const chartData = {
    labels: d.revenue_series.map((s) => s.date.slice(5)),
    datasets: [{
      label: "Revenue", data: d.revenue_series.map((s) => s.revenue),
      borderColor: "#f59e0b", backgroundColor: "rgba(245,158,11,.15)",
      fill: true, tension: 0.35, pointRadius: 3,
    }],
  };

  return (
    <div className="grid gap-6">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h2 className="text-2xl font-bold">Management Dashboard</h2>
        <span className="text-slate-400 text-sm">Auto-refreshing · live</span>
      </div>

      {/* PENDING APPROVALS — the manager's action queue */}
      <div className="glass p-5 border-l-4 border-amber-500">
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-semibold">🔔 Pending Approvals</h3>
          <span className="text-xs bg-amber-500 text-black rounded-full px-2 py-0.5 font-bold">{pending.length}</span>
        </div>
        {pending.length === 0 ? (
          <p className="text-slate-400 text-sm">No orders waiting. New orders will appear here for approval.</p>
        ) : (
          <div className="grid md:grid-cols-2 gap-3">
            {pending.map((o) => (
              <div key={o.id} className="rounded-xl bg-slate-800/50 p-4 border border-slate-700/50">
                <div className="flex justify-between items-center">
                  <span className="font-semibold">{o.order_number}</span>
                  <div className="flex items-center gap-2">
                    {o.table_number && <span className="text-xs bg-amber-500/15 text-amber-300 rounded px-2 py-0.5">Table {o.table_number}</span>}
                    <span className="text-amber-400 font-bold">₹{o.total}</span>
                  </div>
                </div>
                <div className="text-sm text-slate-300 my-2">
                  {o.items.map((it) => `${it.quantity}× ${it.name}`).join(", ")}
                </div>
                <div className="flex gap-2">
                  <button className="btn btn-primary flex-1 text-sm" onClick={() => decide(o, "ACCEPTED")}>✓ Approve</button>
                  <button className="btn btn-ghost text-sm" onClick={() => decide(o, "CANCELLED")}>Reject</button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* KPIs */}
      <div className="grid md:grid-cols-4 gap-4">
        <KpiCard icon="🧾" label="Total Orders" value={k.total_orders} />
        <KpiCard icon="💰" label="Total Revenue" value={`₹${k.total_revenue.toFixed(0)}`} accent="text-green-400" />
        <KpiCard icon="📅" label="Today's Orders" value={k.todays_orders} />
        <KpiCard icon="⚡" label="Today's Revenue" value={`₹${k.todays_revenue.toFixed(0)}`} accent="text-green-400" />
        <KpiCard icon="⏳" label="Pending" value={k.pending_orders} accent="text-amber-300" />
        <KpiCard icon="✅" label="Completed" value={k.completed_orders} />
        <KpiCard icon="📊" label="Avg Order" value={`₹${k.avg_order_value.toFixed(0)}`} />
        <KpiCard icon="🍽️" label="Menu Items" value={k.menu_items} />
      </div>

      <div className="grid md:grid-cols-3 gap-6">
        <div className="glass p-5 md:col-span-2">
          <h3 className="font-semibold mb-3">7-Day Revenue</h3>
          <Line data={chartData} options={{ plugins: { legend: { display: false } }, scales: { y: { grid: { color: "rgba(148,163,184,.1)" } }, x: { grid: { display: false } } } }} />
        </div>
        <div className="glass p-5">
          <h3 className="font-semibold mb-3">Low-Stock Alerts</h3>
          {d.low_stock_alerts.length === 0 ? <p className="text-slate-400 text-sm">All stocked up.</p> :
            d.low_stock_alerts.map((i) => (
              <div key={i.name} className="flex justify-between py-1.5 text-sm border-b border-slate-700/30">
                <span>{i.name}</span><span className="text-red-400 font-medium">{i.quantity} {i.unit}</span>
              </div>
            ))}
        </div>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <div className="glass p-5">
          <h3 className="font-semibold mb-3">🏆 Top Sellers</h3>
          {d.best_sellers.length === 0 ? <p className="text-slate-400 text-sm">No sales yet.</p> :
            d.best_sellers.map((b, idx) => (
              <div key={b.name} className="flex justify-between py-1.5 text-sm">
                <span>{["🥇","🥈","🥉","4.","5."][idx]} {b.name}</span>
                <span className="text-amber-400">{b.qty} sold</span>
              </div>
            ))}
        </div>
        <div className="glass p-5">
          <h3 className="font-semibold mb-3">📄 Export Reports</h3>
          <p className="text-slate-400 text-sm mb-3">Weekly sales summary.</p>
          <div className="flex gap-3">
            <button className="btn btn-primary" onClick={() => downloadReport("pdf")}>Download PDF</button>
            <button className="btn btn-ghost" onClick={() => downloadReport("excel")}>Download Excel</button>
          </div>
        </div>
      </div>
    </div>
  );
}
