import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { fetchAllApplications } from "../api/admin.js";
import AdminLayout from "../components/AdminLayout.jsx";
import ErrorAlert from "../components/ErrorAlert.jsx";
import LoadingSpinner from "../components/LoadingSpinner.jsx";
import StatCard from "../components/StatCard.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { getErrorMessage } from "../utils/auth.js";
import { formatDateTime } from "../utils/format.js";

export default function AdminDashboard() {
  const { user } = useAuth();
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadApplications = async () => {
    setLoading(true);
    setError("");

    try {
      const data = await fetchAllApplications();
      setApplications(data);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load applications"));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadApplications();
  }, []);

  const stats = useMemo(() => {
    const pending = applications.filter((app) =>
      ["SUBMITTED", "DOCUMENTS_PENDING", "UNDER_REVIEW"].includes(app.application_status),
    ).length;
    const approved = applications.filter((app) =>
      ["APPROVED", "ACTIVE"].includes(app.application_status),
    ).length;
    const rejected = applications.filter((app) => app.application_status === "REJECTED").length;

    return { total: applications.length, pending, approved, rejected };
  }, [applications]);

  if (loading) {
    return (
      <AdminLayout>
        <LoadingSpinner label="Loading applications..." />
      </AdminLayout>
    );
  }

  return (
    <AdminLayout
      title={`Admin dashboard`}
      subtitle={`Welcome, ${user?.name} — review and manage visa applications`}
    >
      <div className="space-y-6">
        <ErrorAlert message={error} onRetry={loadApplications} />

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <StatCard label="Total applications" value={stats.total} accent="border-t-4 border-t-slate-400" />
          <StatCard label="Pending review" value={stats.pending} accent="border-t-4 border-t-amber-400" />
          <StatCard label="Approved / active" value={stats.approved} accent="border-t-4 border-t-emerald-400" />
          <StatCard label="Rejected" value={stats.rejected} accent="border-t-4 border-t-red-400" />
        </div>

        <section className="card-flat overflow-hidden !p-0">
          <div className="border-b border-slate-200 px-4 py-3">
            <h2 className="text-lg font-semibold text-slate-900">All applications</h2>
          </div>

          {applications.length === 0 ? (
            <p className="px-4 py-8 text-center text-sm text-slate-500">
              No applications submitted yet.
            </p>
          ) : (
            <table className="min-w-full text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-4 py-3">ID</th>
                  <th className="px-4 py-3">Traveller</th>
                  <th className="px-4 py-3">Country</th>
                  <th className="px-4 py-3">Visa type</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3">Docs</th>
                  <th className="px-4 py-3">Submitted</th>
                  <th className="px-4 py-3">Action</th>
                </tr>
              </thead>
              <tbody>
                {applications.map((app) => (
                  <tr key={app.id} className="border-b border-slate-100 last:border-0">
                    <td className="px-4 py-3 font-medium text-slate-800">#{app.id}</td>
                    <td className="px-4 py-3">
                      <p className="font-medium text-slate-800">{app.traveller_name}</p>
                      <p className="text-xs text-slate-500">{app.traveller_email}</p>
                    </td>
                    <td className="px-4 py-3 text-slate-700">{app.country}</td>
                    <td className="px-4 py-3 text-slate-700">{app.visa_type}</td>
                    <td className="px-4 py-3">
                      <StatusBadge status={app.application_status} />
                    </td>
                    <td className="px-4 py-3 text-slate-700">{app.documents_count}</td>
                    <td className="px-4 py-3 text-slate-500">
                      {formatDateTime(app.created_at)}
                    </td>
                    <td className="px-4 py-3">
                      <Link
                        to={`/admin/applications/${app.id}`}
                        className="rounded-md bg-violet-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-violet-600"
                      >
                        Review
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      </div>
    </AdminLayout>
  );
}
