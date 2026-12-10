import { useCallback, useEffect, useState } from "react";
import {
  AlertCircle,
  LoaderCircle,
  RefreshCw,
} from "lucide-react";

import RefundStats from "../components/refunds/RefundStats";
import RefundToolbar from "../components/refunds/RefundToolbar";
import RefundTable from "../components/refunds/RefundTable";
import CreateRefundModal from "../components/refunds/CreateRefundModal";
import RefundDetails from "../components/refunds/RefundDetails";

import {
  getRefunds,
  getRefundById,
  createRefund,
  updateRefundStatus,
} from "../services/refundService";

import type {
  Refund,
  RefundCreate,
  RefundPagination,
} from "../types/refund";

import { useAuth } from "../context/AuthContext";

export default function Refunds() {
  const { user } = useAuth();

  const [refunds, setRefunds] = useState<Refund[]>([]);

  const [pagination, setPagination] = useState<RefundPagination>({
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
  const [updating, setUpdating] = useState(false);
  const [error, setError] = useState("");

  const [showCreateForm, setShowCreateForm] = useState(false);
  const [selectedRefund, setSelectedRefund] =
    useState<Refund | null>(null);

  const userRole = user?.role?.name;

  const canManageRefunds =
    userRole === "Admin" || userRole === "Billing Staff";

  const fetchRefunds = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await getRefunds({
        page: pagination.page,
        limit: pagination.limit,
        search: searchTerm.trim() || undefined,
        status: statusFilter === "All" ? undefined : statusFilter,
      });

      setRefunds(response.items);
      setPagination(response.pagination);
    } catch (err) {
      console.error("Failed to fetch refunds:", err);
      setError("Unable to load refunds. Please try again.");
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
      fetchRefunds();
    }, 300);

    return () => clearTimeout(timeout);
  }, [fetchRefunds]);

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

  const handleCreateRefund = async (refundData: RefundCreate) => {
    try {
      setSubmitting(true);
      setError("");

      await createRefund(refundData);

      setShowCreateForm(false);

      const response = await getRefunds({
        page: 1,
        limit: pagination.limit,
        search: searchTerm.trim() || undefined,
        status: statusFilter === "All" ? undefined : statusFilter,
      });

      setRefunds(response.items);
      setPagination(response.pagination);
    } catch (err) {
      console.error("Failed to create refund:", err);
      setError(
        "Unable to create refund. Please check the details and try again.",
      );
      throw err;
    } finally {
      setSubmitting(false);
    }
  };

  const handleViewRefund = async (refundId: number) => {
    try {
      setError("");

      const refund = await getRefundById(refundId);

      setSelectedRefund(refund);
    } catch (err) {
      console.error("Failed to fetch refund details:", err);
      setError("Unable to load refund details. Please try again.");
    }
  };

  const handleUpdateRefundStatus = async (
    status: "Successful" | "Failed",
  ) => {
    if (!selectedRefund) return;

    try {
      setUpdating(true);
      setError("");

      const updatedRefund = await updateRefundStatus(
        selectedRefund.id,
        { status },
      );

      setSelectedRefund(updatedRefund);

      const response = await getRefunds({
        page: pagination.page,
        limit: pagination.limit,
        search: searchTerm.trim() || undefined,
        status: statusFilter === "All" ? undefined : statusFilter,
      });

      setRefunds(response.items);
      setPagination(response.pagination);
    } catch (err) {
      console.error("Failed to update refund status:", err);
      setError(
        "Unable to update refund status. Please try again.",
      );
    } finally {
      setUpdating(false);
    }
  };

  const successfulRefunds = refunds.filter(
    (refund) => refund.status === "Successful",
  ).length;

  const pendingRefunds = refunds.filter(
    (refund) => refund.status === "Pending",
  ).length;

  const totalRefundedAmount = refunds
    .filter((refund) => refund.status === "Successful")
    .reduce(
      (total, refund) => total + Number(refund.amount),
      0,
    );

  return (
    <div className="space-y-6 p-4 md:p-6 lg:p-8">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-white">
            Refunds
          </h1>

          <p className="mt-1 text-sm text-gray-400">
            Manage customer refunds and refund transactions.
          </p>
        </div>

        <button
          type="button"
          onClick={fetchRefunds}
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
        <RefundStats
          totalRefunds={refunds.length}
          successfulRefunds={successfulRefunds}
          totalRefundedAmount={totalRefundedAmount}
          pendingRefunds={pendingRefunds}
        />

        <p className="mt-2 text-xs text-gray-500">
          Statistics reflect the currently loaded refund page.
        </p>
      </div>

      <RefundToolbar
        searchTerm={searchTerm}
        onSearchChange={handleSearchChange}
        statusFilter={statusFilter}
        onStatusChange={handleStatusChange}
        onCreateRefund={() => {
          setError("");
          setShowCreateForm(true);
        }}
        canCreate={canManageRefunds}
      />

      {!canManageRefunds && (
        <p className="text-xs text-gray-500">
          You have view-only access to refunds.
        </p>
      )}

      <div className="overflow-hidden rounded-xl border border-[#292638] bg-[#181824]">
        {loading ? (
          <div className="flex min-h-64 items-center justify-center gap-3 text-gray-400">
            <LoaderCircle className="animate-spin" size={22} />
            Loading refunds...
          </div>
        ) : refunds.length === 0 ? (
          <div className="flex min-h-64 flex-col items-center justify-center px-4 text-center">
            <p className="text-base font-medium text-gray-300">
              No refunds found
            </p>

            <p className="mt-1 text-sm text-gray-500">
              Try changing your search or status filter.
            </p>
          </div>
        ) : (
          <RefundTable
            refunds={refunds}
            onViewRefund={handleViewRefund}
          />
        )}
      </div>

      {!loading && pagination.total_pages > 0 && (
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-sm text-gray-400">
            Page {pagination.page} of {pagination.total_pages} (
            {pagination.total_items} refunds)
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

      {showCreateForm && canManageRefunds && (
        <CreateRefundModal
          loading={submitting}
          onSubmit={handleCreateRefund}
          onClose={() => setShowCreateForm(false)}
        />
      )}

      {selectedRefund && (
        <RefundDetails
          refund={selectedRefund}
          onClose={() => setSelectedRefund(null)}
          onUpdateStatus={handleUpdateRefundStatus}
          canUpdate={canManageRefunds}
          updating={updating}
        />
      )}
    </div>
  );
}
