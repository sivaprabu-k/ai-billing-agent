export type NotificationStatus = "Pending" | "Sent" | "Failed";
export type NotificationChannel = "Email";

export interface Notification {
  id: number;
  customer_id: number;
  invoice_id: number | null;
  payment_id: number | null;
  dispute_id: number | null;
  notification_type: string;
  channel: NotificationChannel;
  recipient: string;
  subject: string;
  message: string;
  status: NotificationStatus;
  retry_count: number;
  last_attempt_at: string | null;
  sent_at: string | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface NotificationPagination {
  page: number;
  limit: number;
  total_items: number;
  total_pages: number;
  has_next: boolean;
  has_previous: boolean;
}

export interface NotificationListResponse {
  items: Notification[];
  pagination: NotificationPagination;
}

export interface NotificationQueryParams {
  page?: number;
  limit?: number;
  search?: string;
  status?: NotificationStatus;
  notification_type?: string;
}
