import { useEffect, useState } from "react";
import DashboardLayout from "./components/layout/DashboardLayout";
import Dashboard from "./pages/Dashboard";
import Customers from "./pages/Customers";
import Invoices from "./pages/Invoices";
import Login from "./pages/Login";
import Payments from "./pages/Payments";
import Disputes from "./pages/Disputes";
import Refunds from "./pages/Refunds";
import { AuthProvider, useAuth } from "./context/AuthContext";

const getPageFromPath = (pathname: string): string => {
  const slug = pathname.replace(/^\/+|\/+$/g, "").toLowerCase();

  if (!slug) return "Dashboard";

  const routes: Record<string, string> = {
    dashboard: "Dashboard",
    customers: "Customers",
    subscriptions: "Subscriptions",
    charges: "Charges",
    invoices: "Invoices",
    payments: "Payments",
    refunds: "Refunds",
    disputes: "Disputes",
    "ai-assistant": "AI Assistant",
    approvals: "Approvals",
    "audit-log": "Audit Log",
    settings: "Settings",
  };

  if (routes[slug]) {
    return routes[slug];
  }

  return slug
    .split("-")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
};

const getPathFromPage = (page: string): string => {
  if (page === "Dashboard") {
    return "/dashboard";
  }

  return `/${page.toLowerCase().replace(/\s+/g, "-")}`;
};

function AppContent() {
  const { isAuthenticated } = useAuth();

  const [activePage, setActivePage] = useState(() =>
    getPageFromPath(window.location.pathname),
  );

  useEffect(() => {
    const handlePopState = () => {
      setActivePage(getPageFromPath(window.location.pathname));
    };

    window.addEventListener("popstate", handlePopState);

    return () => {
      window.removeEventListener("popstate", handlePopState);
    };
  }, []);

  const handleNavigate = (page: string) => {
    const newPath = getPathFromPage(page);

    if (window.location.pathname !== newPath) {
      window.history.pushState({}, "", newPath);
    }

    setActivePage(page);
  };

  if (!isAuthenticated) {
    return <Login />;
  }

  return (
    <DashboardLayout
      activePage={activePage}
      onNavigate={handleNavigate}
    >
      {activePage === "Dashboard" ? (
        <Dashboard />
      ) : activePage === "Customers" ? (
        <Customers />
      ) : activePage === "Invoices" ? (
        <Invoices />
      ) : activePage === "Payments" ? (
        <Payments />
      ) : activePage === "Refunds" ? (
        <Refunds />
      ) : activePage === "Disputes" ? (
        <Disputes />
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
