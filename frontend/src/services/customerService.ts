import api from "./api";
import type {
  Customer,
  CustomerCreate,
  CustomerUpdate,
  CustomerListResponse,
} from "../types/customer";

interface ApiResponse<T> {
  status: boolean;
  data: T;
  status_code: number;
  message: string;
}

interface CustomerListParams {
  page?: number;
  limit?: number;
  search?: string;
  status?: "Active" | "Inactive";
}

export const getCustomers = async (
  params: CustomerListParams = {}
): Promise<CustomerListResponse> => {
  const response = await api.get<ApiResponse<CustomerListResponse>>(
    "/customers/",
    { params }
  );

  return response.data.data;
};

export const getCustomerById = async (
  customerId: number
): Promise<Customer> => {
  const response = await api.get<ApiResponse<Customer>>(
    `/customers/${customerId}`
  );

  return response.data.data;
};

export const createCustomer = async (
  customerData: CustomerCreate
): Promise<Customer> => {
  const response = await api.post<ApiResponse<Customer>>(
    "/customers/",
    customerData
  );

  return response.data.data;
};

export const updateCustomer = async (
  customerId: number,
  customerData: CustomerUpdate
): Promise<Customer> => {
  const response = await api.patch<ApiResponse<Customer>>(
    `/customers/${customerId}`,
    customerData
  );

  return response.data.data;
};

export const deactivateCustomer = async (
  customerId: number
): Promise<string> => {
  const response = await api.delete<ApiResponse<Record<string, never>>>(
    `/customers/${customerId}`
  );

  return response.data.message;
};
