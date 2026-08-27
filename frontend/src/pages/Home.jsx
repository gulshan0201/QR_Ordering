import { Link } from "react-router-dom";

export default function Home() {
  return (
    <div className="grid gap-6">
      <section className="glass p-10 text-center">
        <h1 className="text-4xl font-bold mb-3">Welcome to <span className="text-amber-400">RestoMax</span></h1>
        <p className="text-slate-300 max-w-2xl mx-auto">
          A role-based restaurant platform — contactless QR ordering, live kitchen
          coordination, payments, reservations, inventory and management analytics,
          all on one authoritative data layer.
        </p>
        <div className="mt-6 flex gap-3 justify-center">
          <Link to="/menu" className="btn btn-primary">Browse Menu</Link>
          <Link to="/login" className="btn btn-ghost">Login with Phone</Link>
        </div>
        <p className="text-slate-500 text-sm mt-4">Scan the QR on your table to start — or browse the menu here.</p>
      </section>
      <section className="grid md:grid-cols-3 gap-4">
        {[
          ["Contactless Ordering", "Scan the table QR and order in seconds — no waiting for a menu."],
          ["Live Order Tracking", "Six-state lifecycle keeps kitchen, floor and customer in sync."],
          ["Management Analytics", "KPIs, best-sellers, low-stock alerts and exportable reports."],
        ].map(([t, d]) => (
          <div key={t} className="glass p-6">
            <h3 className="font-semibold text-amber-300 mb-2">{t}</h3>
            <p className="text-slate-300 text-sm">{d}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
