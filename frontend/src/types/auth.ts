export interface Role {
  id: number;
  name: string;
  description: string | null;
}

export interface AuthUser {
  id: number;
  name: string;
  email: string;
  role_id: number;
  role: Role;
  is_active: boolean;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  user: AuthUser;
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
}

export interface RefreshTokenResponse {
  access_token: string;
  token_type: "bearer";
}

export interface ApiResponse<T> {
  status: boolean;
  data: T;
  status_code: number;
  message: string;
}
