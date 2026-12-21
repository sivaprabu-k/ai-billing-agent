import { useState } from "react";
import {
  Eye,
  EyeOff,
  LockKeyhole,
  Mail,
  User,
} from "lucide-react";
import { useCustomerAuth } from "../../context/CustomerAuthContext";
import { registerCustomer } from "../../services/customerAuthService";

type AuthMode = "login" | "register";

const CustomerLogin = () => {
  const { login } = useCustomerAuth();

  const [mode, setMode] = useState<AuthMode>("login");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [plan, setPlan] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);

  const handleModeChange = (newMode: AuthMode) => {
    setMode(newMode);
    setError("");
    setSuccess("");
    setPassword("");
  };

  const handleSubmit = async (
    event: React.FormEvent<HTMLFormElement>,
  ) => {
    event.preventDefault();

    setError("");
    setSuccess("");
    setLoading(true);

    try {
      if (mode === "register") {
        await registerCustomer({
          name: name.trim(),
          email: email.trim(),
          password,
          plan: plan.trim(),
        });

        setSuccess(
          "Registration successful! Please verify your email before signing in.",
        );

        setName("");
        setPassword("");
        setPlan("");
        setMode("login");
      } else {
        await login({
          email: email.trim(),
          password,
        });

        window.history.pushState({}, "", "/customer/dashboard");
        window.dispatchEvent(new PopStateEvent("popstate"));
      }
    } catch (err: any) {
      setError(
        err.response?.data?.message ||
          "Something went wrong. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  };

  const isRegistering = mode === "register";

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#080611] px-4 py-10 text-white">
      <div className="w-full max-w-md rounded-2xl border border-white/10 bg-[#110D1D] p-8 shadow-2xl">

        {/* Header */}
        <div className="mb-8 text-center">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-xl bg-purple-600/20">
            <LockKeyhole className="text-purple-400" size={26} />
          </div>

          <h1 className="text-2xl font-bold">
            Customer Portal
          </h1>

          <p className="mt-2 text-sm text-gray-400">
            {isRegistering
              ? "Create your account to get started."
              : "Sign in to manage your billing account."}
          </p>
        </div>

        {/* Login / Register Toggle */}
        <div className="mb-6 grid grid-cols-2 rounded-lg bg-[#080611] p-1">
          <button
            type="button"
            onClick={() => handleModeChange("login")}
            className={`rounded-md py-2.5 text-sm font-medium transition ${
              mode === "login"
                ? "bg-purple-600 text-white"
                : "text-gray-400 hover:text-white"
            }`}
          >
            Sign In
          </button>

          <button
            type="button"
            onClick={() => handleModeChange("register")}
            className={`rounded-md py-2.5 text-sm font-medium transition ${
              mode === "register"
                ? "bg-purple-600 text-white"
                : "text-gray-400 hover:text-white"
            }`}
          >
            Register
          </button>
        </div>

        {/* Authentication Form */}
        <form onSubmit={handleSubmit} className="space-y-5">

          {/* Name - Registration only */}
          {isRegistering && (
            <div>
              <label className="mb-2 block text-sm text-gray-300">
                Full name
              </label>

              <div className="flex items-center gap-3 rounded-lg border border-white/10 bg-[#080611] px-3">
                <User size={18} className="text-gray-500" />

                <input
                  type="text"
                  required
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                  placeholder="Enter your full name"
                  className="w-full bg-transparent py-3 text-sm outline-none placeholder:text-gray-600"
                />
              </div>
            </div>
          )}

          {/* Email */}
          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Email address
            </label>

            <div className="flex items-center gap-3 rounded-lg border border-white/10 bg-[#080611] px-3">
              <Mail size={18} className="text-gray-500" />

              <input
                type="email"
                required
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="you@example.com"
                className="w-full bg-transparent py-3 text-sm outline-none placeholder:text-gray-600"
              />
            </div>
          </div>

          {/* Password */}
          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Password
            </label>

            <div className="flex items-center gap-3 rounded-lg border border-white/10 bg-[#080611] px-3">
              <LockKeyhole size={18} className="text-gray-500" />

              <input
                type={showPassword ? "text" : "password"}
                required
                minLength={8}
                maxLength={128}
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder={
                  isRegistering
                    ? "Minimum 8 characters"
                    : "Enter your password"
                }
                className="w-full bg-transparent py-3 text-sm outline-none placeholder:text-gray-600"
              />

              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="text-gray-500 hover:text-white"
              >
                {showPassword ? (
                  <EyeOff size={18} />
                ) : (
                  <Eye size={18} />
                )}
              </button>
            </div>
          </div>

          {/* Plan - Registration only */}
          {isRegistering && (
            <div>
              <label className="mb-2 block text-sm text-gray-300">
                Subscription plan
              </label>

              <input
                type="text"
                required
                value={plan}
                onChange={(event) => setPlan(event.target.value)}
                placeholder="Enter your subscription plan"
                className="w-full rounded-lg border border-white/10 bg-[#080611] px-3 py-3 text-sm text-white outline-none placeholder:text-gray-600 focus:border-purple-500"
              />
            </div>
          )}

          {/* Feedback */}
          {error && (
            <div className="rounded-lg border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm text-red-400">
              {error}
            </div>
          )}

          {success && (
            <div className="rounded-lg border border-green-500/20 bg-green-500/10 px-4 py-3 text-sm text-green-400">
              {success}
            </div>
          )}

          {/* Submit */}
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-purple-600 py-3 text-sm font-semibold transition hover:bg-purple-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loading
              ? isRegistering
                ? "Creating account..."
                : "Signing in..."
              : isRegistering
                ? "Create Account"
                : "Sign In"}
          </button>
        </form>

        {/* Footer */}
        <p className="mt-6 text-center text-sm text-gray-400">
          {isRegistering
            ? "Already have an account? "
            : "Don't have an account? "}

          <button
            type="button"
            onClick={() =>
              handleModeChange(
                isRegistering ? "login" : "register",
              )
            }
            className="font-medium text-purple-400 hover:text-purple-300"
          >
            {isRegistering ? "Sign In" : "Register"}
          </button>
        </p>
      </div>
    </div>
  );
};

export default CustomerLogin;
