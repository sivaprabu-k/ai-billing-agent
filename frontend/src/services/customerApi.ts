import axios, {
  type InternalAxiosRequestConfig,
} from "axios";

const baseURL =
  import.meta.env.VITE_API_BASE_URL ||
  "http://localhost:8000/api/v1";

const customerApi = axios.create({
  baseURL,
  headers: {
    "Content-Type": "application/json",
  },
});

type RetryConfig = InternalAxiosRequestConfig & {
  _retry?: boolean;
};

let refreshPromise: Promise<string> | null = null;

const clearCustomerSession = () => {
  sessionStorage.removeItem("customer_access_token");
  sessionStorage.removeItem("customer_refresh_token");
  sessionStorage.removeItem("customer_auth_user");

  window.dispatchEvent(
    new Event("customer:session-expired"),
  );
};

customerApi.interceptors.request.use(
  (config) => {
    const accessToken = sessionStorage.getItem(
      "customer_access_token",
    );

    if (accessToken) {
      config.headers.Authorization = `Bearer ${accessToken}`;
    }

    return config;
  },
  (error) => Promise.reject(error),
);

customerApi.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest =
      error.config as RetryConfig | undefined;

    if (!originalRequest || error.response?.status !== 401) {
      return Promise.reject(error);
    }

    const requestUrl = originalRequest.url || "";

    if (
      requestUrl.includes("/customers/login") ||
      requestUrl.includes("/customers/refresh") ||
      requestUrl.includes("/customers/logout")
    ) {
      return Promise.reject(error);
    }

    if (originalRequest._retry) {
      return Promise.reject(error);
    }

    const refreshToken = sessionStorage.getItem(
      "customer_refresh_token",
    );

    if (!refreshToken) {
      clearCustomerSession();
      return Promise.reject(error);
    }

    originalRequest._retry = true;

    try {
      if (!refreshPromise) {
        refreshPromise = axios
          .post(
            `${baseURL}/customers/refresh`,
            {
              refresh_token: refreshToken,
            },
            {
              headers: {
                "Content-Type": "application/json",
              },
            },
          )
          .then((response) => {
            const newAccessToken =
              response.data.data.access_token as string;

            sessionStorage.setItem(
              "customer_access_token",
              newAccessToken,
            );

            return newAccessToken;
          })
          .finally(() => {
            refreshPromise = null;
          });
      }

      const newAccessToken = await refreshPromise;

      originalRequest.headers.Authorization =
        `Bearer ${newAccessToken}`;

      return customerApi(originalRequest);
    } catch (refreshError) {
      clearCustomerSession();
      return Promise.reject(refreshError);
    }
  },
);

export default customerApi;
