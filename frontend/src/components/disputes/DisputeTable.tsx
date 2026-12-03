import { Eye } from "lucide-react";
import type { Dispute, DisputeStatus } from "../../types/dispute";

interface DisputeTableProps {
  disputes: Dispute[];
  onViewDispute: (disputeId: number) => void;
}

function DisputeTable({
  disputes,
  onViewDispute,
}: DisputeTableProps) {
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

  const getStatusStyles = (status: DisputeStatus) => {
    const styles: Record<DisputeStatus, string> = {
      Open: "bg-yellow-500/10 text-yellow-400",
      "Under Review": "bg-blue-500/10 text-blue-400",
      Resolved: "bg-green-500/10 text-green-400",
      Rejected: "bg-red-500/10 text-red-400",
    };

    return styles[status];
  };

  const getRelatedRecord = (dispute: Dispute) => {
    const records: string[] = [];

    if (dispute.invoice_id !== null) {
      records.push(`Invoice #${dispute.invoice_id}`);
    }

    if (dispute.payment_id !== null) {
      records.push(`Payment #${dispute.payment_id}`);
    }

    return records.length > 0 ? records.join(" / ") : "—";
  };

  return (
    <div className="overflow-hidden rounded-xl border border-white/10 bg-[#181824]">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[1150px] text-left">
          <thead className="border-b border-white/10 bg-white/[0.02]">
            <tr className="text-xs uppercase tracking-wider text-gray-500">
              <th className="px-6 py-5 font-medium">Dispute ID</th>
              <th className="px-6 py-5 font-medium">Customer</th>
              <th className="px-6 py-5 font-medium">Related Record</th>
              <th className="px-6 py-5 font-medium">Dispute Type</th>
              <th className="px-6 py-5 font-medium">Amount</th>
              <th className="px-6 py-5 font-medium">Created Date</th>
              <th className="px-6 py-5 font-medium">Status</th>
              <th className="px-6 py-5 text-right font-medium">Actions</th>
            </tr>
          </thead>

          <tbody className="divide-y divide-white/5">
            {disputes.length === 0 ? (
              <tr>
                <td
                  colSpan={8}
                  className="px-6 py-12 text-center text-sm text-gray-500"
                >
                  No disputes found.
                </td>
              </tr>
            ) : (
              disputes.map((dispute) => (
                <tr
                  key={dispute.id}
                  className="transition hover:bg-white/[0.02]"
                >
                  <td className="px-6 py-5 text-sm font-medium text-white">
                    #{dispute.id}
                  </td>

                  <td className="px-6 py-5">
                    {dispute.customer ? (
                      <div>
                        <p className="text-sm font-medium text-white">
                          {dispute.customer.name}
                        </p>
                        <p className="mt-1 text-xs text-gray-500">
                          {dispute.customer.customer_code}
                        </p>
                      </div>
                    ) : (
                      <span className="text-sm text-gray-500">—</span>
                    )}
                  </td>

                  <td className="px-6 py-5 text-sm text-gray-400">
                    {getRelatedRecord(dispute)}
                  </td>

                  <td className="px-6 py-5 text-sm text-gray-300">
                    {dispute.dispute_type}
                  </td>

                  <td className="px-6 py-5 text-sm font-medium text-white">
                    {formatCurrency(dispute.disputed_amount)}
                  </td>

                  <td className="px-6 py-5 text-sm text-gray-400">
                    {formatDate(dispute.created_at)}
                  </td>

                  <td className="px-6 py-5">
                    <span
                      className={`rounded-full px-3 py-1.5 text-xs font-medium ${getStatusStyles(dispute.status)}`}
                    >
                      {dispute.status}
                    </span>
                  </td>

                  <td className="px-6 py-5">
                    <div className="flex items-center justify-end">
                      <button
                        type="button"
                        title="View Dispute"
                        onClick={() => onViewDispute(dispute.id)}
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

export default DisputeTable;
