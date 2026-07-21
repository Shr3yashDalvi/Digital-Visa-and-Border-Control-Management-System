import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchTravellerDashboard } from "../api/visa.js";
import Card from "../components/Card.jsx";
import DaysLeftDisplay from "../components/DaysLeftDisplay.jsx";
import EmptyState from "../components/EmptyState.jsx";
import ErrorAlert from "../components/ErrorAlert.jsx";
import LoadingSpinner from "../components/LoadingSpinner.jsx";
import StatCard from "../components/StatCard.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import TravellerLayout from "../components/TravellerLayout.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { getErrorMessage } from "../utils/auth.js";
import { formatDate, formatDateTime, formatLabel, getBackendFileUrl } from "../utils/format.js";

export default function TravellerDashboard() {
  const { user } = useAuth();
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [noApplication, setNoApplication] = useState(false);

  const loadDashboard = async () => {
    setLoading(true);
    setError("");
    setNoApplication(false);

    try {
      const data = await fetchTravellerDashboard();
      setDashboard(data);
    } catch (err) {
      if (err?.response?.status === 404) {
        setNoApplication(true);
        setDashboard(null);
      } else {
        setError(getErrorMessage(err, "Failed to load dashboard"));
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  if (loading) {
    return (
      <TravellerLayout>
        <LoadingSpinner label="Loading your visa dashboard..." />
      </TravellerLayout>
    );
  }

  if (noApplication) {
    return (
      <TravellerLayout title={`Welcome, ${user?.name}`} subtitle="Start your digital visa journey">
        <EmptyState
          title="No visa application yet"
          description="Submit your travel details to begin the application process."
          action={
            <Link to="/traveller/apply" className="btn-primary inline-flex">
              Apply for visa
            </Link>
          }
          icon="📝"
        />
      </TravellerLayout>
    );
  }

  const qrUrl = getBackendFileUrl(dashboard?.qr_code_url);
  const stay = dashboard?.stay_calculator;

  return (
    <TravellerLayout
      title={`Welcome, ${user?.name}`}
      subtitle="Your visa status, documents, and travel summary"
    >
      <div className="space-y-6">
        <ErrorAlert message={error} onRetry={loadDashboard} />

        <div className="grid gap-4 lg:grid-cols-3">
          <Card className="lg:col-span-2">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm text-slate-500">Visa status</p>
                <div className="mt-2">
                  <StatusBadge status={dashboard.visa_status} />
                </div>
              </div>
              <div className="text-right">
                <p className="text-sm text-slate-500">Destination</p>
                <p className="mt-1 text-xl font-bold text-slate-900">{dashboard.country}</p>
              </div>
            </div>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <StatCard label="Visa type" value={dashboard.visa_type} />
              <StatCard
                label="Visa code"
                value={dashboard.visa_code || "Not issued"}
                valueClass={dashboard.visa_code ? "font-mono" : "text-base text-slate-500"}
              />
            </div>
          </Card>

          <DaysLeftDisplay
            daysLeft={dashboard.days_left}
            expiryDate={formatDate(dashboard.expiry_date)}
          />
        </div>

        <div className="grid gap-4 lg:grid-cols-3">
          <Card className="lg:col-span-2">
            <h2 className="text-lg font-semibold text-slate-900">Application details</h2>
            <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
              <div>
                <dt className="text-slate-500">Visa type</dt>
                <dd className="font-medium text-slate-900">{dashboard.visa_type}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Issue date</dt>
                <dd className="font-medium text-slate-900">{formatDate(dashboard.issue_date)}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Expiry date</dt>
                <dd className="font-medium text-slate-900">{formatDate(dashboard.expiry_date)}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Application ID</dt>
                <dd className="font-medium text-slate-900">#{dashboard.application_id}</dd>
              </div>
            </dl>
          </Card>

          {qrUrl && (
            <Card>
              <h2 className="text-lg font-semibold text-slate-900">QR code</h2>
              <p className="mt-1 text-sm text-slate-600">Present at airport verification</p>
              <img
                src={qrUrl}
                alt={`QR code for visa ${dashboard.visa_code}`}
                className="mx-auto mt-4 h-40 w-40 rounded-lg border border-slate-200"
              />
              <p className="mt-3 text-center text-sm font-mono text-slate-700">
                {dashboard.visa_code}
              </p>
            </Card>
          )}
        </div>

        {stay && (
          <Card>
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h2 className="text-lg font-semibold text-slate-900">90/180 day stay calculator</h2>
              <StatusBadge status={stay.status} />
            </div>
            <div className="mt-4 grid gap-4 sm:grid-cols-3">
              <StatCard label="Days used (180d)" value={stay.days_used_in_last_180} />
              <StatCard label="Days remaining" value={stay.days_remaining} />
              <StatCard
                label="Current stay"
                value={<StatusBadge status={stay.current_stay_status} />}
              />
            </div>
          </Card>
        )}

        <div className="grid gap-4 lg:grid-cols-2">
          <Card>
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-900">Documents</h2>
              <Link to="/traveller/documents" className="text-sm font-medium text-sky-700 hover:underline">
                Manage
              </Link>
            </div>
            {dashboard.documents?.length ? (
              <ul className="mt-4 space-y-3">
                {dashboard.documents.map((doc) => (
                  <li
                    key={doc.id}
                    className="flex items-center justify-between rounded-lg border border-slate-100 px-3 py-2"
                  >
                    <span className="text-sm capitalize text-slate-700">
                      {formatLabel(doc.document_type)}
                    </span>
                    <StatusBadge status={doc.status} />
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-4 text-sm text-slate-500">No documents uploaded yet.</p>
            )}
          </Card>

          <Card>
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-900">Notifications</h2>
              <Link
                to="/traveller/notifications"
                className="text-sm font-medium text-sky-700 hover:underline"
              >
                View all
              </Link>
            </div>
            {dashboard.notifications?.length ? (
              <ul className="mt-4 space-y-3">
                {dashboard.notifications.slice(0, 5).map((note) => (
                  <li
                    key={note.id}
                    className={`rounded-lg border px-3 py-2 text-sm ${
                      note.is_read
                        ? "border-slate-100 text-slate-600"
                        : "border-sky-100 bg-sky-50 text-slate-800"
                    }`}
                  >
                    {note.message}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="mt-4 text-sm text-slate-500">No notifications yet.</p>
            )}
          </Card>
        </div>

        {dashboard.latest_entry_exit && (
          <Card>
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-900">Latest border crossing</h2>
              <Link to="/traveller/history" className="text-sm font-medium text-sky-700 hover:underline">
                Full history
              </Link>
            </div>
            <div className="mt-4 flex flex-wrap items-center gap-3 text-sm">
              <StatusBadge status={dashboard.latest_entry_exit.type} />
              <span className="text-slate-700">
                {dashboard.latest_entry_exit.airport}, {dashboard.latest_entry_exit.country}
              </span>
              <span className="text-slate-500">
                {formatDateTime(dashboard.latest_entry_exit.recorded_at)}
              </span>
            </div>
          </Card>
        )}
      </div>
    </TravellerLayout>
  );
}
