import { createContext, useContext, useEffect, useState } from "react";
import api from "../api/axios";

const CartContext = createContext(null);
export const useCart = () => useContext(CartContext);

export function CartProvider({ children }) {
  const [cart, setCart] = useState({ items: [], subtotal: 0 });

  async function refresh() {
    try { const { data } = await api.get("/cart/"); setCart(data); } catch (_) {}
  }
  async function add(menuItem, quantity = 1) {
    const { data } = await api.post("/cart/add/", { menu_item: menuItem, quantity });
    setCart(data);
  }
  async function update(itemId, quantity) {
    const { data } = await api.patch(`/cart/items/${itemId}/`, { quantity });
    setCart(data);
  }
  async function remove(itemId) {
    const { data } = await api.delete(`/cart/items/${itemId}/`);
    setCart(data);
  }

  useEffect(() => { refresh(); }, []);
  const count = cart.items?.reduce((s, i) => s + i.quantity, 0) || 0;

  return (
    <CartContext.Provider value={{ cart, count, add, update, remove, refresh }}>
      {children}
    </CartContext.Provider>
  );
}
