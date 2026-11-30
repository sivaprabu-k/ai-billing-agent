import { X, FileText } from "lucide-react";
import type { Invoice } from "../../types/invoice";

interface InvoiceDetailsProps {
  invoice: Invoice;
  onClose: () => void;
}

function InvoiceDetails({ invoice, onClose }: InvoiceDetailsProps) {
  const formatDate = (value: string | null) => {
    if (!value) return "—";

    return new Date(`${value}T00:00:00`).toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  };

  const formatCurrency = (amount: string | number) =>
    Number(amount).toLocaleString("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
    });

  const statusStyles: Record<Invoice["status"], string> = {
    Draft: "bg-gray-500/10 text-gray-400",
    Issued: "bg-blue-500/10 text-blue-400",
    Paid: "bg-green-500/10 text-green-400",
    "Partially Paid": "bg-yellow-500/10 text-yellow-400",
    Overdue: "bg-red-500/10 text-red-400",
    Cancelled: "bg-gray-500/10 text-gray-500",
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">
      <div className="max-h-[90vh] w-full max-w-4xl overflow-y-auto rounded-xl border border-white/10 bg-[#181824]">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-white/10 bg-[#181824] px-6 py-5">
          <div className="flex items-center gap-3">
            <div className="rounded-lg bg-purple-500/10 p-3">
              <FileText className="h-5 w-5 text-purple-400" />
            </div>

            <div>
              <h2 className="text-xl font-semibold text-white">
                Invoice Details
              </h2>
              <p className="mt-1 text-sm text-gray-400">
                {invoice.invoice_number}
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-2 text-gray-400 transition hover:bg-white/5 hover:text-white"
            aria-label="Close invoice details"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="space-y-7 p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="text-sm text-gray-400">Invoice Number</p>
              <h3 className="mt-1 text-lg font-semibold text-white">
                {invoice.invoice_number}
              </h3>
            </div>

            <span
              className={`rounded-full px-4 py-2 text-sm font-medium ${statusStyles[invoice.status]}`}
            >
              {invoice.status}
            </span>
          </div>

          <div className="grid grid-cols-1 gap-5 rounded-lg border border-white/10 bg-[#0d0d14] p-5 sm:grid-cols-3">
            <div>
              <p className="text-xs text-gray-500">Customer ID</p>
              <p className="mt-2 text-sm font-medium text-white">
                #{invoice.customer_id}
              </p>
            </div>

            <div>
              <p className="text-xs text-gray-500">Invoice Date</p>
              <p className="mt-2 text-sm font-medium text-white">
                {formatDate(invoice.invoice_date)}
              </p>
            </div>

            <div>
              <p className="text-xs text-gray-500">Due Date</p>
              <p className="mt-2 text-sm font-medium text-white">
                {formatDate(invoice.due_date)}
              </p>
            </div>
          </div>

          <div>
            <h3 className="mb-4 text-base font-semibold text-white">
              Invoice Items
            </h3>

            <div className="overflow-x-auto rounded-lg border border-white/10">
              <table className="w-full min-w-[650px] text-left">
                <thead className="bg-white/[0.03]">
                  <tr className="text-xs text-gray-500">
                    <th className="px-4 py-4 font-medium">Description</th>
                    <th className="px-4 py-4 font-medium">Quantity</th>
                    <th className="px-4 py-4 font-medium">Unit Price</th>
                    <th className="px-4 py-4 font-medium">Tax</th>
                    <th className="px-4 py-4 text-right font-medium">
                      Total
                    </th>
                  </tr>
                </thead>

                <tbody className="divide-y divide-white/5">
                  {invoice.items.map((item) => (
                    <tr key={item.id}>
                      <td className="px-4 py-4 text-sm text-white">
                        {item.description}
                      </td>

                      <td className="px-4 py-4 text-sm text-gray-400">
                        {item.quantity}
                      </td>

                      <td className="px-4 py-4 text-sm text-gray-400">
                        {formatCurrency(item.unit_price)}
                      </td>

                      <td className="px-4 py-4 text-sm text-gray-400">
                        {Number(item.tax_rate)}%
                      </td>

                      <td className="px-4 py-4 text-right text-sm font-medium text-white">
                        {formatCurrency(item.line_total)}
                      </td>
                    </tr>
                  ))}

                  {invoice.items.length === 0 && (
                    <tr>
                      <td
                        colSpan={5}
                        className="px-4 py-8 text-center text-sm text-gray-500"
                      >
                        No invoice items found.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>

          <div className="ml-auto max-w-sm space-y-3 rounded-lg border border-white/10 bg-[#0d0d14] p-5">
            <div className="flex justify-between text-sm text-gray-400">
              <span>Subtotal</span>
              <span>{formatCurrency(invoice.subtotal)}</span>
            </div>

            <div className="flex justify-between text-sm text-gray-400">
              <span>Tax Amount</span>
              <span>{formatCurrency(invoice.tax_amount)}</span>
            </div>

            <div className="flex justify-between border-t border-white/10 pt-3 text-base font-semibold text-white">
              <span>Total Amount</span>
              <span>{formatCurrency(invoice.total_amount)}</span>
            </div>
          </div>

          {invoice.notes && (
            <div className="rounded-lg border border-white/10 bg-[#0d0d14] p-5">
              <h3 className="text-sm font-semibold text-white">Notes</h3>
              <p className="mt-2 whitespace-pre-wrap text-sm text-gray-400">
                {invoice.notes}
              </p>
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

export default InvoiceDetails;
