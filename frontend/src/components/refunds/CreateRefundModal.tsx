import { useState } from "react";
import { X } from "lucide-react";
import type { Payment } from "../../types/payment";
import type { RefundCreate } from "../../types/refund";
import { getPaymentById } from "../../services/paymentService";
import { getPaymentRefunds } from "../../services/refundService";

interface CreateRefundModalProps {
  loading: boolean;
  onSubmit: (refundData: RefundCreate) => Promise<void>;
  onClose: () => void;
}

function getLocalDateTime() {
  const date = new Date();
  const offset = date.getTimezoneOffset() * 60000;

  return new Date(date.getTime() - offset)
    .toISOString()
    .slice(0, 16);
}

function CreateRefundModal({
  loading,
  onSubmit,
  onClose,
}: CreateRefundModalProps) {
  const [paymentId, setPaymentId] = useState("");
  const [payment, setPayment] = useState<Payment | null>(null);
  const [availableBalance, setAvailableBalance] = useState(0);

  const [checkingPayment, setCheckingPayment] = useState(false);

  const [amount, setAmount] = useState("");
  const [refundReference, setRefundReference] = useState("");
  const [refundReason, setRefundReason] = useState("");
  const [refundDate, setRefundDate] = useState(getLocalDateTime());
  const [notes, setNotes] = useState("");

  const [error, setError] = useState("");

  const formatCurrency = (value: string | number) =>
    Number(value).toLocaleString("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
    });

  const handleCheckPayment = async () => {
    setError("");
    setPayment(null);
    setAvailableBalance(0);
    setAmount("");

    const id = Number(paymentId);

    if (!Number.isInteger(id) || id <= 0) {
      setError("Please enter a valid Payment ID.");
      return;
    }

    try {
      setCheckingPayment(true);

      const paymentData = await getPaymentById(id);

      if (paymentData.status !== "Successful") {
        setError("Only successful payments are eligible for refunds.");
        return;
      }

      const refundResponse = await getPaymentRefunds(id, {
        page: 1,
        limit: 100,
      });

      const reservedAmount = refundResponse.items
        .filter(
          (refund) =>
            refund.status === "Pending" ||
            refund.status === "Successful",
        )
        .reduce(
          (total, refund) => total + Number(refund.amount),
          0,
        );

      const remainingBalance = Math.max(
        0,
        Number(paymentData.amount) - reservedAmount,
      );

      setPayment(paymentData);
      setAvailableBalance(remainingBalance);

      if (remainingBalance <= 0) {
        setError("This payment has no remaining refundable balance.");
      }
    } catch (err) {
      console.error("Failed to verify payment:", err);
      setError("Unable to verify payment. Please check the Payment ID.");
    } finally {
      setCheckingPayment(false);
    }
  };

  const handleSubmit = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();
    setError("");

    if (!payment || payment.status !== "Successful") {
      setError("Please verify an eligible payment first.");
      return;
    }

    const refundAmount = Number(amount);

    if (!Number.isFinite(refundAmount) || refundAmount <= 0) {
      setError("Refund amount must be greater than zero.");
      return;
    }

    if (refundAmount > availableBalance) {
      setError(
        `Refund cannot exceed the available balance of ${formatCurrency(availableBalance)}.`,
      );
      return;
    }

    if (!refundReason.trim()) {
      setError("Please enter a refund reason.");
      return;
    }

    try {
      const refundData: RefundCreate = {
        payment_id: payment.id,
        amount: refundAmount,
        refund_reference: refundReference.trim() || null,
        refund_reason: refundReason.trim(),
        refund_date: new Date(refundDate).toISOString(),
        notes: notes.trim() || null,
      };

      await onSubmit(refundData);
    } catch {
      setError("Failed to create refund. Please check the details and try again.");
    }
  };

  const inputClass =
    "w-full rounded-lg border border-white/10 bg-[#0d0d14] px-4 py-3 text-sm text-white outline-none placeholder:text-gray-500 focus:border-purple-500";

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-xl border border-white/10 bg-[#181824]">

        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-white/10 bg-[#181824] px-6 py-5">
          <div>
            <h2 className="text-xl font-semibold text-white">
              Create Refund
            </h2>

            <p className="mt-1 text-sm text-gray-400">
              Create a refund against an existing successful payment.
            </p>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-2 text-gray-400 hover:bg-white/5 hover:text-white"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6 p-6">

          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Payment ID *
            </label>

            <div className="flex flex-col gap-3 sm:flex-row">
              <input
                required
                type="number"
                min="1"
                step="1"
                value={paymentId}
                onChange={(event) => {
                  setPaymentId(event.target.value);
                  setPayment(null);
                  setAvailableBalance(0);
                  setAmount("");
                  setError("");
                }}
                placeholder="Enter payment ID"
                className={inputClass}
              />

              <button
                type="button"
                onClick={handleCheckPayment}
                disabled={checkingPayment || !paymentId.trim()}
                className="shrink-0 rounded-lg border border-purple-500/30 bg-purple-500/10 px-5 py-3 text-sm font-medium text-purple-400 transition hover:bg-purple-500/20 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {checkingPayment ? "Checking..." : "Verify Payment"}
              </button>
            </div>
          </div>

          {payment && (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div className="rounded-lg border border-white/10 bg-[#0d0d14] p-5">
                <p className="text-sm text-gray-400">
                  Payment Amount
                </p>

                <p className="mt-2 text-xl font-semibold text-white">
                  {formatCurrency(payment.amount)}
                </p>

                <p className="mt-2 text-xs text-gray-500">
                  Payment #{payment.id}
                </p>
              </div>

              <div className="rounded-lg border border-purple-500/20 bg-purple-500/5 p-5">
                <p className="text-sm text-gray-400">
                  Available Refund Balance
                </p>

                <p className="mt-2 text-xl font-semibold text-purple-400">
                  {formatCurrency(availableBalance)}
                </p>

                <p className="mt-2 text-xs text-gray-500">
                  After pending and successful refunds
                </p>
              </div>
            </div>
          )}

          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Refund Amount (₹) *
            </label>

            <input
              required
              type="number"
              min="0.01"
              step="0.01"
              value={amount}
              onChange={(event) => setAmount(event.target.value)}
              placeholder="Enter refund amount"
              disabled={!payment || availableBalance <= 0}
              className={inputClass}
            />

            {payment && (
              <p className="mt-2 text-xs text-gray-500">
                Maximum refundable amount:{" "}
                {formatCurrency(availableBalance)}
              </p>
            )}
          </div>

          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Refund Reference
            </label>

            <input
              type="text"
              maxLength={100}
              value={refundReference}
              onChange={(event) => setRefundReference(event.target.value)}
              placeholder="Enter refund transaction reference (optional)"
              className={inputClass}
            />
          </div>

          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Refund Reason *
            </label>

            <textarea
              required
              rows={3}
              value={refundReason}
              onChange={(event) => setRefundReason(event.target.value)}
              placeholder="Enter the reason for this refund"
              className={inputClass}
            />
          </div>

          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Refund Date *
            </label>

            <input
              required
              type="datetime-local"
              value={refundDate}
              onChange={(event) => setRefundDate(event.target.value)}
              className={inputClass}
            />
          </div>

          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Notes
            </label>

            <textarea
              rows={3}
              value={notes}
              onChange={(event) => setNotes(event.target.value)}
              placeholder="Additional refund notes (optional)"
              className={inputClass}
            />
          </div>

          {error && (
            <p className="rounded-lg border border-red-500/20 bg-red-500/10 p-3 text-sm text-red-400">
              {error}
            </p>
          )}

          <div className="flex flex-col-reverse justify-end gap-3 border-t border-white/10 pt-5 sm:flex-row">
            <button
              type="button"
              onClick={onClose}
              className="rounded-lg border border-white/10 px-5 py-3 text-sm text-gray-300 hover:bg-white/5"
            >
              Cancel
            </button>

            <button
              type="submit"
              disabled={
                loading ||
                checkingPayment ||
                !payment ||
                availableBalance <= 0
              }
              className="rounded-lg bg-purple-600 px-6 py-3 text-sm font-medium text-white transition hover:bg-purple-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading ? "Creating..." : "Create Refund"}
            </button>
          </div>

        </form>
      </div>
    </div>
  );
}

export default CreateRefundModal;
