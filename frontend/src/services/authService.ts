import api from "./api";
import type {
  ApiResponse,
  LoginRequest,
  LoginResponse,
  RefreshTokenResponse,
} from "../types/auth";

export const loginUser = async (
  credentials: LoginRequest,
): Promise<LoginResponse> => {
  const response = await api.post<ApiResponse<LoginResponse>>(
    "/auth/login",
    credentials,
  );

  return response.data.data;
};

export const refreshAccessToken = async (
  refreshToken: string,
): Promise<RefreshTokenResponse> => {
  const response = await api.post<ApiResponse<RefreshTokenResponse>>(
    "/auth/refresh",
    {
      refresh_token: refreshToken,
    },
  );

  return response.data.data;
};

export const logoutUser = async (): Promise<string> => {
  const response = await api.post<ApiResponse<Record<string, never>>>(
    "/auth/logout",
  );

  return response.data.message;
};
