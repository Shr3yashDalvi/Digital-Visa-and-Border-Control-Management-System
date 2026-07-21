import { useEffect, useState } from "react";
import { fetchNotifications, markNotificationRead } from "../api/notifications.js";
import EmptyState from "../components/EmptyState.jsx";
import ErrorAlert from "../components/ErrorAlert.jsx";
import LoadingSpinner from "../components/LoadingSpinner.jsx";
import TravellerLayout from "../components/TravellerLayout.jsx";
import { getErrorMessage } from "../utils/auth.js";
import { formatDateTime } from "../utils/format.js";

export default function Notifications() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [markingId, setMarkingId] = useState(null);

  const loadNotifications = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await fetchNotifications();
      setData(response);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load notifications"));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadNotifications();
  }, []);

  const handleMarkRead = async (notificationId) => {
    setMarkingId(notificationId);
    try {
      await markNotificationRead(notificationId);
      await loadNotifications();
    } catch (err) {
      setError(getErrorMessage(err, "Failed to mark notification as read"));
    } finally {
      setMarkingId(null);
    }
  };

  if (loading) {
    return (
      <TravellerLayout>
        <LoadingSpinner label="Loading notifications..." />
      </TravellerLayout>
    );
  }

  return (
    <TravellerLayout
      title="Notifications"
      subtitle={
        data
          ? `${data.unread_count} unread of ${data.total} total`
          : "Updates about your visa application"
      }
    >
      <div className="space-y-4">
        <ErrorAlert message={error} onRetry={loadNotifications} />

        {!data?.notifications?.length ? (
          <EmptyState
            title="No notifications"
            description="You will see updates here when your application status changes."
          />
        ) : (
          <ul className="space-y-3">
            {data.notifications.map((note) => (
              <li
                key={note.id}
                className={`rounded-xl border px-4 py-4 shadow-sm ${
                  note.is_read
                    ? "border-slate-200 bg-white"
                    : "border-sky-200 bg-sky-50"
                }`}
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <p className="text-sm text-slate-800">{note.message}</p>
                    <p className="mt-2 text-xs text-slate-500">
                      {formatDateTime(note.created_at)}
                    </p>
                  </div>
                  {!note.is_read && (
                    <button
                      type="button"
                      onClick={() => handleMarkRead(note.id)}
                      disabled={markingId === note.id}
                      className="rounded-md bg-slate-800 px-3 py-1.5 text-xs font-semibold text-white hover:bg-slate-700 disabled:opacity-60"
                    >
                      {markingId === note.id ? "Saving..." : "Mark read"}
                    </button>
                  )}
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>
    </TravellerLayout>
  );
}
