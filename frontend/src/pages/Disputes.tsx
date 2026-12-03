import { useCallback, useEffect, useState } from "react";
import {
  AlertCircle,
  LoaderCircle,
  RefreshCw,
  X,
} from "lucide-react";

import DisputeStats from "../components/disputes/DisputeStats";
import DisputeToolbar from "../components/disputes/DisputeToolbar";
import DisputeTable from "../components/disputes/DisputeTable";
import DisputeDetails from "../components/disputes/DisputeDetails";

import {
  getDisputes,
  getDisputeById,
  createDispute,
} from "../services/disputeService";

import type {
  Dispute,
  DisputeCreate,
  DisputePagination,
  DisputeStatus,
} from "../types/dispute";

interface BackendErrorResponse {
  message?: string;
  data?: {
    errors?: Array<{
      msg?: string;
    }>;
  };
}

const getBackendErrorMessage = (err: unknown): string => {
  const responseData = (
    err as {
      response?: {
        data?: BackendErrorResponse;
      };
    }
  )?.response?.data;

  const validationMessage = responseData?.data?.errors?.[0]?.msg;

  if (validationMessage) {
    return validationMessage.replace(/^Value error,\s*/i, "");
  }

  if (
    responseData?.message === "Request validation failed"
  ) {
    return "Please provide a valid invoice ID or payment ID.";
  }

  return (
    responseData?.message ||
    "Unable to create dispute. Please check the details and try again."
  );
};

export default function Disputes() {
  const [disputes, setDisputes] = useState<Dispute[]>([]);

  const [pagination, setPagination] = useState<DisputePagination>({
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
  const [createError, setCreateError] = useState("");

  const [showCreateForm, setShowCreateForm] = useState(false);
  const [selectedDispute, setSelectedDispute] =
    useState<Dispute | null>(null);

  const [formData, setFormData] = useState({
    invoice_id: "",
    payment_id: "",
    dispute_type: "",
    description: "",
    disputed_amount: "",
  });

  const fetchDisputes = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await getDisputes({
        page: pagination.page,
        limit: pagination.limit,
        search: searchTerm.trim() || undefined,
        status:
          statusFilter === "All"
            ? undefined
            : (statusFilter as DisputeStatus),
      });

      setDisputes(response.items);
      setPagination(response.pagination);
    } catch (err) {
      console.error("Failed to fetch disputes:", err);
      setError("Unable to load disputes. Please try again.");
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
      fetchDisputes();
    }, 300);

    return () => clearTimeout(timeout);
  }, [fetchDisputes]);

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

  const resetCreateForm = () => {
    setFormData({
      invoice_id: "",
      payment_id: "",
      dispute_type: "",
      description: "",
      disputed_amount: "",
    });
    setCreateError("");
  };

  const closeCreateForm = () => {
    if (submitting) return;

    setShowCreateForm(false);
    resetCreateForm();
  };

  const handleCreateDispute = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();

    setCreateError("");

    const invoiceId = formData.invoice_id.trim();
    const paymentId = formData.payment_id.trim();

    if (!invoiceId && !paymentId) {
      setCreateError(
        "Either invoice ID or payment ID must be provided.",
      );
      return;
    }

    if (
      (invoiceId && (!Number.isInteger(Number(invoiceId)) || Number(invoiceId) <= 0)) ||
      (paymentId && (!Number.isInteger(Number(paymentId)) || Number(paymentId) <= 0))
    ) {
      setCreateError("Invoice ID and Payment ID must be valid positive integers.");
      return;
    }

    const disputeData: DisputeCreate = {
      ...(invoiceId ? { invoice_id: Number(invoiceId) } : {}),
      ...(paymentId ? { payment_id: Number(paymentId) } : {}),
      dispute_type: formData.dispute_type.trim(),
      description: formData.description.trim(),
      disputed_amount: Number(formData.disputed_amount),
    };

    try {
      setSubmitting(true);

      await createDispute(disputeData);

      setShowCreateForm(false);
      resetCreateForm();

      const response = await getDisputes({
        page: 1,
        limit: pagination.limit,
        search: searchTerm.trim() || undefined,
        status:
          statusFilter === "All"
            ? undefined
            : (statusFilter as DisputeStatus),
      });

      setDisputes(response.items);
      setPagination(response.pagination);
      setError("");
    } catch (err) {
      console.error("Failed to create dispute:", err);
      setCreateError(getBackendErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  const handleViewDispute = async (disputeId: number) => {
    try {
      setError("");

      const dispute = await getDisputeById(disputeId);
      setSelectedDispute(dispute);
    } catch (err) {
      console.error("Failed to fetch dispute details:", err);
      setError("Unable to load dispute details. Please try again.");
    }
  };

  const handleDisputeUpdated = (updatedDispute: Dispute) => {
    setSelectedDispute(updatedDispute);

    setDisputes((previous) =>
      previous.map((dispute) =>
        dispute.id === updatedDispute.id
          ? updatedDispute
          : dispute,
      ),
    );
  };

  const openDisputes = disputes.filter(
    (dispute) => dispute.status === "Open",
  ).length;

  const underReviewDisputes = disputes.filter(
    (dispute) => dispute.status === "Under Review",
  ).length;

  const resolvedDisputes = disputes.filter(
    (dispute) => dispute.status === "Resolved",
  ).length;

  return (
    <div className="space-y-6 p-4 md:p-6 lg:p-8">
      {/* Page Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-white">
            Disputes
          </h1>

          <p className="mt-1 text-sm text-gray-400">
            Manage customer disputes, track progress, and review resolutions.
          </p>
        </div>

        <button
          type="button"
          onClick={fetchDisputes}
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 rounded-lg border border-[#343044] bg-[#181824] px-4 py-2.5 text-sm text-gray-300 transition hover:bg-[#242235] disabled:cursor-not-allowed disabled:opacity-50"
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {/* Page Error */}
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

      {/* Statistics */}
      <div>
        <DisputeStats
          totalDisputes={disputes.length}
          openDisputes={openDisputes}
          underReviewDisputes={underReviewDisputes}
          resolvedDisputes={resolvedDisputes}
        />

        <p className="mt-2 text-xs text-gray-500">
          Statistics reflect the currently loaded dispute page.
        </p>
      </div>

      {/* Search and Filters */}
      <DisputeToolbar
        searchTerm={searchTerm}
        onSearchChange={handleSearchChange}
        statusFilter={statusFilter}
        onStatusChange={handleStatusChange}
        onCreateDispute={() => {
          setError("");
          setCreateError("");
          setShowCreateForm(true);
        }}
      />

      {/* Dispute Table */}
      <div className="overflow-hidden rounded-xl border border-[#292638] bg-[#181824]">
        {loading ? (
          <div className="flex min-h-64 items-center justify-center gap-3 text-gray-400">
            <LoaderCircle className="animate-spin" size={22} />
            Loading disputes...
          </div>
        ) : disputes.length === 0 ? (
          <div className="flex min-h-64 flex-col items-center justify-center px-4 text-center">
            <p className="text-base font-medium text-gray-300">
              No disputes found
            </p>

            <p className="mt-1 text-sm text-gray-500">
              Try changing your search or status filter.
            </p>
          </div>
        ) : (
          <DisputeTable
            disputes={disputes}
            onViewDispute={handleViewDispute}
          />
        )}
      </div>

      {/* Pagination */}
      {!loading && pagination.total_pages > 0 && (
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <p className="text-sm text-gray-400">
            Page {pagination.page} of {pagination.total_pages} (
            {pagination.total_items} disputes)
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

      {/* Create Dispute Dialog */}
      {showCreateForm && (
        <div className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-black/70 p-4">
          <div className="my-auto max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-xl border border-[#343044] bg-[#181824] p-6 shadow-2xl">
            {/* Modal Header */}
            <div className="mb-6 flex items-center justify-between">
              <div>
                <h2 className="text-xl font-semibold text-white">
                  Create Dispute
                </h2>

                <p className="mt-1 text-sm text-gray-400">
                  Enter the invoice or payment details.
                </p>
              </div>

              <button
                type="button"
                onClick={closeCreateForm}
                disabled={submitting}
                className="rounded-lg p-2 text-gray-400 transition hover:bg-white/5 hover:text-white disabled:opacity-50"
                aria-label="Close create dispute dialog"
              >
                <X size={20} />
              </button>
            </div>

            <form onSubmit={handleCreateDispute} className="space-y-4">
              {/* Invoice and Payment IDs */}
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="mb-2 block text-sm text-gray-300">
                    Invoice ID
                  </label>

                  <input
                    type="number"
                    min="1"
                    value={formData.invoice_id}
                    onChange={(event) => {
                      setFormData((previous) => ({
                        ...previous,
                        invoice_id: event.target.value,
                      }));
                      setCreateError("");
                    }}
                    placeholder="Optional"
                    className="w-full rounded-lg border border-[#343044] bg-[#0d0d16] px-3 py-2.5 text-sm text-white outline-none focus:border-purple-500"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-sm text-gray-300">
                    Payment ID
                  </label>

                  <input
                    type="number"
                    min="1"
                    value={formData.payment_id}
                    onChange={(event) => {
                      setFormData((previous) => ({
                        ...previous,
                        payment_id: event.target.value,
                      }));
                      setCreateError("");
                    }}
                    placeholder="Optional"
                    className="w-full rounded-lg border border-[#343044] bg-[#0d0d16] px-3 py-2.5 text-sm text-white outline-none focus:border-purple-500"
                  />
                </div>
              </div>

              <p className="text-xs text-gray-500">
                At least one of Invoice ID or Payment ID is required.
              </p>

              {/* Backend / Validation Error */}
              {createError && (
                <div
                  role="alert"
                  className="flex items-start gap-3 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300"
                >
                  <AlertCircle
                    size={18}
                    className="mt-0.5 shrink-0"
                  />

                  <div className="flex-1">
                    <p className="font-medium">
                      Unable to create dispute
                    </p>
                    <p className="mt-1">
                      {createError}
                    </p>
                  </div>

                  <button
                    type="button"
                    onClick={() => setCreateError("")}
                    className="text-red-300 transition hover:text-white"
                    aria-label="Dismiss error"
                  >
                    <X size={16} />
                  </button>
                </div>
              )}

              {/* Dispute Type */}
              <div>
                <label className="mb-2 block text-sm text-gray-300">
                  Dispute Type
                </label>

                <input
                  type="text"
                  required
                  maxLength={50}
                  value={formData.dispute_type}
                  onChange={(event) =>
                    setFormData((previous) => ({
                      ...previous,
                      dispute_type: event.target.value,
                    }))
                  }
                  placeholder="e.g. Incorrect Amount"
                  className="w-full rounded-lg border border-[#343044] bg-[#0d0d16] px-3 py-2.5 text-sm text-white outline-none focus:border-purple-500"
                />
              </div>

              {/* Description */}
              <div>
                <label className="mb-2 block text-sm text-gray-300">
                  Description
                </label>

                <textarea
                  required
                  rows={4}
                  value={formData.description}
                  onChange={(event) =>
                    setFormData((previous) => ({
                      ...previous,
                      description: event.target.value,
                    }))
                  }
                  placeholder="Explain the dispute..."
                  className="w-full resize-none rounded-lg border border-[#343044] bg-[#0d0d16] px-3 py-2.5 text-sm text-white outline-none focus:border-purple-500"
                />
              </div>

              {/* Disputed Amount */}
              <div>
                <label className="mb-2 block text-sm text-gray-300">
                  Disputed Amount (₹)
                </label>

                <input
                  type="number"
                  required
                  min="0.01"
                  step="0.01"
                  value={formData.disputed_amount}
                  onChange={(event) =>
                    setFormData((previous) => ({
                      ...previous,
                      disputed_amount: event.target.value,
                    }))
                  }
                  placeholder="0.00"
                  className="w-full rounded-lg border border-[#343044] bg-[#0d0d16] px-3 py-2.5 text-sm text-white outline-none focus:border-purple-500"
                />
              </div>

              {/* Actions */}
              <div className="flex justify-end gap-3 border-t border-[#292638] pt-4">
                <button
                  type="button"
                  onClick={closeCreateForm}
                  disabled={submitting}
                  className="rounded-lg border border-[#343044] px-4 py-2.5 text-sm text-gray-300 transition hover:bg-[#242235] disabled:opacity-50"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={submitting}
                  className="inline-flex items-center gap-2 rounded-lg bg-purple-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-purple-500 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {submitting && (
                    <LoaderCircle
                      size={16}
                      className="animate-spin"
                    />
                  )}
                  Create Dispute
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Dispute Details */}
      {selectedDispute && (
        <DisputeDetails
          dispute={selectedDispute}
          onClose={() => setSelectedDispute(null)}
          onDisputeUpdated={handleDisputeUpdated}
        />
      )}
    </div>
  );
}
