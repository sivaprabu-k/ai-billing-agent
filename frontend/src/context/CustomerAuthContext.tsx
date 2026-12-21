
import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from "react";

import {
  loginCustomer,
  logoutCustomer,
} from "../services/customerAuthService";

import type {
  CustomerLoginRequest,
  CustomerLoginUser,
} from "../types/customerAuth";

interface CustomerAuthContextType {
  customer: CustomerLoginUser | null;
  isAuthenticated: boolean;
  login: (credentials: CustomerLoginRequest) => Promise<void>;
  logout: () => Promise<void>;
}

const CustomerAuthContext = createContext<
  CustomerAuthContextType | undefined
>(undefined);

interface CustomerAuthProviderProps {
  children: ReactNode;
}

export function CustomerAuthProvider({
  children,
}: CustomerAuthProviderProps) {
  const [customer, setCustomer] =
    useState<CustomerLoginUser | null>(() => {
      const storedCustomer = sessionStorage.getItem(
        "customer_auth_user",
      );

      if (!storedCustomer) return null;

      try {
        return JSON.parse(storedCustomer) as CustomerLoginUser;
      } catch {
        sessionStorage.removeItem("customer_auth_user");
        sessionStorage.removeItem("customer_access_token");
        sessionStorage.removeItem("customer_refresh_token");

        return null;
      }
    });

  useEffect(() => {
    const handleSessionExpired = () => {
      setCustomer(null);
    };

    window.addEventListener(
      "customer:session-expired",
      handleSessionExpired,
    );

    return () => {
      window.removeEventListener(
        "customer:session-expired",
        handleSessionExpired,
      );
    };
  }, []);

  const login = async (
    credentials: CustomerLoginRequest,
  ) => {
    const response = await loginCustomer(credentials);

    sessionStorage.setItem(
      "customer_access_token",
      response.access_token,
    );

    sessionStorage.setItem(
      "customer_refresh_token",
      response.refresh_token,
    );

    sessionStorage.setItem(
      "customer_auth_user",
      JSON.stringify(response.customer),
    );

    setCustomer(response.customer);
  };

  const logout = async () => {
    try {
      await logoutCustomer();
    } catch (error) {
      console.error(
        "Customer logout API request failed:",
        error,
      );
    } finally {
      sessionStorage.removeItem("customer_access_token");
      sessionStorage.removeItem("customer_refresh_token");
      sessionStorage.removeItem("customer_auth_user");

      setCustomer(null);
    }
  };

  return (
    <CustomerAuthContext.Provider
      value={{
        customer,
        isAuthenticated: customer !== null,
        login,
        logout,
      }}
    >
      {children}
    </CustomerAuthContext.Provider>
  );
}

export function useCustomerAuth() {
  const context = useContext(CustomerAuthContext);

  if (!context) {
    throw new Error(
      "useCustomerAuth must be used within a CustomerAuthProvider",
    );
  }

  return context;
}
