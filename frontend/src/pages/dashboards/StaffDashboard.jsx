import { useEffect, useState } from "react";
import { toast } from "react-toastify";
import api from "../../api/axios";

export default function StaffDashboard() {
  const [orders, setOrders] = useState([]);

  async function load() {
    const { data } = await api.get("/orders/");
    setOrders(data.results || data);
  }
  useEffect(() => { load(); }, []);

  async function deliver(o) {
    try { await api.post(`/orders/${o.id}/transition/`, { status: "DELIVERED" }); toast.success("Delivered"); load(); }
    catch (e) { toast.error(e.response?.data?.detail || "Failed"); }
  }
  async function pay(o, method) {
    try { await api.post("/payments/", { order: o.id, method, amount: o.total }); toast.success(`Paid via ${method}`); load(); }
    catch { toast.error("Payment failed"); }
  }

  return (
    <div className="grid gap-5">
      <h2 className="text-2xl font-bold">Floor & Billing</h2>
      <div className="glass p-5 overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="text-slate-400 text-left">
            <tr><th className="py-2">Order</th><th>Type</th><th>Status</th><th>Total</th><th>Payment</th><th>Actions</th></tr>
          </thead>
          <tbody>
            {orders.map((o) => (
              <tr key={o.id} className="border-t border-slate-700/40">
                <td className="py-2">{o.order_number}</td>
                <td>{o.order_type}</td>
                <td><span className="text-amber-300">{o.status}</span></td>
                <td>₹{o.total}</td>
                <td>{o.payment_status}</td>
                <td className="flex gap-2 py-2">
                  {o.status === "READY" && <button className="btn btn-ghost" onClick={() => deliver(o)}>Deliver</button>}
                  {o.payment_status === "UNPAID" && <>
                    <button className="btn btn-primary" onClick={() => pay(o, "CASH")}>Cash</button>
                    <button className="btn btn-ghost" onClick={() => pay(o, "UPI")}>UPI</button>
                  </>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
