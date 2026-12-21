import { useEffect, useState } from "react";
import {
  FileText,
  CheckCircle,
  Clock,
  Wallet,
  AlertCircle,
  MessageSquare,
  RefreshCw,
} from "lucide-react";

import { getCustomerDashboard } from "../../services/customerDashboardService";
import type {
  CustomerDashboardResponse,
} from "../../types/customerDashboard";

const formatCurrency = (value: number | string) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(Number(value));

const formatDate = (value: string) =>
  new Date(value).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });

const statusStyles: Record<string, string> = {
  Paid: "bg-green-500/10 text-green-400",
  Successful: "bg-green-500/10 text-green-400",
  Pending: "bg-yellow-500/10 text-yellow-400",
  Issued: "bg-blue-500/10 text-blue-400",
  "Partially Paid": "bg-orange-500/10 text-orange-400",
  Overdue: "bg-red-500/10 text-red-400",
  Failed: "bg-red-500/10 text-red-400",
  Cancelled: "bg-gray-500/10 text-gray-400",
};

const getStatusStyle = (status: string) =>
  statusStyles[status] ?? "bg-gray-500/10 text-gray-400";

const CustomerDashboard = () => {
  const [dashboard, setDashboard] =
    useState<CustomerDashboardResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDashboard = async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getCustomerDashboard();
      setDashboard(data);
    } catch {
      setError("Unable to load your dashboard. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboard();
  }, []);

  if (loading) {
    return (
      <div className="flex min-h-80 items-center justify-center">
        <RefreshCw className="animate-spin text-purple-400" size={28} />
        <span className="ml-3 text-sm text-gray-400">
          Loading dashboard...
        </span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-xl border border-red-500/20 bg-red-500/5 p-8 text-center">
        <AlertCircle className="mx-auto mb-3 text-red-400" size={32} />
        <p className="text-gray-300">{error}</p>
        <button
          onClick={fetchDashboard}
          className="mt-4 rounded-lg bg-purple-600 px-5 py-2 text-sm font-medium transition hover:bg-purple-500"
        >
          Try Again
        </button>
      </div>
    );
  }

  if (!dashboard) return null;

  const { summary, recent_invoices, recent_payments } = dashboard;

  const cards = [
    {
      label: "Total Invoices",
      value: summary.total_invoices,
      icon: FileText,
      color: "text-purple-400",
    },
    {
      label: "Paid Invoices",
      value: summary.paid_invoices,
      icon: CheckCircle,
      color: "text-green-400",
    },
    {
      label: "Pending Invoices",
      value: summary.pending_invoices,
      icon: Clock,
      color: "text-yellow-400",
    },
    {
      label: "Total Paid",
      value: formatCurrency(summary.total_amount_paid),
      icon: Wallet,
      color: "text-green-400",
    },
    {
      label: "Outstanding Balance",
      value: formatCurrency(summary.outstanding_balance),
      icon: AlertCircle,
      color: "text-orange-400",
    },
    {
      label: "Total Disputes",
      value: summary.total_disputes,
      icon: MessageSquare,
      color: "text-blue-400",
    },
  ];

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold">Dashboard</h2>
        <p className="mt-1 text-sm text-gray-400">
          Overview of your billing activity and payments.
        </p>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
        {cards.map((card) => {
          const Icon = card.icon;

          return (
            <div
              key={card.label}
              className="rounded-xl border border-white/10 bg-[#0d0d11] p-5 transition hover:border-purple-500/30"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-gray-400">{card.label}</p>
                <Icon size={20} className={card.color} />
              </div>
              <p className="mt-4 text-2xl font-bold">
                {card.value}
              </p>
            </div>
          );
        })}
      </div>

      {/* Recent Invoices */}
      <section className="overflow-hidden rounded-xl border border-white/10 bg-[#0d0d11]">
        <div className="border-b border-white/10 px-5 py-4">
          <h3 className="font-semibold">Recent Invoices</h3>
        </div>

        {recent_invoices.length === 0 ? (
          <p className="p-6 text-center text-sm text-gray-400">
            No invoices available yet.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-white/[0.03] text-gray-400">
                <tr>
                  <th className="px-5 py-3 font-medium">Invoice</th>
                  <th className="px-5 py-3 font-medium">Invoice Date</th>
                  <th className="px-5 py-3 font-medium">Due Date</th>
                  <th className="px-5 py-3 font-medium">Amount</th>
                  <th className="px-5 py-3 font-medium">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {recent_invoices.map((invoice) => (
                  <tr key={invoice.invoice_number}>
                    <td className="whitespace-nowrap px-5 py-4 font-medium text-purple-300">
                      {invoice.invoice_number}
                    </td>
                    <td className="whitespace-nowrap px-5 py-4 text-gray-400">
                      {formatDate(invoice.invoice_date)}
                    </td>
                    <td className="whitespace-nowrap px-5 py-4 text-gray-400">
                      {formatDate(invoice.due_date)}
                    </td>
                    <td className="whitespace-nowrap px-5 py-4">
                      {formatCurrency(invoice.total_amount)}
                    </td>
                    <td className="whitespace-nowrap px-5 py-4">
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-medium ${getStatusStyle(invoice.status)}`}
                      >
                        {invoice.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* Recent Payments */}
      <section className="overflow-hidden rounded-xl border border-white/10 bg-[#0d0d11]">
        <div className="border-b border-white/10 px-5 py-4">
          <h3 className="font-semibold">Recent Payments</h3>
        </div>

        {recent_payments.length === 0 ? (
          <p className="p-6 text-center text-sm text-gray-400">
            No payments available yet.
          </p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-white/[0.03] text-gray-400">
                <tr>
                  <th className="px-5 py-3 font-medium">Invoice</th>
                  <th className="px-5 py-3 font-medium">Amount</th>
                  <th className="px-5 py-3 font-medium">Method</th>
                  <th className="px-5 py-3 font-medium">Payment Date</th>
                  <th className="px-5 py-3 font-medium">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {recent_payments.map((payment, index) => (
                  <tr key={`${payment.invoice_number}-${payment.payment_date}-${index}`}>
                    <td className="whitespace-nowrap px-5 py-4 font-medium text-purple-300">
                      {payment.invoice_number}
                    </td>
                    <td className="whitespace-nowrap px-5 py-4">
                      {formatCurrency(payment.amount)}
                    </td>
                    <td className="whitespace-nowrap px-5 py-4 text-gray-400">
                      {payment.payment_method}
                    </td>
                    <td className="whitespace-nowrap px-5 py-4 text-gray-400">
                      {formatDate(payment.payment_date)}
                    </td>
                    <td className="whitespace-nowrap px-5 py-4">
                      <span
                        className={`rounded-full px-3 py-1 text-xs font-medium ${getStatusStyle(payment.status)}`}
                      >
                        {payment.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
};

export default CustomerDashboard;
