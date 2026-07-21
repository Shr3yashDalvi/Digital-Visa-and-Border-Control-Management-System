import { useEffect, useState } from "react";
import { fetchEntryExitHistory } from "../api/entryExit.js";
import EmptyState from "../components/EmptyState.jsx";
import ErrorAlert from "../components/ErrorAlert.jsx";
import LoadingSpinner from "../components/LoadingSpinner.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import TravellerLayout from "../components/TravellerLayout.jsx";
import { getErrorMessage } from "../utils/auth.js";
import { formatDateTime } from "../utils/format.js";

export default function EntryExitHistory() {
  const [history, setHistory] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadHistory = async () => {
    setLoading(true);
    setError("");

    try {
      const data = await fetchEntryExitHistory();
      setHistory(data);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load travel history"));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  if (loading) {
    return (
      <TravellerLayout>
        <LoadingSpinner label="Loading travel history..." />
      </TravellerLayout>
    );
  }

  return (
    <TravellerLayout
      title="Travel history"
      subtitle="Your recorded airport entry and exit events"
    >
      <div className="space-y-4">
        <ErrorAlert message={error} onRetry={loadHistory} />

        {history && (
          <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-200 bg-white px-5 py-4 shadow-sm">
            <span className="text-sm text-slate-600">Current stay status:</span>
            <StatusBadge status={history.current_stay_status} />
            <span className="text-sm text-slate-500">
              {history.total_records} record(s)
            </span>
          </div>
        )}

        {!history?.records?.length ? (
          <EmptyState
            title="No travel records yet"
            description="Entry and exit events appear here after an airport officer records them."
          />
        ) : (
          <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm">
            <table className="min-w-full text-left text-sm">
              <thead className="border-b border-slate-200 bg-slate-50 text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">Country</th>
                  <th className="px-4 py-3">Airport</th>
                  <th className="px-4 py-3">Recorded at</th>
                </tr>
              </thead>
              <tbody>
                {history.records.map((record) => (
                  <tr key={record.id} className="border-b border-slate-100 last:border-0">
                    <td className="px-4 py-3">
                      <StatusBadge status={record.type} />
                    </td>
                    <td className="px-4 py-3 text-slate-700">{record.country}</td>
                    <td className="px-4 py-3 text-slate-700">{record.airport}</td>
                    <td className="px-4 py-3 text-slate-500">
                      {formatDateTime(record.recorded_at)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </TravellerLayout>
  );
}
