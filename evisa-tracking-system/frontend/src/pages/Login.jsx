import { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import AuthCard from "../components/AuthCard.jsx";
import ErrorAlert from "../components/ErrorAlert.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { getDashboardPath, getErrorMessage } from "../utils/auth.js";

const DEMO_ACCOUNTS = [
  {
    label: "Traveller Portal",
    email: "traveller@test.com",
    role: "traveller",
    button: "Login as Traveller",
  },
  {
    label: "Admin Console",
    email: "admin@test.com",
    role: "admin",
    button: "Login as Admin",
  },
  {
    label: "Border Officer",
    email: "officer@test.com",
    role: "officer",
    button: "Login as Officer",
  },
];

const DEMO_PASSWORD = "test123";

export default function Login() {
  const { login, isAuthenticated, user } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [demoLoading, setDemoLoading] = useState("");

  if (isAuthenticated) {
    const redirectTo =
      location.state?.from?.pathname || getDashboardPath(user.role);
    return <Navigate to={redirectTo} replace />;
  }

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const completeLogin = async (credentials) => {
    const loggedInUser = await login(credentials);
    const redirectTo =
      location.state?.from?.pathname || getDashboardPath(loggedInUser.role);
    navigate(redirectTo, { replace: true });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setSubmitting(true);

    try {
      await completeLogin(form);
    } catch (err) {
      setError(getErrorMessage(err, "Login failed"));
    } finally {
      setSubmitting(false);
    }
  };

  const handleDemoLogin = async (email, role) => {
    setError("");
    setDemoLoading(role);

    try {
      await completeLogin({ email, password: DEMO_PASSWORD });
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          `Demo login failed for ${role}. Run: python scripts/seed_demo_users.py`,
        ),
      );
    } finally {
      setDemoLoading("");
    }
  };

  return (
    <AuthCard title="Portal Login" subtitle="Sign in to access your authorized workspace.">
      <form onSubmit={handleSubmit} className="space-y-4">
        <ErrorAlert message={error} />

        <div>
          <label htmlFor="email" className="mb-1 block text-sm font-medium text-slate-700">
            Email
          </label>
          <input
            id="email"
            name="email"
            type="email"
            required
            autoComplete="email"
            value={form.email}
            onChange={handleChange}
            className="input-field"
            placeholder="you@example.com"
          />
        </div>

        <div>
          <label htmlFor="password" className="mb-1 block text-sm font-medium text-slate-700">
            Password
          </label>
          <input
            id="password"
            name="password"
            type="password"
            required
            minLength={6}
            autoComplete="current-password"
            value={form.password}
            onChange={handleChange}
            className="input-field"
            placeholder="Enter your password"
          />
        </div>

        <button type="submit" disabled={submitting} className="btn-primary w-full">
          {submitting ? "Signing in..." : "Sign in"}
        </button>
      </form>

      <section className="mt-8 border-t border-slate-200 pt-6">
        <h2 className="text-sm font-semibold text-slate-900">Demo Accounts</h2>
        <p className="mt-1 text-xs text-slate-500">
          Demo credentials are for local project testing only.
        </p>

        <div className="mt-4 space-y-3">
          {DEMO_ACCOUNTS.map((account) => (
            <div
              key={account.email}
              className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3"
            >
              <p className="text-sm font-semibold text-slate-800">{account.label}</p>
              <p className="mt-1 text-xs text-slate-500">Email: {account.email}</p>
              <button
                type="button"
                onClick={() => handleDemoLogin(account.email, account.role)}
                disabled={Boolean(demoLoading)}
                className="btn-secondary mt-3 w-full"
              >
                {demoLoading === account.role ? "Signing in..." : account.button}
              </button>
            </div>
          ))}
        </div>
      </section>

      <p className="mt-4 text-center text-sm text-slate-600">
        No account?{" "}
        <Link to="/register" className="portal-link">
          Register here
        </Link>
      </p>
    </AuthCard>
  );
}
