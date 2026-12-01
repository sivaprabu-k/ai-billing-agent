import { useEffect, useState } from "react";
import { X } from "lucide-react";

import type { Invoice } from "../../types/invoice";
import type {
  PaymentCreate,
  PaymentSummary,
} from "../../types/payment";

import { getInvoices } from "../../services/invoiceService";
import { getInvoicePaymentSummary } from "../../services/paymentService";

interface RecordPaymentModalProps {
  loading: boolean;
  onSubmit: (paymentData: PaymentCreate) => Promise<void>;
  onClose: () => void;
}

function RecordPaymentModal({
  loading,
  onSubmit,
  onClose,
}: RecordPaymentModalProps) {
  const [invoices, setInvoices] = useState<Invoice[]>([]);
  const [invoiceLoading, setInvoiceLoading] = useState(true);

  const [selectedInvoiceId, setSelectedInvoiceId] = useState("");
  const [paymentSummary, setPaymentSummary] =
    useState<PaymentSummary | null>(null);
  const [summaryLoading, setSummaryLoading] = useState(false);

  const [amount, setAmount] = useState("");
  const [paymentMethod, setPaymentMethod] = useState("UPI");
  const [paymentReference, setPaymentReference] = useState("");
  const [notes, setNotes] = useState("");

  const [error, setError] = useState("");

  const eligibleInvoices = invoices.filter((invoice) =>
    ["Issued", "Overdue", "Partially Paid"].includes(invoice.status)
  );

  const selectedInvoice = eligibleInvoices.find(
    (invoice) => invoice.id === Number(selectedInvoiceId)
  );

  useEffect(() => {
    let cancelled = false;

    const fetchInvoices = async () => {
      try {
        setInvoiceLoading(true);

        const firstPage = await getInvoices({
          page: 1,
          limit: 100,
        });

        const remainingPages = await Promise.all(
          Array.from(
            { length: Math.max(0, firstPage.pagination.total_pages - 1) },
            (_, index) =>
              getInvoices({
                page: index + 2,
                limit: 100,
              })
          )
        );

        if (!cancelled) {
          setInvoices([
            ...firstPage.items,
            ...remainingPages.flatMap((page) => page.items),
          ]);
        }
      } catch {
        if (!cancelled) {
          setError("Failed to load invoices. Please try again.");
        }
      } finally {
        if (!cancelled) {
          setInvoiceLoading(false);
        }
      }
    };

    fetchInvoices();

    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    let cancelled = false;

    const fetchPaymentSummary = async () => {
      if (!selectedInvoiceId) {
        setPaymentSummary(null);
        return;
      }

      try {
        setSummaryLoading(true);
        setPaymentSummary(null);
        setError("");

        const summary = await getInvoicePaymentSummary(
          Number(selectedInvoiceId)
        );

        if (!cancelled) {
          setPaymentSummary(summary);
        }
      } catch {
        if (!cancelled) {
          setError("Failed to load invoice payment summary.");
        }
      } finally {
        if (!cancelled) {
          setSummaryLoading(false);
        }
      }
    };

    fetchPaymentSummary();

    return () => {
      cancelled = true;
    };
  }, [selectedInvoiceId]);

  const formatCurrency = (value: string | number) =>
    Number(value).toLocaleString("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
    });

  const handleSubmit = async (
    event: React.FormEvent<HTMLFormElement>
  ) => {
    event.preventDefault();
    setError("");

    if (!selectedInvoiceId || !selectedInvoice) {
      setError("Please select an invoice.");
      return;
    }

    const paymentAmount = Number(amount);
    const outstandingBalance = Number(
      paymentSummary?.outstanding_balance
    );

    if (!paymentSummary) {
      setError("Invoice payment summary is not available.");
      return;
    }

    if (!Number.isFinite(paymentAmount) || paymentAmount <= 0) {
      setError("Payment amount must be greater than zero.");
      return;
    }

    if (paymentAmount > outstandingBalance) {
      setError(
        `Payment cannot exceed the outstanding balance of ${formatCurrency(outstandingBalance)}.`
      );
      return;
    }

    if (!paymentMethod.trim()) {
      setError("Please select a payment method.");
      return;
    }

    try {
      const paymentData: PaymentCreate = {
        invoice_id: Number(selectedInvoiceId),
        amount: paymentAmount,
        payment_method: paymentMethod,
        payment_reference: paymentReference.trim() || null,
        notes: notes.trim() || null,
      };

      await onSubmit(paymentData);
    } catch {
      setError("Failed to record payment. Please try again.");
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
              Record Payment
            </h2>
            <p className="mt-1 text-sm text-gray-400">
              Record a payment against an outstanding invoice.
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
              Select Invoice *
            </label>

            <select
              required
              value={selectedInvoiceId}
              onChange={(event) => {
                setSelectedInvoiceId(event.target.value);
                setAmount("");
                setError("");
              }}
              disabled={invoiceLoading}
              className={`${inputClass} disabled:opacity-60`}
            >
              <option value="">
                {invoiceLoading
                  ? "Loading invoices..."
                  : "Select an invoice"}
              </option>

              {eligibleInvoices.map((invoice) => (
                <option key={invoice.id} value={invoice.id}>
                  {invoice.invoice_number} - {invoice.status}
                </option>
              ))}
            </select>

            {!invoiceLoading && eligibleInvoices.length === 0 && (
              <p className="mt-2 text-xs text-gray-500">
                No invoices are currently eligible for payment.
              </p>
            )}
          </div>

          {selectedInvoice && (
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div className="rounded-lg border border-white/10 bg-[#0d0d14] p-5">
                <p className="text-sm text-gray-400">
                  Invoice Total
                </p>

                <p className="mt-2 text-xl font-semibold text-white">
                  {formatCurrency(selectedInvoice.total_amount)}
                </p>
              </div>

              <div className="rounded-lg border border-purple-500/20 bg-purple-500/5 p-5">
                <p className="text-sm text-gray-400">
                  Outstanding Balance
                </p>

                <p className="mt-2 text-xl font-semibold text-purple-400">
                  {summaryLoading
                    ? "Loading..."
                    : paymentSummary
                      ? formatCurrency(paymentSummary.outstanding_balance)
                      : "—"}
                </p>
              </div>
            </div>
          )}

          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Payment Amount (₹) *
            </label>

            <input
              required
              type="number"
              min="0.01"
              step="0.01"
              value={amount}
              onChange={(event) => setAmount(event.target.value)}
              placeholder="Enter payment amount"
              disabled={!paymentSummary || summaryLoading}
              className={inputClass}
            />

            {paymentSummary && (
              <p className="mt-2 text-xs text-gray-500">
                Maximum payable amount:{" "}
                {formatCurrency(paymentSummary.outstanding_balance)}
              </p>
            )}
          </div>

          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Payment Method *
            </label>

            <select
              required
              value={paymentMethod}
              onChange={(event) =>
                setPaymentMethod(event.target.value)
              }
              className={inputClass}
            >
              <option value="UPI">UPI</option>
              <option value="Card">Card</option>
              <option value="Bank Transfer">Bank Transfer</option>
              <option value="Cash">Cash</option>
              <option value="Cheque">Cheque</option>
            </select>
          </div>

          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Payment Reference
            </label>

            <input
              type="text"
              maxLength={100}
              value={paymentReference}
              onChange={(event) =>
                setPaymentReference(event.target.value)
              }
              placeholder="Enter transaction reference (optional)"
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
              placeholder="Additional payment notes..."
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
                invoiceLoading ||
                summaryLoading ||
                !paymentSummary ||
                Number(paymentSummary.outstanding_balance) <= 0
              }
              className="rounded-lg bg-purple-600 px-6 py-3 text-sm font-medium text-white transition hover:bg-purple-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {loading ? "Recording..." : "Record Payment"}
            </button>
          </div>

        </form>
      </div>
    </div>
  );
}

export default RecordPaymentModal;
