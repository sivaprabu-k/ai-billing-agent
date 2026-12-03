import {
  AlertCircle,
  Clock,
  CheckCircle2,
  FileWarning,
} from "lucide-react";

interface DisputeStatsProps {
  totalDisputes: number;
  openDisputes: number;
  underReviewDisputes: number;
  resolvedDisputes: number;
}

function DisputeStats({
  totalDisputes,
  openDisputes,
  underReviewDisputes,
  resolvedDisputes,
}: DisputeStatsProps) {
  const stats = [
    {
      label: "Total Disputes",
      value: totalDisputes,
      icon: FileWarning,
      iconColor: "text-purple-400",
      iconBg: "bg-purple-500/10",
    },
    {
      label: "Open Disputes",
      value: openDisputes,
      icon: AlertCircle,
      iconColor: "text-yellow-400",
      iconBg: "bg-yellow-500/10",
    },
    {
      label: "Under Review",
      value: underReviewDisputes,
      icon: Clock,
      iconColor: "text-blue-400",
      iconBg: "bg-blue-500/10",
    },
    {
      label: "Resolved Disputes",
      value: resolvedDisputes,
      icon: CheckCircle2,
      iconColor: "text-green-400",
      iconBg: "bg-green-500/10",
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {stats.map((stat) => {
        const Icon = stat.icon;

        return (
          <div
            key={stat.label}
            className="rounded-xl border border-white/10 bg-[#181824] p-5"
          >
            <div className="flex items-center justify-between">
              <p className="text-sm text-gray-400">
                {stat.label}
              </p>

              <div className={`rounded-lg p-2 ${stat.iconBg}`}>
                <Icon className={`h-5 w-5 ${stat.iconColor}`} />
              </div>
            </div>

            <p className="mt-4 text-2xl font-semibold text-white">
              {stat.value}
            </p>
          </div>
        );
      })}
    </div>
  );
}

export default DisputeStats;
