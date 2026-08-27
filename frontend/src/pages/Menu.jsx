import { useEffect, useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import api from "../api/axios";
import { useCart } from "../context/CartContext";
import { useAuth } from "../context/AuthContext";

// emoji + gradient fallback when an image is missing or fails to load
const EMOJI = [
  [/tikka|paneer/i, "🧀"], [/chicken/i, "🍗"], [/biryani|rice/i, "🍚"],
  [/naan|bread|roti/i, "🫓"], [/chai|tea/i, "🍵"], [/soda|lime|juice|drink/i, "🥤"],
  [/gulab|jamun|dessert|sweet/i, "🍮"], [/masala|curry|butter/i, "🍛"],
];
const GRADIENTS = [
  "from-amber-500/30 to-orange-600/20", "from-rose-500/30 to-pink-600/20",
  "from-emerald-500/30 to-teal-600/20", "from-sky-500/30 to-indigo-600/20",
  "from-violet-500/30 to-purple-600/20",
];
function emojiFor(name) {
  for (const [re, e] of EMOJI) if (re.test(name)) return e;
  return "🍽️";
}

function FoodImage({ item, idx }) {
  const [failed, setFailed] = useState(false);
  const src = item.image_url || item.image;
  if (src && !failed) {
    return (
      <img src={src} alt={item.name} onError={() => setFailed(true)}
        className="h-40 w-full object-cover" loading="lazy" />
    );
  }
  return (
    <div className={`h-40 w-full flex items-center justify-center text-6xl bg-gradient-to-br ${GRADIENTS[idx % GRADIENTS.length]}`}>
      {emojiFor(item.name)}
    </div>
  );
}

export default function Menu() {
  const [items, setItems] = useState(null);
  const [cats, setCats] = useState([]);
  const [active, setActive] = useState(null);
  const { add } = useCart();
  const { user, table, setTable } = useAuth();
  const [params] = useSearchParams();
  const nav = useNavigate();
  const qsTable = params.get("table");

  useEffect(() => { if (qsTable) setTable(qsTable); }, [qsTable, setTable]);

  useEffect(() => {
    api.get("/categories/?is_active=true").then(({ data }) => setCats(data.results || data));
    api.get("/menu/").then(({ data }) => setItems(data.results || data));
  }, []);

  const shown = active ? items?.filter((i) => i.category === active) : items;

  async function addItem(i) {
    if (!i.is_available) return;
    if (!user) {
      toast.info("Please login with your phone to start ordering");
      nav(table ? `/login?table=${table}` : "/login");
      return;
    }
    try { await add(i.id, 1); toast.success(`${i.name} added`); }
    catch { toast.error("Could not add"); }
  }

  return (
    <div>
      {table && (
        <div className="glass px-4 py-2 mb-4 flex items-center justify-between">
          <span className="text-amber-300">🍽️ Ordering for <b>Table {table}</b></span>
          {!user && <button className="btn btn-primary" onClick={() => nav(`/login?table=${table}`)}>Login to order</button>}
        </div>
      )}

      <div className="flex gap-2 flex-wrap mb-5">
        <button className={`btn ${!active ? "btn-primary" : "btn-ghost"}`} onClick={() => setActive(null)}>All</button>
        {cats.map((c) => (
          <button key={c.id} className={`btn ${active === c.id ? "btn-primary" : "btn-ghost"}`} onClick={() => setActive(c.id)}>{c.name}</button>
        ))}
      </div>

      {!items ? (
        <div className="grid md:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => <div key={i} className="skeleton h-64" />)}
        </div>
      ) : (
        <div className="grid md:grid-cols-3 gap-5">
          {shown.map((i, idx) => (
            <div key={i.id} className={`glass overflow-hidden flex flex-col ${!i.is_available ? "opacity-60" : ""}`}>
              <div className="relative">
                <FoodImage item={i} idx={idx} />
                <span className={`absolute top-2 right-2 text-xs px-2 py-0.5 rounded ${i.is_veg ? "bg-green-600" : "bg-red-600"}`}>{i.is_veg ? "VEG" : "NON-VEG"}</span>
                {!i.is_available && (
                  <span className="absolute inset-0 flex items-center justify-center bg-black/50 text-red-300 font-bold">Not available</span>
                )}
              </div>
              <div className="p-5 flex flex-col flex-1">
                <div className="flex justify-between items-start">
                  <h3 className="font-semibold">{i.name}</h3>
                  <span className="text-xs text-amber-300">★ {i.rating}</span>
                </div>
                <p className="text-slate-400 text-sm mt-1 flex-1">{i.description || `${i.prep_time} min · freshly made`}</p>
                <div className="flex items-center justify-between mt-3">
                  <div>
                    {i.offer_price ? (
                      <span><span className="text-amber-400 font-bold">₹{i.effective_price}</span> <span className="line-through text-slate-500 text-sm">₹{i.price}</span></span>
                    ) : (
                      <span className="text-amber-400 font-bold">₹{i.effective_price}</span>
                    )}
                  </div>
                  {i.is_available ? (
                    <button className="btn btn-primary" onClick={() => addItem(i)}>Add +</button>
                  ) : (
                    <span className="text-xs text-red-400 font-semibold">Sold out</span>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
