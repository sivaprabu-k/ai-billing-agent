import api from "./api";
import type { ApiResponse } from "../types/auth";
import type {
  Notification,
  NotificationListResponse,
  NotificationQueryParams,
} from "../types/notification";

export const getNotifications = async (
  params: NotificationQueryParams = {},
): Promise<NotificationListResponse> => {
  const response = await api.get<ApiResponse<NotificationListResponse>>(
    "/notifications/",
    {
      params,
    },
  );

  return response.data.data;
};

export const getNotificationById = async (
  notificationId: number,
): Promise<Notification> => {
  const response = await api.get<ApiResponse<Notification>>(
    `/notifications/${notificationId}`,
  );

  return response.data.data;
};

export const retryNotification = async (
  notificationId: number,
): Promise<Notification> => {
  const response = await api.post<ApiResponse<Notification>>(
    `/notifications/${notificationId}/retry`,
  );

  return response.data.data;
};
