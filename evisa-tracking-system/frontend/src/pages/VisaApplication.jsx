import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { fetchMyApplication, submitVisaApplication } from "../api/visa.js";
import ErrorAlert from "../components/ErrorAlert.jsx";
import LoadingSpinner from "../components/LoadingSpinner.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import TravellerLayout from "../components/TravellerLayout.jsx";
import { getErrorMessage } from "../utils/auth.js";
import { formatDate } from "../utils/format.js";

const VISA_TYPE_OPTIONS = [
  "Schengen Tourist",
  "Schengen Business",
  "Student Visa",
  "Work Visa",
  "Family Visit Visa",
  "Transit Visa",
  "Medical Visa",
  "Conference / Event Visa",
];

const initialForm = {
  country: "",
  visa_type: "",
  travel_purpose: "",
  travel_start_date: "",
  travel_end_date: "",
};

export default function VisaApplication() {
  const navigate = useNavigate();
  const [form, setForm] = useState(initialForm);
  const [existing, setExisting] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    const loadApplication = async () => {
      setLoading(true);
      try {
        const data = await fetchMyApplication();
        setExisting(data);
      } catch (err) {
        if (err?.response?.status !== 404) {
          setError(getErrorMessage(err, "Failed to check existing application"));
        }
      } finally {
        setLoading(false);
      }
    };

    loadApplication();
  }, []);

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setSuccess("");

    if (!form.country.trim()) {
      setError("Please enter destination country.");
      return;
    }

    if (!form.visa_type) {
      setError("Please select a visa type.");
      return;
    }

    setSubmitting(true);

    try {
      await submitVisaApplication({
        country: form.country.trim(),
        visa_type: form.visa_type,
        travel_purpose: form.travel_purpose,
        travel_start_date: form.travel_start_date,
        travel_end_date: form.travel_end_date,
      });
      setSuccess("Visa application submitted successfully.");
      navigate("/traveller/dashboard");
    } catch (err) {
      setError(getErrorMessage(err, "Failed to submit application"));
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <TravellerLayout>
        <LoadingSpinner label="Checking application status..." />
      </TravellerLayout>
    );
  }

  if (existing) {
    return (
      <TravellerLayout
        title="Visa application"
        subtitle="You already have an active application"
      >
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="flex flex-wrap items-center gap-3">
            <h2 className="text-lg font-semibold text-slate-900">{existing.country}</h2>
            <StatusBadge status={existing.application_status} />
          </div>
          <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
            <div>
              <dt className="text-slate-500">Visa type</dt>
              <dd className="font-medium">{existing.visa_type}</dd>
            </div>
            <div>
              <dt className="text-slate-500">Travel dates</dt>
              <dd className="font-medium">
                {formatDate(existing.travel_start_date)} → {formatDate(existing.travel_end_date)}
              </dd>
            </div>
            <div className="sm:col-span-2">
              <dt className="text-slate-500">Purpose</dt>
              <dd className="font-medium">{existing.travel_purpose}</dd>
            </div>
          </dl>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link
              to="/traveller/dashboard"
              className="rounded-lg bg-slate-800 px-4 py-2 text-sm font-semibold text-white hover:bg-slate-700"
            >
              Go to dashboard
            </Link>
            <Link
              to="/traveller/documents"
              className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
            >
              Upload documents
            </Link>
          </div>
        </div>
      </TravellerLayout>
    );
  }

  return (
    <TravellerLayout
      title="Apply for visa"
      subtitle="Submit your travel authorization request"
    >
      <form
        onSubmit={handleSubmit}
        className="max-w-2xl space-y-4 rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <ErrorAlert message={error} />
        {success && (
          <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
            {success}
          </div>
        )}

        <div>
          <label htmlFor="country" className="mb-1 block text-sm font-medium text-slate-700">
            Destination country
          </label>
          <input
            id="country"
            name="country"
            type="text"
            required
            minLength={2}
            value={form.country}
            onChange={handleChange}
            className="input-field"
            placeholder="Enter destination country"
          />
        </div>

        <div>
          <label htmlFor="visa_type" className="mb-1 block text-sm font-medium text-slate-700">
            Visa type
          </label>
          <select
            id="visa_type"
            name="visa_type"
            required
            value={form.visa_type}
            onChange={handleChange}
            className="input-field"
          >
            <option value="">Select visa type</option>
            {VISA_TYPE_OPTIONS.map((visaType) => (
              <option key={visaType} value={visaType}>
                {visaType}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label htmlFor="travel_purpose" className="mb-1 block text-sm font-medium text-slate-700">
            Travel purpose
          </label>
          <textarea
            id="travel_purpose"
            name="travel_purpose"
            required
            minLength={5}
            rows={4}
            value={form.travel_purpose}
            onChange={handleChange}
            className="input-field"
            placeholder="Tourism and sightseeing"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="travel_start_date" className="mb-1 block text-sm font-medium text-slate-700">
              Travel start date
            </label>
            <input
              id="travel_start_date"
              name="travel_start_date"
              type="date"
              required
              value={form.travel_start_date}
              onChange={handleChange}
              className="input-field"
            />
          </div>
          <div>
            <label htmlFor="travel_end_date" className="mb-1 block text-sm font-medium text-slate-700">
              Travel end date
            </label>
            <input
              id="travel_end_date"
              name="travel_end_date"
              type="date"
              required
              value={form.travel_end_date}
              onChange={handleChange}
              className="input-field"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={submitting}
          className="rounded-lg bg-slate-800 px-4 py-2.5 text-sm font-semibold text-white hover:bg-slate-700 disabled:opacity-60"
        >
          {submitting ? "Submitting..." : "Submit application"}
        </button>
      </form>
    </TravellerLayout>
  );
}
