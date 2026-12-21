export interface CustomerRegisterRequest {
  name: string;
  email: string;
  password: string;
  plan: string;
}

export interface CustomerLoginRequest {
  email: string;
  password: string;
}

export interface CustomerLoginUser {
  id: number;
  customer_code: string;
  name: string;
  email: string;
  plan: string;
}

export interface CustomerLoginResponse {
  customer: CustomerLoginUser;
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
}

export interface CustomerRefreshResponse {
  access_token: string;
  token_type: "bearer";
}

export interface CustomerVerificationResponse {
  customer_id: number;
  customer_code: string;
  email: string;
  is_email_verified: boolean;
}
