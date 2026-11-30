import api from "./api";

import type {
  Invoice,
  InvoiceCreate,
  InvoiceListResponse,
  InvoiceUpdate,
} from "../types/invoice";

import type {
  InvoiceItemCreate,
  InvoiceItemUpdate,
} from "../types/invoiceItem";

import type { ApiResponse } from "../types/auth";

interface InvoiceQueryParams {
  page?: number;
  limit?: number;
  search?: string;
  status?: string;
}

export const getInvoices = async (
  params: InvoiceQueryParams,
): Promise<InvoiceListResponse> => {
  const response = await api.get<ApiResponse<InvoiceListResponse>>(
    "/invoices/",
    { params },
  );

  return response.data.data;
};

export const getInvoiceById = async (
  invoiceId: number,
): Promise<Invoice> => {
  const response = await api.get<ApiResponse<Invoice>>(
    `/invoices/${invoiceId}`,
  );

  return response.data.data;
};

export const createInvoice = async (
  invoiceData: InvoiceCreate,
): Promise<Invoice> => {
  const response = await api.post<ApiResponse<Invoice>>(
    "/invoices/",
    invoiceData,
  );

  return response.data.data;
};

export const updateInvoice = async (
  invoiceId: number,
  invoiceData: InvoiceUpdate,
): Promise<Invoice> => {
  const response = await api.patch<ApiResponse<Invoice>>(
    `/invoices/${invoiceId}`,
    invoiceData,
  );

  return response.data.data;
};

export const updateInvoiceItem = async (
  invoiceId: number,
  itemId: number,
  itemData: InvoiceItemUpdate,
): Promise<Invoice> => {
  const response = await api.patch<ApiResponse<Invoice>>(
    `/invoices/${invoiceId}/items/${itemId}`,
    itemData,
  );

  return response.data.data;
};

export const addInvoiceItem = async (
  invoiceId: number,
  itemData: InvoiceItemCreate,
): Promise<Invoice> => {
  const response = await api.post<ApiResponse<Invoice>>(
    `/invoices/${invoiceId}/items`,
    itemData,
  );

  return response.data.data;
};

export const deleteInvoiceItem = async (
  invoiceId: number,
  itemId: number,
): Promise<Invoice> => {
  const response = await api.delete<ApiResponse<Invoice>>(
    `/invoices/${invoiceId}/items/${itemId}`,
  );

  return response.data.data;
};

export const deleteInvoice = async (
  invoiceId: number,
): Promise<string> => {
  const response = await api.delete<ApiResponse<{ invoice_id: number }>>(
    `/invoices/${invoiceId}`,
  );

  return response.data.message;
};

export const issueInvoice = async (
  invoiceId: number,
): Promise<Invoice> => {
  const response = await api.post<ApiResponse<Invoice>>(
    `/invoices/${invoiceId}/issue`,
  );

  return response.data.data;
};
