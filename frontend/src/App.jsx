import { Routes, Route, Navigate } from "react-router-dom";
import Navbar from "./components/Navbar.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import DashboardDispatcher from "./components/DashboardDispatcher.jsx";
import Home from "./pages/Home.jsx";
import Menu from "./pages/Menu.jsx";
import Cart from "./pages/Cart.jsx";
import CustomerLogin from "./pages/CustomerLogin.jsx";
import StaffLogin from "./pages/StaffLogin.jsx";
import NotFound from "./pages/NotFound.jsx";

export default function App() {
  return (
    <>
      <Navbar />
      <main className="max-w-6xl mx-auto px-4 py-6">
        <Routes>
          {/* public */}
          <Route path="/" element={<Home />} />
          <Route path="/menu" element={<Menu />} />
          <Route path="/cart" element={<Cart />} />
          {/* QR deep-link target: /scan?table=N -> customer login carrying the table */}
          <Route path="/scan" element={<CustomerLogin />} />
          {/* auth */}
          <Route path="/login" element={<CustomerLogin />} />
          <Route path="/staff/login" element={<StaffLogin />} />
          {/* protected, dispatched by role */}
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <DashboardDispatcher />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
    </>
  );
}
