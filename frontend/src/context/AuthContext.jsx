import { createContext, useContext, useEffect, useState } from "react";
import api, { sessionId } from "../api/axios";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const u = localStorage.getItem("user");
    return u ? JSON.parse(u) : null;
  });
  const [table, setTableState] = useState(() => localStorage.getItem("table") || null);
  const [loading, setLoading] = useState(false);

  function setTable(t) {
    if (t) { localStorage.setItem("table", t); setTableState(String(t)); }
    else { localStorage.removeItem("table"); setTableState(null); }
  }

  function persist(data) {
    localStorage.setItem("access", data.access);
    localStorage.setItem("refresh", data.refresh);
    localStorage.setItem("user", JSON.stringify(data.user));
    setUser(data.user);
  }

  // ---- Customer: phone + OTP ----
  async function requestOtp(phone) {
    const { data } = await api.post("/auth/otp/request/", { phone });
    return data; // may include debug_code in dev
  }

  async function verifyOtp(phone, code, tableNumber, name) {
    const { data } = await api.post("/auth/otp/verify/", {
      phone, code, table: tableNumber ? Number(tableNumber) : null, name,
    });
    persist(data);
    if (data.table?.number) setTable(data.table.number);
    // merge any guest cart built before login
    try { await api.post("/cart/merge/", { session_id: sessionId() }); } catch (_) {}
    return data.user;
  }

  // ---- Staff: email + password ----
  async function staffLogin(email, password) {
    const { data } = await api.post("/auth/login/", { email, password });
    persist(data);
    return data.user;
  }

  function logout() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    localStorage.removeItem("user");
    setUser(null);
  }

  useEffect(() => {
    if (localStorage.getItem("access")) {
      setLoading(true);
      api.get("/auth/profile/")
        .then(({ data }) => { setUser(data); localStorage.setItem("user", JSON.stringify(data)); })
        .catch(() => {})
        .finally(() => setLoading(false));
    }
  }, []);

  return (
    <AuthContext.Provider value={{
      user, table, loading, setTable,
      requestOtp, verifyOtp, staffLogin, logout,
    }}>
      {children}
    </AuthContext.Provider>
  );
}
