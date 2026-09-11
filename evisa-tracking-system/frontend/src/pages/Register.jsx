import { useState } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import AuthCard from "../components/AuthCard.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { getDashboardPath } from "../utils/auth.js";

function getRegisterErrorMessage(error) {
  let message = error?.response?.data?.detail || error?.response?.data?.message;

  if (Array.isArray(message)) {
    message = message.map((item) => item.msg || JSON.stringify(item)).join(", ");
  }

  if (!message) {
    if (!error?.response && error?.message === "Network Error") {
      message =
        "Cannot reach backend API. Start FastAPI on port 8000 and verify VITE_API_BASE_URL in frontend/.env";
    } else {
      message = error?.message || "Registration failed";
    }
  }

  if (error?.authStep === "auto-login") {
    message = `Account created, but automatic login failed: ${message}`;
  }

  return message;
}

export default function Register() {
  const { register, isAuthenticated, user } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    passport_number: "",
    nationality: "",
  });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  if (isAuthenticated) {
    return <Navigate to={getDashboardPath(user.role)} replace />;
  }

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setSubmitting(true);

    if (!form.passport_number.trim() || !form.nationality.trim()) {
      setError("Passport number and nationality are required.");
      setSubmitting(false);
      return;
    }

    // Public registration is traveller-only — do not send role.
    const payload = {
      name: form.name.trim(),
      email: form.email.trim().toLowerCase(),
      password: form.password,
      passport_number: form.passport_number.trim(),
      nationality: form.nationality.trim(),
    };

    try {
      const loggedInUser = await register(payload);
      navigate(getDashboardPath(loggedInUser.role), { replace: true });
    } catch (err) {
      setError(getRegisterErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AuthCard
      title="Create account"
      subtitle="Register as a traveller to apply for a digital visa."
    >
      <form onSubmit={handleSubmit} className="space-y-4">
        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
            {error}
          </div>
        )}

        <div>
          <label htmlFor="name" className="mb-1 block text-sm font-medium text-slate-700">
            Full name
          </label>
          <input
            id="name"
            name="name"
            type="text"
            required
            minLength={2}
            value={form.name}
            onChange={handleChange}
            className="input-field"
          />
        </div>

        <div>
          <label htmlFor="email" className="mb-1 block text-sm font-medium text-slate-700">
            Email
          </label>
          <input
            id="email"
            name="email"
            type="email"
            required
            value={form.email}
            onChange={handleChange}
            className="input-field"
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
            value={form.password}
            onChange={handleChange}
            className="input-field"
            placeholder="At least 6 characters"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label
              htmlFor="passport_number"
              className="mb-1 block text-sm font-medium text-slate-700"
            >
              Passport number *
            </label>
            <input
              id="passport_number"
              name="passport_number"
              type="text"
              required
              value={form.passport_number}
              onChange={handleChange}
              className="input-field"
            />
          </div>
          <div>
            <label
              htmlFor="nationality"
              className="mb-1 block text-sm font-medium text-slate-700"
            >
              Nationality *
            </label>
            <input
              id="nationality"
              name="nationality"
              type="text"
              required
              value={form.nationality}
              onChange={handleChange}
              className="input-field"
            />
          </div>
        </div>

        <button type="submit" disabled={submitting} className="btn-primary w-full">
          {submitting ? "Creating account..." : "Create account"}
        </button>
      </form>

      <p className="mt-4 text-center text-sm text-slate-600">
        Already have an account?{" "}
        <Link to="/login" className="font-medium text-sky-700 hover:underline">
          Sign in
        </Link>
      </p>
    </AuthCard>
  );
}
