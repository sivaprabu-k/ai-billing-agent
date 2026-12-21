
import { LogOut, LayoutDashboard, UserCircle } from "lucide-react";
import { useCustomerAuth } from "../../context/CustomerAuthContext";

interface CustomerLayoutProps {
  children: React.ReactNode;
  activePage: string;
  onNavigate: (page: string) => void;
}

const CustomerLayout = ({
  children,
  activePage,
  onNavigate,
}: CustomerLayoutProps) => {
  const { customer, logout } = useCustomerAuth();

  const handleLogout = async () => {
    await logout();
    window.history.pushState({}, "", "/customer/login");
    window.dispatchEvent(new PopStateEvent("popstate"));
  };

  return (
    <div className="min-h-screen bg-[#080611] text-white">
      <header className="border-b border-white/10 bg-[#0d0d11]">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div>
            <h1 className="text-xl font-bold text-purple-400">
              Billing Portal
            </h1>
            <p className="text-xs text-gray-400">
              Manage your billing and payments
            </p>
          </div>

          <div className="flex items-center gap-5">
            <div className="hidden text-right sm:block">
              <p className="text-sm font-medium">{customer?.name}</p>
              <p className="text-xs text-gray-400">{customer?.email}</p>
            </div>

            <button
              onClick={handleLogout}
              className="flex items-center gap-2 rounded-lg border border-white/10 px-3 py-2 text-sm text-gray-300 transition hover:border-purple-500 hover:text-white"
            >
              <LogOut size={16} />
              Logout
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto flex max-w-7xl gap-8 px-6 py-8">
        <aside className="hidden w-60 shrink-0 md:block">
          <nav className="space-y-2">
            <button
              onClick={() => onNavigate("Dashboard")}
              className={`flex w-full items-center gap-3 rounded-lg px-4 py-3 text-sm transition ${
                activePage === "Dashboard"
                  ? "bg-purple-600/20 text-purple-400"
                  : "text-gray-400 hover:bg-white/5 hover:text-white"
              }`}
            >
              <LayoutDashboard size={18} />
              Dashboard
            </button>

            <div className="mt-6 border-t border-white/10 pt-5">
              <div className="flex items-center gap-3 px-4 py-2 text-sm text-gray-400">
                <UserCircle size={18} />
                Customer Account
              </div>
            </div>
          </nav>
        </aside>

        <main className="min-w-0 flex-1">{children}</main>
      </div>
    </div>
  );
};

export default CustomerLayout;
