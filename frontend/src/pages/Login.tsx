import { useState, type FormEvent } from "react";
import { useAuth } from "../context/AuthContext";

function Login() {
  const { login } = useAuth();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    try {
      setError("");
      setIsLoading(true);

      await login({ email, password });
    } catch (error: unknown) {
      console.error("Login failed:", error);

      if (
        typeof error === "object" &&
        error !== null &&
        "response" in error
      ) {
        const apiError = error as {
          response?: {
            data?: {
              detail?: string;
              message?: string;
            };
          };
        };

        setError(
          apiError.response?.data?.detail ||
            apiError.response?.data?.message ||
            "Invalid email or password.",
        );
      } else {
        setError("Unable to connect to the server. Please try again.");
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#080611] px-4 py-10">
      <div className="w-full max-w-md rounded-2xl border border-white/10 bg-[#110D1D] p-8 shadow-2xl">
        <div className="mb-8 text-center">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-xl bg-purple-600/20 text-2xl font-bold text-purple-400">
            AI
          </div>

          <h1 className="text-2xl font-bold text-white">
            Welcome Back
          </h1>

          <p className="mt-2 text-sm text-gray-400">
            Sign in to your billing dashboard
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label
              htmlFor="email"
              className="mb-2 block text-sm font-medium text-gray-300"
            >
              Email Address
            </label>

            <input
              id="email"
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="Enter your email"
              autoComplete="username"
              required
              className="w-full rounded-lg border border-white/10 bg-[#080611] px-4 py-3 text-sm text-white outline-none transition placeholder:text-gray-500 focus:border-purple-500"
            />
          </div>

          <div>
            <label
              htmlFor="password"
              className="mb-2 block text-sm font-medium text-gray-300"
            >
              Password
            </label>

            <input
              id="password"
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              placeholder="Enter your password"
              autoComplete="current-password"
              required
              className="w-full rounded-lg border border-white/10 bg-[#080611] px-4 py-3 text-sm text-white outline-none transition placeholder:text-gray-500 focus:border-purple-500"
            />
          </div>

          {error && (
            <div className="rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-400">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={isLoading}
            className="w-full rounded-lg bg-purple-600 px-4 py-3 text-sm font-semibold text-white transition hover:bg-purple-500 disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isLoading ? "Signing in..." : "Sign In"}
          </button>
        </form>

        
        <div className="mt-8 border-t border-white/10 pt-6 text-center">
          <p className="text-xs text-gray-500">
            AI Billing & Dispute Resolution System
          </p>

          <p className="mt-4 text-sm text-gray-400">
            Are you a customer?
          </p>

          <button
            type="button"
            onClick={() => {
              window.history.pushState({}, "", "/customer/login");
              window.dispatchEvent(new PopStateEvent("popstate"));
            }}
            className="mt-2 text-sm font-semibold text-purple-400 transition hover:text-purple-300"
          >
            Access Customer Portal →
          </button>
        </div>

      </div>
    </div>
  );
}

export default Login;
