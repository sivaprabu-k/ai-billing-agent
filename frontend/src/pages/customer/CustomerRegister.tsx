
import { useState } from "react";
import { ArrowLeft, Eye, EyeOff, LockKeyhole, Mail, User } from "lucide-react";
import { registerCustomer } from "../../services/customerAuthService";

const CustomerRegister = () => {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [plan, setPlan] = useState("Basic");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError("");
    setSuccess("");
    setLoading(true);

    try {
      await registerCustomer({
        name: name.trim(),
        email: email.trim(),
        password,
        plan,
      });

      setSuccess(
        "Registration successful! Please check your email to verify your account before logging in.",
      );

      setName("");
      setEmail("");
      setPassword("");
      setPlan("Basic");
    } catch (err: any) {
      setError(
        err.response?.data?.message ||
          "Unable to create your account. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#080611] px-4 py-10 text-white">
      <div className="w-full max-w-md rounded-2xl border border-white/10 bg-[#110D1D] p-8 shadow-2xl">
        <button
          type="button"
          onClick={() => {
            window.history.pushState({}, "", "/customer/login");
            window.dispatchEvent(new PopStateEvent("popstate"));
          }}
          className="mb-6 flex items-center gap-2 text-sm text-gray-400 transition hover:text-purple-400"
        >
          <ArrowLeft size={16} />
          Back to login
        </button>

        <div className="mb-8 text-center">
          <h1 className="text-2xl font-bold">Create Account</h1>
          <p className="mt-2 text-sm text-gray-400">
            Register to access your customer billing portal.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Full name
            </label>

            <div className="flex items-center gap-3 rounded-lg border border-white/10 bg-[#080611] px-3">
              <User size={18} className="text-gray-500" />
              <input
                type="text"
                required
                minLength={2}
                value={name}
                onChange={(event) => setName(event.target.value)}
                placeholder="Enter your full name"
                className="w-full bg-transparent py-3 text-sm outline-none placeholder:text-gray-600"
              />
            </div>
          </div>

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
                placeholder="Minimum 8 characters"
                className="w-full bg-transparent py-3 text-sm outline-none placeholder:text-gray-600"
              />

              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="text-gray-500 hover:text-white"
              >
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>
          </div>

          <div>
            <label className="mb-2 block text-sm text-gray-300">
              Subscription plan
            </label>

            <select
              required
              value={plan}
              onChange={(event) => setPlan(event.target.value)}
              className="w-full rounded-lg border border-white/10 bg-[#080611] px-3 py-3 text-sm text-white outline-none focus:border-purple-500"
            >
              <option value="Basic">Basic</option>
              <option value="Standard">Standard</option>
              <option value="Premium">Premium</option>
            </select>
          </div>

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

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-purple-600 py-3 text-sm font-semibold transition hover:bg-purple-500 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loading ? "Creating account..." : "Create Account"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-gray-400">
          Already have an account?{" "}
          <button
            type="button"
            onClick={() => {
              window.history.pushState({}, "", "/customer/login");
              window.dispatchEvent(new PopStateEvent("popstate"));
            }}
            className="font-medium text-purple-400 hover:text-purple-300"
          >
            Sign in
          </button>
        </p>
      </div>
    </div>
  );
};

export default CustomerRegister;
