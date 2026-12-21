import customerApi from "./customerApi";
import type { ApiResponse } from "../types/auth";
import type {
  CustomerDashboardResponse,
} from "../types/customerDashboard";

export const getCustomerDashboard = async (): Promise<CustomerDashboardResponse> => {
  const response = await customerApi.get<
    ApiResponse<CustomerDashboardResponse>
  >("/customers/dashboard");

  return response.data.data;
};
