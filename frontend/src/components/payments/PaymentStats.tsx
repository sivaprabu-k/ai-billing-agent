import {
  CreditCard,
  CheckCircle,
  IndianRupee,
  Clock,
} from "lucide-react";

import StatCard from "../dashboard/StatCard";

interface PaymentStatsProps {
  totalPayments: number;
  successfulPayments: number;
  totalAmountCollected: number;
  pendingPayments: number;
}

function PaymentStats({
  totalPayments,
  successfulPayments,
  totalAmountCollected,
  pendingPayments,
}: PaymentStatsProps) {
  const stats = [
    {
      title: "Total Payments",
      value: totalPayments.toLocaleString("en-IN"),
      change: `${successfulPayments} successful`,
      trend: "up" as const,
      description: "payment records",
      icon: CreditCard,
    },
    {
      title: "Successful Payments",
      value: successfulPayments.toLocaleString("en-IN"),
      change: `${totalPayments > 0
        ? ((successfulPayments / totalPayments) * 100).toFixed(1)
        : "0.0"}%`,
      trend: "up" as const,
      description: "success rate",
      icon: CheckCircle,
    },
    {
      title: "Total Amount Collected",
      value: `₹${totalAmountCollected.toLocaleString("en-IN", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
      })}`,
      change: "Successful payments",
      trend: "up" as const,
      description: "total collected",
      icon: IndianRupee,
    },
    {
      title: "Pending Payments",
      value: pendingPayments.toLocaleString("en-IN"),
      change: "Awaiting completion",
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

export default PaymentStats;
