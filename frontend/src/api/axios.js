import axios from "axios";

const BASE = import.meta.env.VITE_API_BASE || "/api";

// stable guest session id for anonymous carts
function sessionId() {
  let sid = localStorage.getItem("session_id");
  if (!sid) {
    sid = "guest-" + Math.random().toString(36).slice(2) + Date.now().toString(36);
    localStorage.setItem("session_id", sid);
  }
  return sid;
}

const api = axios.create({ baseURL: BASE });

// request interceptor: inject bearer token + guest session id
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  config.headers["X-Session-ID"] = sessionId();
  return config;
});

// response interceptor: transparent refresh on 401, logout on refresh failure
let refreshing = null;
api.interceptors.response.use(
  (r) => r,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      const refresh = localStorage.getItem("refresh");
      if (!refresh) return doLogout(error);
      try {
        if (!refreshing) {
          refreshing = axios.post(`${BASE}/auth/refresh/`, { refresh });
        }
        const { data } = await refreshing;
        refreshing = null;
        localStorage.setItem("access", data.access);
        if (data.refresh) localStorage.setItem("refresh", data.refresh);
        original.headers.Authorization = `Bearer ${data.access}`;
        return api(original);
      } catch (e) {
        refreshing = null;
        return doLogout(error);
      }
    }
    return Promise.reject(error);
  }
);

function doLogout(error) {
  localStorage.removeItem("access");
  localStorage.removeItem("refresh");
  localStorage.removeItem("user");
  if (window.location.pathname.startsWith("/dashboard")) window.location.href = "/login";
  return Promise.reject(error);
}

export { sessionId };
export default api;
