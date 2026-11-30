import { Eye, Pencil, Trash2, Send } from "lucide-react";
import type { Invoice } from "../../types/invoice";

interface InvoiceTableProps {
  invoices: Invoice[];
  onViewInvoice: (invoiceId: number) => void;
  onEditInvoice: (invoice: Invoice) => void;
  onDeleteInvoice?: (invoiceId: number) => void;
  onIssueInvoice?: (invoiceId: number) => void;
  canIssueInvoices?: boolean;
}

function InvoiceTable({
  invoices,
  onViewInvoice,
  onEditInvoice,
  onDeleteInvoice,
  onIssueInvoice,
  canIssueInvoices = false,
}: InvoiceTableProps) {
  const formatDate = (value: string | null) => {
    if (!value) return "—";

    return new Date(`${value}T00:00:00`).toLocaleDateString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
    });
  };

  const formatCurrency = (amount: string | number) => {
    return Number(amount).toLocaleString("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
    });
  };

  const getStatusStyles = (status: Invoice["status"]) => {
    const styles: Record<Invoice["status"], string> = {
      Draft: "bg-gray-500/10 text-gray-400",
      Issued: "bg-blue-500/10 text-blue-400",
      Paid: "bg-green-500/10 text-green-400",
      "Partially Paid": "bg-yellow-500/10 text-yellow-400",
      Overdue: "bg-red-500/10 text-red-400",
      Cancelled: "bg-gray-500/10 text-gray-500",
    };

    return styles[status];
  };

  return (
    <div className="overflow-hidden rounded-xl border border-white/10 bg-[#181824]">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[900px] text-left">
          <thead className="border-b border-white/10 bg-white/[0.02]">
            <tr className="text-xs uppercase tracking-wider text-gray-500">
              <th className="px-6 py-5 font-medium">Invoice</th>
              <th className="px-6 py-5 font-medium">Customer ID</th>
              <th className="px-6 py-5 font-medium">Invoice Date</th>
              <th className="px-6 py-5 font-medium">Due Date</th>
              <th className="px-6 py-5 font-medium">Amount</th>
              <th className="px-6 py-5 font-medium">Status</th>
              <th className="px-6 py-5 text-right font-medium">Actions</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-white/5">
            {invoices.length === 0 ? (
              <tr>
                <td
                  colSpan={7}
                  className="px-6 py-12 text-center text-sm text-gray-500"
                >
                  No invoices found.
                </td>
              </tr>
            ) : (
              invoices.map((invoice) => (
                <tr
                  key={invoice.id}
                  className="transition hover:bg-white/[0.02]"
                >
                  <td className="px-6 py-5">
                    <span className="text-sm font-medium text-white">
                      {invoice.invoice_number}
                    </span>
                  </td>

                  <td className="px-6 py-5 text-sm text-gray-400">
                    #{invoice.customer_id}
                  </td>

                  <td className="px-6 py-5 text-sm text-gray-400">
                    {formatDate(invoice.invoice_date)}
                  </td>

                  <td className="px-6 py-5 text-sm text-gray-400">
                    {formatDate(invoice.due_date)}
                  </td>

                  <td className="px-6 py-5 text-sm font-medium text-white">
                    {formatCurrency(invoice.total_amount)}
                  </td>

                  <td className="px-6 py-5">
                    <span
                      className={`rounded-full px-3 py-1.5 text-xs font-medium ${getStatusStyles(invoice.status)}`}
                    >
                      {invoice.status}
                    </span>
                  </td>

                  <td className="px-6 py-5">
                    <div className="flex items-center justify-end gap-2">
                      <button
                        type="button"
                        title="View Invoice"
                        onClick={() => onViewInvoice(invoice.id)}
                        className="rounded-lg p-2 text-gray-400 transition hover:bg-purple-500/10 hover:text-purple-400"
                      >
                        <Eye className="h-4 w-4" />
                      </button>

                      {invoice.status === "Draft" && (
                        <>
                          {canIssueInvoices && onIssueInvoice && (
                            <button
                              type="button"
                              title="Issue Invoice"
                              onClick={() => onIssueInvoice(invoice.id)}
                              className="rounded-lg p-2 text-gray-400 transition hover:bg-green-500/10 hover:text-green-400"
                            >
                              <Send className="h-4 w-4" />
                            </button>
                          )}

                          <button
                            type="button"
                            title="Edit Invoice"
                            onClick={() => onEditInvoice(invoice)}
                            className="rounded-lg p-2 text-gray-400 transition hover:bg-blue-500/10 hover:text-blue-400"
                          >
                            <Pencil className="h-4 w-4" />
                          </button>
                        </>
                      )}

                      {onDeleteInvoice && invoice.status === "Draft" && (
                        <button
                          type="button"
                          title="Delete Invoice"
                          onClick={() => onDeleteInvoice(invoice.id)}
                          className="rounded-lg p-2 text-gray-400 transition hover:bg-red-500/10 hover:text-red-400"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default InvoiceTable;
