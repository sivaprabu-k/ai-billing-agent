import { FileText, CircleCheck, Clock, IndianRupee } from "lucide-react";

interface InvoiceStatsProps {
  totalInvoices: number;
  paidInvoices: number;
  pendingInvoices: number;
  totalRevenue: number;
}

function InvoiceStats({
  totalInvoices,
  paidInvoices,
  pendingInvoices,
  totalRevenue,
}: InvoiceStatsProps) {
  const stats = [
    {
      title: "Total Invoices",
      value: totalInvoices,
      icon: FileText,
      iconColor: "text-purple-400",
      iconBg: "bg-purple-500/10",
    },
    {
      title: "Paid Invoices",
      value: paidInvoices,
      icon: CircleCheck,
      iconColor: "text-green-400",
      iconBg: "bg-green-500/10",
    },
    {
      title: "Pending Invoices",
      value: pendingInvoices,
      icon: Clock,
      iconColor: "text-yellow-400",
      iconBg: "bg-yellow-500/10",
    },
    {
      title: "Total Revenue",
      value: `₹${totalRevenue.toLocaleString("en-IN", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
      })}`,
      icon: IndianRupee,
      iconColor: "text-blue-400",
      iconBg: "bg-blue-500/10",
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
      {stats.map((stat) => {
        const Icon = stat.icon;

        return (
          <div
            key={stat.title}
            className="rounded-xl border border-white/10 bg-[#181824] p-6"
          >
            <div className="flex items-center justify-between">
              <p className="text-sm text-gray-400">{stat.title}</p>

              <div className={`rounded-lg p-3 ${stat.iconBg}`}>
                <Icon className={`h-5 w-5 ${stat.iconColor}`} />
              </div>
            </div>

            <h3 className="mt-5 text-2xl font-semibold text-white">
              {stat.value}
            </h3>
          </div>
        );
      })}
    </div>
  );
}

export default InvoiceStats;
