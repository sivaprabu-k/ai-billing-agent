import customerApi from "./customerApi";
import type { ApiResponse } from "../types/auth";
import type {
  CustomerLoginRequest,
  CustomerLoginResponse,
  CustomerRegisterRequest,
  CustomerRefreshResponse,
  CustomerVerificationResponse,
} from "../types/customerAuth";
import type { Customer } from "../types/customer";

export const registerCustomer = async (
  customerData: CustomerRegisterRequest,
): Promise<Customer> => {
  const response = await customerApi.post<
    ApiResponse<Customer>
  >("/customers/register", customerData);

  return response.data.data;
};

export const verifyCustomerEmail = async (
  token: string,
): Promise<CustomerVerificationResponse> => {
  const response = await customerApi.get<
    ApiResponse<CustomerVerificationResponse>
  >("/customers/verify-email", {
    params: { token },
  });

  return response.data.data;
};

export const loginCustomer = async (
  credentials: CustomerLoginRequest,
): Promise<CustomerLoginResponse> => {
  const response = await customerApi.post<
    ApiResponse<CustomerLoginResponse>
  >("/customers/login", credentials);

  return response.data.data;
};

export const refreshCustomerAccessToken = async (
  refreshToken: string,
): Promise<CustomerRefreshResponse> => {
  const response = await customerApi.post<
    ApiResponse<CustomerRefreshResponse>
  >("/customers/refresh", {
    refresh_token: refreshToken,
  });

  return response.data.data;
};

export const logoutCustomer = async (): Promise<void> => {
  await customerApi.post("/customers/logout");
};
