import { Search, Plus } from "lucide-react";

interface RefundToolbarProps {
  searchTerm: string;
  onSearchChange: (value: string) => void;
  statusFilter: string;
  onStatusChange: (value: string) => void;
  onCreateRefund: () => void;
  canCreate: boolean;
}

function RefundToolbar({
  searchTerm,
  onSearchChange,
  statusFilter,
  onStatusChange,
  onCreateRefund,
  canCreate,
}: RefundToolbarProps) {
  return (
    <div className="flex flex-col gap-4 rounded-xl border border-white/10 bg-[#181824] p-5 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex flex-1 flex-col gap-3 sm:flex-row">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-500" />

          <input
            type="text"
            placeholder="Search by refund reference, reason or payment ID..."
            value={searchTerm}
            onChange={(event) => onSearchChange(event.target.value)}
            className="w-full rounded-lg border border-white/10 bg-[#0d0d14] py-3 pl-10 pr-4 text-sm text-white outline-none transition placeholder:text-gray-500 focus:border-purple-500"
          />
        </div>

        <select
          value={statusFilter}
          onChange={(event) => onStatusChange(event.target.value)}
          className="rounded-lg border border-white/10 bg-[#0d0d14] px-4 py-3 text-sm text-gray-300 outline-none focus:border-purple-500"
        >
          <option value="All">All Statuses</option>
          <option value="Pending">Pending</option>
          <option value="Successful">Successful</option>
          <option value="Failed">Failed</option>
        </select>
      </div>

      {canCreate && (
        <button
          type="button"
          onClick={onCreateRefund}
          className="flex items-center justify-center gap-2 rounded-lg bg-purple-600 px-5 py-3 text-sm font-medium text-white transition hover:bg-purple-700"
        >
          <Plus className="h-4 w-4" />
          Create Refund
        </button>
      )}
    </div>
  );
}

export default RefundToolbar;
