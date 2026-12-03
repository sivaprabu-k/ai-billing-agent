import { useCallback, useEffect, useState } from "react";
import {
  X,
  MessageSquareWarning,
  Clock,
  LoaderCircle,
  AlertCircle,
  Send,
  CheckCircle2,
  XCircle,
  RefreshCw,
} from "lucide-react";

import type {
  Dispute,
  DisputeHistory,
  DisputePagination,
} from "../../types/dispute";

import {
  getDisputeById,
  getDisputeHistory,
  updateDisputeStatus,
  resolveDispute,
  rejectDispute,
  addDisputeComment,
} from "../../services/disputeService";

import { useAuth } from "../../context/AuthContext";

interface DisputeDetailsProps {
  dispute: Dispute;
  onClose: () => void;
  onDisputeUpdated?: (dispute: Dispute) => void;
}

function DisputeDetails({
  dispute,
  onClose,
  onDisputeUpdated,
}: DisputeDetailsProps) {
  const { user } = useAuth();

  const [currentDispute, setCurrentDispute] =
    useState<Dispute>(dispute);

  const [history, setHistory] = useState<DisputeHistory[]>([]);

  const [historyPagination, setHistoryPagination] =
    useState<DisputePagination>({
      page: 1,
      limit: 10,
      total_items: 0,
      total_pages: 0,
      has_next: false,
      has_previous: false,
    });

  const [loadingHistory, setLoadingHistory] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState("");

  const [comment, setComment] = useState("");
  const [resolution, setResolution] = useState("");
  const [rejectionReason, setRejectionReason] = useState("");

  const [showResolveForm, setShowResolveForm] = useState(false);
  const [showRejectForm, setShowRejectForm] = useState(false);

  const userRole = user?.role?.name;

  const canManageStatus =
    userRole === "Admin" || userRole === "Billing Staff";

  const fetchHistory = useCallback(async () => {
    try {
      setLoadingHistory(true);

      const response = await getDisputeHistory(
        currentDispute.id,
        {
          page: historyPagination.page,
          limit: historyPagination.limit,
        },
      );

      setHistory(response.items);
      setHistoryPagination(response.pagination);
    } catch (err) {
      console.error("Failed to fetch dispute history:", err);
      setError("Unable to load dispute history. Please try again.");
    } finally {
      setLoadingHistory(false);
    }
  }, [
    currentDispute.id,
    historyPagination.page,
    historyPagination.limit,
  ]);

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  const refreshDispute = async () => {
    const updatedDispute = await getDisputeById(currentDispute.id);

    setCurrentDispute(updatedDispute);
    onDisputeUpdated?.(updatedDispute);
  };

  const handleAddComment = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();

    const trimmedComment = comment.trim();

    if (!trimmedComment) {
      setError("Please enter a comment.");
      return;
    }

    try {
      setActionLoading(true);
      setError("");

      await addDisputeComment(currentDispute.id, {
        comment: trimmedComment,
      });

      setComment("");

      const response = await getDisputeHistory(
        currentDispute.id,
        {
          page: 1,
          limit: historyPagination.limit,
        },
      );

      setHistory(response.items);
      setHistoryPagination(response.pagination);
    } catch (err) {
      console.error("Failed to add dispute comment:", err);
      setError("Unable to add comment. Please try again.");
    } finally {
      setActionLoading(false);
    }
  };

  const handleMoveToReview = async () => {
    try {
      setActionLoading(true);
      setError("");

      await updateDisputeStatus(currentDispute.id, {
        status: "Under Review",
      });

      await refreshDispute();

      setHistoryPagination((previous) => ({
        ...previous,
        page: 1,
      }));
    } catch (err) {
      console.error("Failed to update dispute status:", err);
      setError("Unable to update dispute status. Please try again.");
    } finally {
      setActionLoading(false);
    }
  };

  const handleResolve = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();

    if (!resolution.trim()) {
      setError("Please enter a resolution.");
      return;
    }

    try {
      setActionLoading(true);
      setError("");

      await resolveDispute(currentDispute.id, {
        resolution: resolution.trim(),
      });

      setResolution("");
      setShowResolveForm(false);

      await refreshDispute();

      setHistoryPagination((previous) => ({
        ...previous,
        page: 1,
      }));
    } catch (err) {
      console.error("Failed to resolve dispute:", err);
      setError("Unable to resolve dispute. Please try again.");
    } finally {
      setActionLoading(false);
    }
  };

  const handleReject = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();

    if (!rejectionReason.trim()) {
      setError("Please enter a rejection reason.");
      return;
    }

    try {
      setActionLoading(true);
      setError("");

      await rejectDispute(currentDispute.id, {
        reason: rejectionReason.trim(),
      });

      setRejectionReason("");
      setShowRejectForm(false);

      await refreshDispute();

      setHistoryPagination((previous) => ({
        ...previous,
        page: 1,
      }));
    } catch (err) {
      console.error("Failed to reject dispute:", err);
      setError("Unable to reject dispute. Please try again.");
    } finally {
      setActionLoading(false);
    }
  };

  const formatDate = (value: string) =>
    new Date(value).toLocaleString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });

  const formatCurrency = (amount: string | number) =>
    Number(amount).toLocaleString("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
    });

  const statusStyles: Record<Dispute["status"], string> = {
    Open: "bg-blue-500/10 text-blue-400",
    "Under Review": "bg-yellow-500/10 text-yellow-400",
    Resolved: "bg-green-500/10 text-green-400",
    Rejected: "bg-red-500/10 text-red-400",
  };

  const isTerminal =
    currentDispute.status === "Resolved" ||
    currentDispute.status === "Rejected";

  return (
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 p-2 backdrop-blur-sm sm:p-4"
      role="presentation"
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="dispute-details-title"
        className="flex h-[90dvh] max-h-[90dvh] w-full max-w-4xl flex-col overflow-hidden rounded-xl border border-[#343044] bg-[#181824] shadow-2xl"
      >
        {/* Fixed Header */}
        <div className="sticky top-0 z-30 flex shrink-0 items-center justify-between border-b border-white/10 bg-[#181824] px-4 py-4 sm:px-6">
          <div className="flex min-w-0 items-center gap-3">
            <div className="shrink-0 rounded-lg bg-purple-500/10 p-3">
              <MessageSquareWarning className="h-5 w-5 text-purple-400" />
            </div>

            <div className="min-w-0">
              <h2
                id="dispute-details-title"
                className="text-lg font-semibold text-white sm:text-xl"
              >
                Dispute Details
              </h2>

              <p className="mt-1 text-sm text-gray-400">
                Dispute #{currentDispute.id}
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="ml-3 shrink-0 rounded-lg border border-white/10 bg-[#0d0d14] p-2.5 text-gray-300 transition hover:border-purple-500/50 hover:bg-purple-500/10 hover:text-white"
            aria-label="Close dispute details"
          >
            <X size={20} />
          </button>
        </div>

        {/* Independently Scrollable Body */}
        <div className="min-h-0 flex-1 space-y-7 overflow-y-auto overscroll-contain p-4 sm:p-6 [scrollbar-color:#51466f_#181824] [scrollbar-width:thin]">

          {/* Error */}
          {error && (
            <div className="flex items-center justify-between gap-3 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
              <div className="flex items-center gap-2">
                <AlertCircle size={18} />
                <span>{error}</span>
              </div>

              <button
                type="button"
                onClick={() => setError("")}
                className="shrink-0 text-red-300 hover:text-white"
              >
                Dismiss
              </button>
            </div>
          )}

          {/* Overview */}
          <section className="space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm text-gray-400">Dispute ID</p>

                <h3 className="mt-1 text-lg font-semibold text-white">
                  #{currentDispute.id}
                </h3>
              </div>

              <span
                className={`rounded-full px-4 py-2 text-sm font-medium ${statusStyles[currentDispute.status]}`}
              >
                {currentDispute.status}
              </span>
            </div>

            <div className="rounded-lg border border-white/10 bg-[#0d0d14] p-5">
              <p className="text-sm text-gray-400">
                Disputed Amount
              </p>

              <h3 className="mt-2 text-3xl font-bold text-white">
                {formatCurrency(currentDispute.disputed_amount)}
              </h3>
            </div>

            <div>
              <h3 className="mb-4 text-base font-semibold text-white">
                Dispute Information
              </h3>

              <div className="grid grid-cols-1 gap-5 rounded-lg border border-white/10 bg-[#0d0d14] p-5 sm:grid-cols-2">
                <div>
                  <p className="text-xs text-gray-500">Customer</p>
                  <p className="mt-2 text-sm font-medium text-white">
                    {currentDispute.customer?.name ?? "—"}
                  </p>
                  <p className="mt-1 text-xs text-gray-500">
                    {currentDispute.customer?.customer_code ?? ""}
                  </p>
                </div>

                <div>
                  <p className="text-xs text-gray-500">Dispute Type</p>
                  <p className="mt-2 text-sm font-medium text-white">
                    {currentDispute.dispute_type}
                  </p>
                </div>

                <div>
                  <p className="text-xs text-gray-500">Invoice ID</p>
                  <p className="mt-2 text-sm font-medium text-white">
                    {currentDispute.invoice_id ?? "—"}
                  </p>
                </div>

                <div>
                  <p className="text-xs text-gray-500">Payment ID</p>
                  <p className="mt-2 text-sm font-medium text-white">
                    {currentDispute.payment_id ?? "—"}
                  </p>
                </div>

                <div>
                  <p className="text-xs text-gray-500">Created At</p>
                  <p className="mt-2 text-sm font-medium text-white">
                    {formatDate(currentDispute.created_at)}
                  </p>
                </div>

                <div>
                  <p className="text-xs text-gray-500">Last Updated</p>
                  <p className="mt-2 text-sm font-medium text-white">
                    {formatDate(currentDispute.updated_at)}
                  </p>
                </div>
              </div>
            </div>

            <div className="rounded-lg border border-white/10 bg-[#0d0d14] p-5">
              <h3 className="text-sm font-semibold text-white">
                Description
              </h3>

              <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-gray-400">
                {currentDispute.description}
              </p>
            </div>

            {currentDispute.resolution && (
              <div className="rounded-lg border border-green-500/20 bg-green-500/5 p-5">
                <h3 className="text-sm font-semibold text-green-400">
                  Resolution
                </h3>

                <p className="mt-2 whitespace-pre-wrap text-sm text-gray-300">
                  {currentDispute.resolution}
                </p>
              </div>
            )}
          </section>

          {/* Status Management */}
          {canManageStatus && !isTerminal && (
            <section className="rounded-lg border border-white/10 bg-[#0d0d14] p-5">
              <h3 className="mb-3 text-base font-semibold text-white">
                Manage Dispute
              </h3>

              {currentDispute.status === "Open" && (
                <button
                  type="button"
                  onClick={handleMoveToReview}
                  disabled={actionLoading}
                  className="inline-flex items-center gap-2 rounded-lg bg-yellow-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-yellow-500 disabled:opacity-50"
                >
                  {actionLoading ? (
                    <LoaderCircle size={16} className="animate-spin" />
                  ) : (
                    <Clock size={16} />
                  )}
                  Move to Under Review
                </button>
              )}

              {currentDispute.status === "Under Review" && (
                <div className="flex flex-wrap gap-3">
                  <button
                    type="button"
                    onClick={() => {
                      setError("");
                      setShowResolveForm((previous) => !previous);
                      setShowRejectForm(false);
                    }}
                    disabled={actionLoading}
                    className="inline-flex items-center gap-2 rounded-lg bg-green-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-green-500 disabled:opacity-50"
                  >
                    <CheckCircle2 size={16} />
                    Resolve
                  </button>

                  <button
                    type="button"
                    onClick={() => {
                      setError("");
                      setShowRejectForm((previous) => !previous);
                      setShowResolveForm(false);
                    }}
                    disabled={actionLoading}
                    className="inline-flex items-center gap-2 rounded-lg bg-red-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-red-500 disabled:opacity-50"
                  >
                    <XCircle size={16} />
                    Reject
                  </button>
                </div>
              )}

              {showResolveForm && (
                <form onSubmit={handleResolve} className="mt-5 space-y-3">
                  <label className="block text-sm text-gray-300">
                    Resolution Details
                  </label>

                  <textarea
                    required
                    rows={3}
                    value={resolution}
                    onChange={(event) => setResolution(event.target.value)}
                    placeholder="Explain how the dispute was resolved..."
                    className="w-full resize-none rounded-lg border border-[#343044] bg-[#181824] px-3 py-2.5 text-sm text-white outline-none focus:border-purple-500"
                  />

                  <button
                    type="submit"
                    disabled={actionLoading}
                    className="rounded-lg bg-green-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-green-500 disabled:opacity-50"
                  >
                    {actionLoading ? "Resolving..." : "Confirm Resolution"}
                  </button>
                </form>
              )}

              {showRejectForm && (
                <form onSubmit={handleReject} className="mt-5 space-y-3">
                  <label className="block text-sm text-gray-300">
                    Rejection Reason
                  </label>

                  <textarea
                    required
                    rows={3}
                    value={rejectionReason}
                    onChange={(event) =>
                      setRejectionReason(event.target.value)
                    }
                    placeholder="Explain why this dispute is being rejected..."
                    className="w-full resize-none rounded-lg border border-[#343044] bg-[#181824] px-3 py-2.5 text-sm text-white outline-none focus:border-purple-500"
                  />

                  <button
                    type="submit"
                    disabled={actionLoading}
                    className="rounded-lg bg-red-600 px-4 py-2.5 text-sm font-medium text-white hover:bg-red-500 disabled:opacity-50"
                  >
                    {actionLoading ? "Rejecting..." : "Confirm Rejection"}
                  </button>
                </form>
              )}
            </section>
          )}

          {isTerminal && (
            <p className="rounded-lg border border-white/10 bg-[#0d0d14] p-4 text-sm text-gray-400">
              This dispute is {currentDispute.status.toLowerCase()} and cannot be reopened.
            </p>
          )}

          {!canManageStatus && (
            <p className="rounded-lg border border-white/10 bg-[#0d0d14] p-4 text-sm text-gray-400">
              You have view-only access to dispute status management.
            </p>
          )}

          {/* Comments */}
          <section className="space-y-4">
            <div>
              <h3 className="text-base font-semibold text-white">
                Add Comment
              </h3>

              <p className="mt-1 text-xs text-gray-500">
                Comments are recorded in the dispute audit history.
              </p>
            </div>

            <form onSubmit={handleAddComment} className="space-y-3">
              <textarea
                required
                rows={3}
                value={comment}
                onChange={(event) => setComment(event.target.value)}
                placeholder="Write a comment..."
                className="w-full resize-none rounded-lg border border-[#343044] bg-[#0d0d14] px-3 py-3 text-sm text-white outline-none focus:border-purple-500"
              />

              <div className="flex justify-end">
                <button
                  type="submit"
                  disabled={actionLoading || !comment.trim()}
                  className="inline-flex items-center gap-2 rounded-lg bg-purple-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-purple-500 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {actionLoading ? (
                    <LoaderCircle size={16} className="animate-spin" />
                  ) : (
                    <Send size={16} />
                  )}
                  Add Comment
                </button>
              </div>
            </form>
          </section>

          {/* Audit History */}
          <section>
            <div className="mb-4 flex items-center justify-between gap-3">
              <div>
                <h3 className="text-base font-semibold text-white">
                  Audit History
                </h3>

                <p className="mt-1 text-xs text-gray-500">
                  Recorded actions and comments for this dispute.
                </p>
              </div>

              <button
                type="button"
                onClick={fetchHistory}
                disabled={loadingHistory}
                className="rounded-lg p-2 text-gray-400 transition hover:bg-white/5 hover:text-white disabled:opacity-50"
                aria-label="Refresh dispute history"
              >
                <RefreshCw
                  size={16}
                  className={loadingHistory ? "animate-spin" : ""}
                />
              </button>
            </div>

            <div className="rounded-lg border border-white/10 bg-[#0d0d14] p-5">
              {loadingHistory ? (
                <div className="flex min-h-32 items-center justify-center gap-3 text-gray-400">
                  <LoaderCircle size={20} className="animate-spin" />
                  Loading history...
                </div>
              ) : history.length === 0 ? (
                <p className="py-8 text-center text-sm text-gray-500">
                  No history records found.
                </p>
              ) : (
                <div className="space-y-5">
                  {history.map((item) => (
                    <div
                      key={item.id}
                      className="relative border-l border-purple-500/30 pl-5"
                    >
                      <span className="absolute -left-[5px] top-1 h-2.5 w-2.5 rounded-full bg-purple-500" />

                      <div className="flex flex-wrap items-start justify-between gap-2">
                        <p className="text-sm font-medium text-white">
                          {item.action}
                        </p>

                        <span className="text-xs text-gray-500">
                          {formatDate(item.created_at)}
                        </span>
                      </div>

                      <p className="mt-1 text-xs text-gray-400">
                        {item.user?.name ?? `User #${item.changed_by}`}
                        {item.user?.role?.name
                          ? ` · ${item.user.role.name}`
                          : ""}
                      </p>

                      {(item.previous_status || item.new_status) && (
                        <p className="mt-2 text-xs text-gray-400">
                          {item.previous_status ?? "—"}
                          {" → "}
                          {item.new_status ?? "—"}
                        </p>
                      )}

                      {item.comment && (
                        <div className="mt-2 rounded-lg border border-white/5 bg-[#181824] p-3">
                          <p className="whitespace-pre-wrap text-sm text-gray-300">
                            {item.comment}
                          </p>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {!loadingHistory && historyPagination.total_pages > 0 && (
                <div className="mt-5 flex items-center justify-between border-t border-white/10 pt-4">
                  <p className="text-xs text-gray-500">
                    Page {historyPagination.page} of{" "}
                    {historyPagination.total_pages}
                  </p>

                  <div className="flex gap-2">
                    <button
                      type="button"
                      disabled={!historyPagination.has_previous}
                      onClick={() =>
                        setHistoryPagination((previous) => ({
                          ...previous,
                          page: previous.page - 1,
                        }))
                      }
                      className="rounded-lg border border-white/10 px-3 py-1.5 text-xs text-gray-300 hover:bg-white/5 disabled:opacity-40"
                    >
                      Previous
                    </button>

                    <button
                      type="button"
                      disabled={!historyPagination.has_next}
                      onClick={() =>
                        setHistoryPagination((previous) => ({
                          ...previous,
                          page: previous.page + 1,
                        }))
                      }
                      className="rounded-lg border border-white/10 px-3 py-1.5 text-xs text-gray-300 hover:bg-white/5 disabled:opacity-40"
                    >
                      Next
                    </button>
                  </div>
                </div>
              )}
            </div>
          </section>

          {/* Footer */}
          <div className="flex justify-end border-t border-white/10 pt-5">
            <button
              type="button"
              onClick={onClose}
              className="rounded-lg border border-white/10 px-6 py-3 text-sm text-gray-300 transition hover:bg-white/5"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default DisputeDetails;
