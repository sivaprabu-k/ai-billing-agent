import api from "./api";
import type { ApiResponse } from "../types/auth";
import type {
  Refund,
  RefundCreate,
  RefundListResponse,
  RefundStatusUpdate,
  RefundQueryParams,
} from "../types/refund";

export const getRefunds = async (
  params: RefundQueryParams,
): Promise<RefundListResponse> => {
  const response = await api.get<ApiResponse<RefundListResponse>>(
    "/refunds/",
    { params },
  );

  return response.data.data;
};

export const getRefundById = async (
  refundId: number,
): Promise<Refund> => {
  const response = await api.get<ApiResponse<Refund>>(
    `/refunds/${refundId}`,
  );

  return response.data.data;
};

export const createRefund = async (
  refundData: RefundCreate,
): Promise<Refund> => {
  const response = await api.post<ApiResponse<Refund>>(
    "/refunds/",
    refundData,
  );

  return response.data.data;
};

export const getPaymentRefunds = async (
  paymentId: number,
  params: Omit<RefundQueryParams, "payment_id"> = {},
): Promise<RefundListResponse> => {
  const response = await api.get<ApiResponse<RefundListResponse>>(
    `/refunds/payment/${paymentId}`,
    { params },
  );

  return response.data.data;
};

export const updateRefundStatus = async (
  refundId: number,
  statusData: RefundStatusUpdate,
): Promise<Refund> => {
  const response = await api.patch<ApiResponse<Refund>>(
    `/refunds/${refundId}/status`,
    statusData,
  );

  return response.data.data;
};
