import { X, RotateCcw } from "lucide-react";
import type { Refund } from "../../types/refund";

interface RefundDetailsProps {
  refund: Refund;
  onClose: () => void;
  onUpdateStatus: (status: "Successful" | "Failed") => void;
  canUpdate: boolean;
  updating: boolean;
}

function RefundDetails({
  refund,
  onClose,
  onUpdateStatus,
  canUpdate,
  updating,
}: RefundDetailsProps) {
  const formatDate = (value: string) => {
    return new Date(value).toLocaleString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const formatCurrency = (amount: string | number) =>
    Number(amount).toLocaleString("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
    });

  const statusStyles: Record<Refund["status"], string> = {
    Successful: "bg-green-500/10 text-green-400",
    Failed: "bg-red-500/10 text-red-400",
    Pending: "bg-yellow-500/10 text-yellow-400",
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-xl border border-white/10 bg-[#181824]">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-white/10 bg-[#181824] px-6 py-5">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-purple-500/10 p-3">
              <RotateCcw className="h-5 w-5 text-purple-400" />
            </div>

            <div>
              <h2 className="text-xl font-semibold text-white">
                Refund Details
              </h2>
              <p className="mt-1 text-sm text-gray-400">
                Refund #{refund.id}
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-2 text-gray-400 transition hover:bg-white/5 hover:text-white"
            aria-label="Close refund details"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="space-y-7 p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="text-sm text-gray-400">Refund ID</p>
              <h3 className="mt-1 text-lg font-semibold text-white">
                #{refund.id}
              </h3>
            </div>

            <span
              className={`rounded-full px-4 py-2 text-sm font-medium ${statusStyles[refund.status]}`}
            >
              {refund.status}
            </span>
          </div>

          <div className="rounded-lg border border-white/10 bg-[#0d0d14] p-5">
            <p className="text-sm text-gray-400">Refund Amount</p>
            <h3 className="mt-2 text-3xl font-bold text-white">
              {formatCurrency(refund.amount)}
            </h3>
          </div>

          <div>
            <h3 className="mb-4 text-base font-semibold text-white">
              Refund Information
            </h3>

            <div className="grid grid-cols-1 gap-5 rounded-lg border border-white/10 bg-[#0d0d14] p-5 sm:grid-cols-2">
              <div>
                <p className="text-xs text-gray-500">Payment ID</p>
                <p className="mt-2 text-sm font-medium text-white">
                  #{refund.payment_id}
                </p>
              </div>

              <div>
                <p className="text-xs text-gray-500">Refund Reference</p>
                <p className="mt-2 break-all text-sm font-medium text-white">
                  {refund.refund_reference || "—"}
                </p>
              </div>

              <div>
                <p className="text-xs text-gray-500">Refund Date</p>
                <p className="mt-2 text-sm font-medium text-white">
                  {formatDate(refund.refund_date)}
                </p>
              </div>

              <div>
                <p className="text-xs text-gray-500">Refund Reason</p>
                <p className="mt-2 text-sm font-medium text-white">
                  {refund.refund_reason}
                </p>
              </div>
            </div>
          </div>

          {refund.notes && (
            <div className="rounded-lg border border-white/10 bg-[#0d0d14] p-5">
              <h3 className="text-sm font-semibold text-white">Notes</h3>
              <p className="mt-2 whitespace-pre-wrap text-sm text-gray-400">
                {refund.notes}
              </p>
            </div>
          )}

          {canUpdate && refund.status === "Pending" && (
            <div className="space-y-3 rounded-lg border border-white/10 bg-[#0d0d14] p-5">
              <h3 className="text-sm font-semibold text-white">
                Process Refund
              </h3>
              <p className="text-xs text-gray-400">
                After processing the refund outside this application, update
                its status here.
              </p>

              <div className="flex flex-wrap gap-3">
                <button
                  type="button"
                  disabled={updating}
                  onClick={() => onUpdateStatus("Successful")}
                  className="rounded-lg bg-green-600 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-green-700 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  Mark Successful
                </button>

                <button
                  type="button"
                  disabled={updating}
                  onClick={() => onUpdateStatus("Failed")}
                  className="rounded-lg bg-red-600 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-red-700 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  Mark Failed
                </button>
              </div>
            </div>
          )}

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

export default RefundDetails;
