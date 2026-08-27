import { useAuth } from "../context/AuthContext";
import AdminDashboard from "../pages/dashboards/AdminDashboard";
import KitchenDashboard from "../pages/dashboards/KitchenDashboard";
import StaffDashboard from "../pages/dashboards/StaffDashboard";
import CustomerDashboard from "../pages/dashboards/CustomerDashboard";

export default function DashboardDispatcher() {
  const { user } = useAuth();
  switch (user.role) {
    case "ADMIN":
    case "MANAGER":
      return <AdminDashboard />;
    case "CHEF":
      return <KitchenDashboard />;
    case "WAITER":
    case "CASHIER":
      return <StaffDashboard />;
    default:
      return <CustomerDashboard />;
  }
}
