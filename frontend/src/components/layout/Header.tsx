import { useEffect, useState } from "react";
import {
  Search,
  Bell,
  CalendarDays,
  LogOut,
  RefreshCw,
  ExternalLink,
  X,
} from "lucide-react";

import { useAuth } from "../../context/AuthContext";
import {
  getNotifications,
  retryNotification,
} from "../../services/notificationService";

import type { Notification } from "../../types/notification";

interface HeaderProps {
  activePage: string;
}

function Header({ activePage }: HeaderProps) {
  const { user, logout } = useAuth();

  const [isNotificationOpen, setIsNotificationOpen] = useState(false);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [retryingId, setRetryingId] = useState<number | null>(null);
  const [error, setError] = useState("");

  const canRetry =
    user?.role?.name === "Admin" ||
    user?.role?.name === "Billing Staff";

  const initials = user?.name
    ? user.name
        .trim()
        .split(/\s+/)
        .map((part) => part[0])
        .join("")
        .slice(0, 2)
        .toUpperCase()
    : "U";

  useEffect(() => {
    if (!isNotificationOpen) return;

    const fetchNotifications = async () => {
      try {
        setIsLoading(true);
        setError("");

        const response = await getNotifications({
          page: 1,
          limit: 5,
        });

        setNotifications(response.items);
      } catch {
        setError("Unable to load notifications. Please try again.");
      } finally {
        setIsLoading(false);
      }
    };

    fetchNotifications();
  }, [isNotificationOpen]);

  const handleRetry = async (notificationId: number) => {
    try {
      setRetryingId(notificationId);
      setError("");

      const updatedNotification =
        await retryNotification(notificationId);

      setNotifications((current) =>
        current.map((notification) =>
          notification.id === notificationId
            ? updatedNotification
            : notification,
        ),
      );
    } catch {
      setError("Unable to retry notification. Please try again.");
    } finally {
      setRetryingId(null);
    }
  };

  const handleOpenEmail = (notification: Notification) => {
    const mailtoUrl =
      `mailto:${notification.recipient}` +
      `?subject=${encodeURIComponent(notification.subject)}` +
      `&body=${encodeURIComponent(notification.message)}`;

    window.location.href = mailtoUrl;
  };

  const handleLogout = async () => {
    await logout();
  };

  const failedCount = notifications.filter(
    (notification) => notification.status === "Failed",
  ).length;

  return (
    <header className="flex min-h-[76px] items-center justify-between gap-4 border-b border-[#272731] bg-[#0d0d11] px-8">
      <div>
        <div className="mb-1 flex items-center gap-2 text-[11px] text-zinc-500">
          <span>Workspace</span>
          <span>/</span>
          <span className="text-purple-400">{activePage}</span>
        </div>

        <h2 className="text-lg font-semibold text-white">
          {activePage}
        </h2>
      </div>

      <div className="flex items-center gap-5">
        {/* Search */}
        <div className="hidden w-64 items-center gap-2 rounded-lg border border-[#272731] bg-[#131319] px-3 py-2.5 md:flex">
          <Search size={16} className="text-zinc-500" />

          <input
            type="text"
            placeholder="Search anything..."
            className="w-full bg-transparent text-xs text-white outline-none placeholder:text-zinc-600"
          />

          <span className="rounded border border-[#383843] px-1.5 py-0.5 text-[9px] text-zinc-500">
            /
          </span>
        </div>

        {/* Date */}
        <div className="hidden items-center gap-2 text-xs text-zinc-400 lg:flex">
          <CalendarDays size={15} />
          <span>
            {new Date().toLocaleDateString("en-IN", {
              day: "2-digit",
              month: "short",
              year: "numeric",
            })}
          </span>
        </div>

        {/* Notifications */}
        <div className="relative">
          <button
            type="button"
            aria-label="Notifications"
            aria-expanded={isNotificationOpen}
            onClick={() =>
              setIsNotificationOpen((current) => !current)
            }
            className="relative rounded-lg p-2 text-zinc-400 transition hover:bg-[#1b1b24] hover:text-white"
          >
            <Bell size={19} />

            {failedCount > 0 && (
              <span className="absolute -right-1 -top-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-red-500 px-1 text-[9px] font-bold text-white">
                {failedCount}
              </span>
            )}
          </button>

          {isNotificationOpen && (
            <div className="absolute right-0 top-full z-50 mt-3 w-[380px] max-w-[calc(100vw-32px)] overflow-hidden rounded-xl border border-[#30283d] bg-[#110D1D] shadow-2xl shadow-black/50">

              {/* Dropdown Header */}
              <div className="flex items-center justify-between border-b border-white/10 px-4 py-4">
                <div>
                  <h3 className="text-sm font-semibold text-white">
                    Notifications
                  </h3>
                  <p className="mt-1 text-[11px] text-zinc-500">
                    Latest 5 notifications
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() => setIsNotificationOpen(false)}
                  aria-label="Close notifications"
                  className="rounded-lg p-1.5 text-zinc-500 transition hover:bg-white/5 hover:text-white"
                >
                  <X size={16} />
                </button>
              </div>

              {/* Notification List */}
              <div className="max-h-[420px] overflow-y-auto">

                {isLoading ? (
                  <div className="flex items-center justify-center gap-2 px-4 py-10 text-sm text-zinc-400">
                    <RefreshCw size={16} className="animate-spin" />
                    Loading notifications...
                  </div>
                ) : error && notifications.length === 0 ? (
                  <div className="px-4 py-8 text-center">
                    <p className="text-sm text-red-400">{error}</p>
                    <button
                      type="button"
                      onClick={() => {
                        setIsNotificationOpen(false);
                        setTimeout(() => setIsNotificationOpen(true), 0);
                      }}
                      className="mt-3 text-xs font-medium text-purple-400 hover:text-purple-300"
                    >
                      Try again
                    </button>
                  </div>
                ) : notifications.length === 0 ? (
                  <div className="px-4 py-10 text-center">
                    <Bell
                      size={26}
                      className="mx-auto mb-3 text-zinc-600"
                    />
                    <p className="text-sm text-zinc-300">
                      No notifications yet
                    </p>
                    <p className="mt-1 text-xs text-zinc-500">
                      Your notifications will appear here.
                    </p>
                  </div>
                ) : (
                  <div className="divide-y divide-white/5">
                    {notifications.map((notification) => (
                      <div
                        key={notification.id}
                        className="px-4 py-4 transition hover:bg-white/[0.03]"
                      >
                        <div className="flex items-start justify-between gap-3">
                          <div className="min-w-0 flex-1">
                            <p className="text-xs font-semibold text-purple-300">
                              {notification.notification_type}
                            </p>

                            <p className="mt-1 text-sm font-medium text-white">
                              {notification.subject}
                            </p>

                            <p className="mt-1 break-all text-[11px] text-zinc-500">
                              To: {notification.recipient}
                            </p>
                          </div>

                          <span
                            className={`shrink-0 rounded-full px-2 py-1 text-[10px] font-semibold ${
                              notification.status === "Sent"
                                ? "bg-emerald-500/10 text-emerald-400"
                                : notification.status === "Failed"
                                  ? "bg-red-500/10 text-red-400"
                                  : "bg-yellow-500/10 text-yellow-400"
                            }`}
                          >
                            {notification.status}
                          </span>
                        </div>

                        <p className="mt-2 line-clamp-2 text-xs leading-relaxed text-zinc-400">
                          {notification.message}
                        </p>

                        <div className="mt-3 flex items-center justify-between gap-2">
                          <span className="text-[10px] text-zinc-600">
                            {new Date(
                              notification.created_at,
                            ).toLocaleString("en-IN", {
                              day: "2-digit",
                              month: "short",
                              year: "numeric",
                              hour: "2-digit",
                              minute: "2-digit",
                            })}
                          </span>

                          {notification.status === "Failed" &&
                            canRetry && (
                              <button
                                type="button"
                                disabled={retryingId === notification.id}
                                onClick={() =>
                                  handleRetry(notification.id)
                                }
                                className="flex items-center gap-1.5 rounded-lg bg-purple-600/15 px-2.5 py-1.5 text-[11px] font-semibold text-purple-300 transition hover:bg-purple-600/25 disabled:cursor-not-allowed disabled:opacity-50"
                              >
                                <RefreshCw
                                  size={12}
                                  className={
                                    retryingId === notification.id
                                      ? "animate-spin"
                                      : ""
                                  }
                                />
                                {retryingId === notification.id
                                  ? "Retrying..."
                                  : "Retry Email"}
                              </button>
                            )}

                          {notification.status === "Sent" && (
                            <button
                              type="button"
                              onClick={() =>
                                handleOpenEmail(notification)
                              }
                              className="flex items-center gap-1.5 rounded-lg bg-purple-600/15 px-2.5 py-1.5 text-[11px] font-semibold text-purple-300 transition hover:bg-purple-600/25"
                            >
                              <ExternalLink size={12} />
                              Open Email
                            </button>
                          )}
                        </div>

                        {notification.error_message && (
                          <p className="mt-2 rounded-md bg-red-500/5 px-2 py-1.5 text-[10px] text-red-400">
                            {notification.error_message}
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {error && notifications.length > 0 && (
                <p className="border-t border-white/10 px-4 py-2 text-xs text-red-400">
                  {error}
                </p>
              )}

              <div className="border-t border-white/10 px-4 py-3">
                <p className="text-center text-[10px] text-zinc-500">
                  Showing the latest 5 notification records
                </p>
              </div>
            </div>
          )}
        </div>

        {/* User Profile */}
        <div className="flex items-center gap-3 border-l border-[#272731] pl-4">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-purple-500/20 text-xs font-bold text-purple-300">
            {initials}
          </div>

          <div className="hidden text-left sm:block">
            <p className="text-xs font-semibold text-white">
              {user?.name}
            </p>

            <p className="text-[10px] text-zinc-500">
              {user?.role?.name || "User"}
            </p>
          </div>

          {/* Logout */}
          <button
            type="button"
            onClick={handleLogout}
            title="Logout"
            aria-label="Logout"
            className="rounded-lg p-2 text-zinc-400 transition hover:bg-red-500/10 hover:text-red-400"
          >
            <LogOut size={17} />
          </button>
        </div>
      </div>
    </header>
  );
}

export default Header;
