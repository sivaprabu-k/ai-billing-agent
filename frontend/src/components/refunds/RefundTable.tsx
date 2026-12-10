import { Eye } from "lucide-react";
import type { Refund } from "../../types/refund";

interface RefundTableProps {
  refunds: Refund[];
  onViewRefund: (refundId: number) => void;
}

function RefundTable({
  refunds,
  onViewRefund,
}: RefundTableProps) {
  const formatDate = (value: string) => {
    return new Date(value).toLocaleString("en-IN", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const formatCurrency = (amount: string | number) => {
    return Number(amount).toLocaleString("en-IN", {
      style: "currency",
      currency: "INR",
      minimumFractionDigits: 2,
    });
  };

  const getStatusStyles = (status: Refund["status"]) => {
    const styles: Record<Refund["status"], string> = {
      Successful: "bg-green-500/10 text-green-400",
      Failed: "bg-red-500/10 text-red-400",
      Pending: "bg-yellow-500/10 text-yellow-400",
    };

    return styles[status];
  };

  return (
    <div className="overflow-hidden rounded-xl border border-white/10 bg-[#181824]">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[1050px] text-left">
          <thead className="border-b border-white/10 bg-white/[0.02]">
            <tr className="text-xs uppercase tracking-wider text-gray-500">
              <th className="px-6 py-5 font-medium">Refund ID</th>
              <th className="px-6 py-5 font-medium">Payment ID</th>
              <th className="px-6 py-5 font-medium">Amount</th>
              <th className="px-6 py-5 font-medium">Reference</th>
              <th className="px-6 py-5 font-medium">Reason</th>
              <th className="px-6 py-5 font-medium">Refund Date</th>
              <th className="px-6 py-5 font-medium">Status</th>
              <th className="px-6 py-5 text-right font-medium">Actions</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-white/5">
            {refunds.length === 0 ? (
              <tr>
                <td
                  colSpan={8}
                  className="px-6 py-12 text-center text-sm text-gray-500"
                >
                  No refunds found.
                </td>
              </tr>
            ) : (
              refunds.map((refund) => (
                <tr
                  key={refund.id}
                  className="transition hover:bg-white/[0.02]"
                >
                  <td className="px-6 py-5 text-sm font-medium text-white">
                    #{refund.id}
                  </td>

                  <td className="px-6 py-5 text-sm text-gray-400">
                    #{refund.payment_id}
                  </td>

                  <td className="px-6 py-5 text-sm font-medium text-white">
                    {formatCurrency(refund.amount)}
                  </td>

                  <td className="px-6 py-5 text-sm text-gray-400">
                    {refund.refund_reference || "—"}
                  </td>

                  <td className="max-w-[220px] truncate px-6 py-5 text-sm text-gray-400">
                    {refund.refund_reason}
                  </td>

                  <td className="px-6 py-5 text-sm text-gray-400">
                    {formatDate(refund.refund_date)}
                  </td>

                  <td className="px-6 py-5">
                    <span
                      className={`rounded-full px-3 py-1.5 text-xs font-medium ${getStatusStyles(refund.status)}`}
                    >
                      {refund.status}
                    </span>
                  </td>

                  <td className="px-6 py-5">
                    <div className="flex items-center justify-end">
                      <button
                        type="button"
                        title="View Refund"
                        onClick={() => onViewRefund(refund.id)}
                        className="rounded-lg p-2 text-gray-400 transition hover:bg-purple-500/10 hover:text-purple-400"
                      >
                        <Eye className="h-4 w-4" />
                      </button>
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

export default RefundTable;
