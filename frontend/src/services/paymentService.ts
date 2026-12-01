import api from "./api";
import type { ApiResponse } from "../types/auth";
import type {
  Payment,
  PaymentCreate,
  PaymentListResponse,
  PaymentSummary,
} from "../types/payment";

interface PaymentQueryParams {
  page?: number;
  limit?: number;
  search?: string;
  status?: string;
  invoice_id?: number;
}

export const getPayments = async (
  params: PaymentQueryParams
): Promise<PaymentListResponse> => {
  const response = await api.get<ApiResponse<PaymentListResponse>>(
    "/payments/",
    { params }
  );

  return response.data.data;
};

export const getPaymentById = async (
  paymentId: number
): Promise<Payment> => {
  const response = await api.get<ApiResponse<Payment>>(
    `/payments/${paymentId}`
  );

  return response.data.data;
};

export const createPayment = async (
  paymentData: PaymentCreate
): Promise<Payment> => {
  const response = await api.post<ApiResponse<Payment>>(
    "/payments/",
    paymentData
  );

  return response.data.data;
};

export const getInvoicePayments = async (
  invoiceId: number,
  params: Omit<PaymentQueryParams, "invoice_id"> = {}
): Promise<PaymentListResponse> => {
  const response = await api.get<ApiResponse<PaymentListResponse>>(
    `/payments/invoice/${invoiceId}`,
    { params }
  );

  return response.data.data;
};

export const getInvoicePaymentSummary = async (
  invoiceId: number
): Promise<PaymentSummary> => {
  const response = await api.get<ApiResponse<PaymentSummary>>(
    `/payments/invoice/${invoiceId}/summary`
  );

  return response.data.data;
};
