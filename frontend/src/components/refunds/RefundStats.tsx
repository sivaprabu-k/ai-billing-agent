import {
  Receipt,
  CheckCircle,
  IndianRupee,
  Clock,
} from "lucide-react";

import StatCard from "../dashboard/StatCard";

interface RefundStatsProps {
  totalRefunds: number;
  successfulRefunds: number;
  totalRefundedAmount: number;
  pendingRefunds: number;
}

function RefundStats({
  totalRefunds,
  successfulRefunds,
  totalRefundedAmount,
  pendingRefunds,
}: RefundStatsProps) {
  const stats = [
    {
      title: "Total Refunds",
      value: totalRefunds.toLocaleString("en-IN"),
      change: `${successfulRefunds} successful`,
      trend: "up" as const,
      description: "refund records",
      icon: Receipt,
    },
    {
      title: "Successful Refunds",
      value: successfulRefunds.toLocaleString("en-IN"),
      change: `${
        totalRefunds > 0
          ? ((successfulRefunds / totalRefunds) * 100).toFixed(1)
          : "0.0"
      }%`,
      trend: "up" as const,
      description: "success rate",
      icon: CheckCircle,
    },
    {
      title: "Total Refunded",
      value: `₹${totalRefundedAmount.toLocaleString("en-IN", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
      })}`,
      change: "Successful refunds",
      trend: "down" as const,
      description: "total refunded",
      icon: IndianRupee,
    },
    {
      title: "Pending Refunds",
      value: pendingRefunds.toLocaleString("en-IN"),
      change: "Awaiting processing",
      trend: "down" as const,
      description: "pending records",
      icon: Clock,
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
      {stats.map((stat) => (
        <StatCard key={stat.title} {...stat} />
      ))}
    </div>
  );
}

export default RefundStats;
