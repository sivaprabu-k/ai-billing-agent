import { useState } from "react";
import DashboardLayout from "./components/layout/DashboardLayout";
import Dashboard from "./pages/Dashboard";
import Customers from "./pages/Customers";
import Invoices from "./pages/Invoices";
import Login from "./pages/Login";
import Payments from "./pages/Payments";
import { AuthProvider, useAuth } from "./context/AuthContext";

function AppContent() {
  const { isAuthenticated } = useAuth();

  const [activePage, setActivePage] = useState("Dashboard");

  if (!isAuthenticated) {
    return <Login />;
  }

  return (
    <DashboardLayout
      activePage={activePage}
      onNavigate={setActivePage}
    >
      {activePage === "Dashboard" ? (
        <Dashboard />
      ) : activePage === "Customers" ? (
        <Customers />
      ) : activePage === "Invoices" ? (
        <Invoices />
      ) : activePage === "Payments" ? (
        <Payments />
      ) : (
        <div className="rounded-xl border border-white/10 bg-[#110D1D] p-8 text-center">
          <h2 className="text-xl font-semibold text-white">
            {activePage}
          </h2>
          <p className="mt-2 text-sm text-gray-400">
            This module is coming soon.
          </p>
        </div>
      )}
    </DashboardLayout>
  );
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
