import { useCallback, useEffect, useState } from "react";
import {
  AlertCircle,
  LoaderCircle,
  RefreshCw,
} from "lucide-react";

import PaymentStats from "../components/payments/PaymentStats";
import PaymentToolbar from "../components/payments/PaymentToolbar";
import PaymentTable from "../components/payments/PaymentTable";
import RecordPaymentModal from "../components/payments/RecordPaymentModal";
import PaymentDetails from "../components/payments/PaymentDetails";

import {
  getPayments,
  getPaymentById,
  createPayment,
} from "../services/paymentService";

import type {
  Payment,
  PaymentCreate,
  PaymentPagination,
} from "../types/payment";

import { useAuth } from "../context/AuthContext";

export default function Payments() {
  const { user } = useAuth();

  const [payments, setPayments] = useState<Payment[]>([]);

  const [pagination, setPagination] = useState<PaymentPagination>({
    page: 1,
    limit: 10,
    total_items: 0,
    total_pages: 0,
    has_next: false,
    has_previous: false,
  });

  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("All");

  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const [showRecordForm, setShowRecordForm] = useState(false);
  const [selectedPayment, setSelectedPayment] =
    useState<Payment | null>(null);

  const userRole = user?.role?.name;

  const canRecordPayment =
    userRole === "Admin" || userRole === "Billing Staff";

  const fetchPayments = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await getPayments({
        page: pagination.page,
        limit: pagination.limit,
        search: searchTerm.trim() || undefined,
        status: statusFilter === "All" ? undefined : statusFilter,
      });

      setPayments(response.items);
      setPagination(response.pagination);
    } catch (err) {
      console.error("Failed to fetch payments:", err);
      setError("Unable to load payments. Please try again.");
    } finally {
      setLoading(false);
    }
  }, [
    pagination.page,
    pagination.limit,
    searchTerm,
    statusFilter,
  ]);

  useEffect(() => {
    const timeout = setTimeout(() => {
      fetchPayments();
    }, 300);

    return () => clearTimeout(timeout);
  }, [fetchPayments]);

  const handleSearchChange = (value: string) => {
    setSearchTerm(value);
    setPagination((previous) => ({
      ...previous,
      page: 1,
    }));
  };

  const handleStatusChange = (value: string) => {
    setStatusFilter(value);
    setPagination((previous) => ({
      ...previous,
      page: 1,
    }));
  };

  const handleRecordPayment = async (paymentData: PaymentCreate) => {
    try {
      setSubmitting(true);
      setError("");

      await createPayment(paymentData);

      setShowRecordForm(false);

      // Show the newest payment by returning to the first page.
      const response = await getPayments({
        page: 1,
        limit: pagination.limit,
        search: searchTerm.trim() || undefined,
        status: statusFilter === "All" ? undefined : statusFilter,
      });

      setPayments(response.items);
      setPagination(response.pagination);
    } catch (err) {
      console.error("Failed to record payment:", err);
      setError(
        "Unable to record payment. Please check the payment details and try again.",
      );
      throw err;
    } finally {
      setSubmitting(false);
    }
  };

  const handleViewPayment = async (paymentId: number) => {
    try {
      setError("");

      const payment = await getPaymentById(paymentId);

      setSelectedPayment(payment);
    } catch (err) {
      console.error("Failed to fetch payment details:", err);
      setError("Unable to load payment details. Please try again.");
    }
  };

  const successfulPayments = payments.filter(
    (payment) => payment.status === "Successful",
  ).length;

  const pendingPayments = payments.filter(
    (payment) => payment.status === "Pending",
  ).length;

  const pageAmountCollected = payments
    .filter((payment) => payment.status === "Successful")
    .reduce(
      (total, payment) => total + Number(payment.amount),
      0,
    );

  return (
    <div className="space-y-6 p-4 md:p-6 lg:p-8">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-white">
            Payments
          </h1>

          <p className="mt-1 text-sm text-gray-400">
            Manage customer payments and transaction records.
          </p>
        </div>

        <button
          type="button"
          onClick={fetchPayments}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-lg border border-[#343044] bg-[#181824] px-4 py-2.5 text-sm text-gray-300 transition hover:bg-[#242235] disabled:cursor-not-allowed disabled:opacity-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="flex items-center justify-between gap-3 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
          <div className="flex items-center gap-2">
            <AlertCircle size={18} />
            <span>{error}</span>
          </div>

          <button
            type="button"
            onClick={() => setError("")}
            className="text-red-300 hover:text-white"
          >
            Dismiss
          </button>
        </div>
      )}

      <div>
        <PaymentStats
          totalPayments={payments.length}
          successfulPayments={successfulPayments}
          totalAmountCollected={pageAmountCollected}
          pendingPayments={pendingPayments}
        />

        <p className="mt-2 text-xs text-gray-500">
          Statistics reflect the currently loaded payment page.
        </p>
      </div>

      <PaymentToolbar
        searchTerm={searchTerm}
        onSearchChange={handleSearchChange}
        statusFilter={statusFilter}
        onStatusChange={handleStatusChange}
        onRecordPayment={() => {
          setError("");
          setShowRecordForm(true);
        }}
        canCreate={canRecordPayment}
      />

      {!canRecordPayment && (
        <p className="text-xs text-gray-500">
          You have view-only access to payments.
        </p>
      )}

      <div className="overflow-hidden rounded-xl border border-[#292638] bg-[#181824]">
        {loading ? (
          <div className="flex min-h-64 items-center justify-center gap-3 text-gray-400">
            <LoaderCircle className="animate-spin" size={22} />
            Loading payments...
          </div>
        ) : payments.length === 0 ? (
          <div className="flex min-h-64 flex-col items-center justify-center px-4 text-center">
            <p className="text-base font-medium text-gray-300">
              No payments found
            </p>

            <p className="mt-1 text-sm text-gray-500">
              Try changing your search or status filter.
            </p>
          </div>
        ) : (
          <PaymentTable
            payments={payments}
            onViewPayment={handleViewPayment}
          />
        )}
      </div>

      {!loading && pagination.total_pages > 0 && (
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-sm text-gray-400">
            Page {pagination.page} of {pagination.total_pages} (
            {pagination.total_items} payments)
          </p>

          <div className="flex items-center gap-2">
            <button
              type="button"
              disabled={!pagination.has_previous || loading}
              onClick={() =>
                setPagination((previous) => ({
                  ...previous,
                  page: previous.page - 1,
                }))
              }
              className="rounded-lg border border-[#343044] px-4 py-2 text-sm text-gray-300 transition hover:bg-[#242235] disabled:cursor-not-allowed disabled:opacity-40"
            >
              Previous
            </button>

            <button
              type="button"
              disabled={!pagination.has_next || loading}
              onClick={() =>
                setPagination((previous) => ({
                  ...previous,
                  page: previous.page + 1,
                }))
              }
              className="rounded-lg border border-[#343044] px-4 py-2 text-sm text-gray-300 transition hover:bg-[#242235] disabled:cursor-not-allowed disabled:opacity-40"
            >
              Next
            </button>
          </div>
        </div>
      )}

      {showRecordForm && canRecordPayment && (
        <RecordPaymentModal
          loading={submitting}
          onSubmit={handleRecordPayment}
          onClose={() => setShowRecordForm(false)}
        />
      )}

      {selectedPayment && (
        <PaymentDetails
          payment={selectedPayment}
          onClose={() => setSelectedPayment(null)}
        />
      )}
    </div>
  );
}
