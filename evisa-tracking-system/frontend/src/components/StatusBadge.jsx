const STATUS_STYLES = {
  SUBMITTED: "bg-blue-100 text-blue-800 ring-blue-200",
  DOCUMENTS_PENDING: "bg-amber-100 text-amber-800 ring-amber-200",
  UNDER_REVIEW: "bg-indigo-100 text-indigo-800 ring-indigo-200",
  APPROVED: "bg-emerald-100 text-emerald-800 ring-emerald-200",
  REJECTED: "bg-red-100 text-red-800 ring-red-200",
  ACTIVE: "bg-green-100 text-green-800 ring-green-200",
  EXPIRED: "bg-slate-200 text-slate-700 ring-slate-300",
  BLOCKED: "bg-red-200 text-red-900 ring-red-300",
  PENDING: "bg-amber-100 text-amber-800 ring-amber-200",
  VERIFIED: "bg-emerald-100 text-emerald-800 ring-emerald-200",
  SAFE: "bg-emerald-100 text-emerald-800 ring-emerald-200",
  WARNING: "bg-amber-100 text-amber-800 ring-amber-200",
  LIMIT_REACHED: "bg-red-100 text-red-800 ring-red-200",
  ENTRY: "bg-sky-100 text-sky-800 ring-sky-200",
  EXIT: "bg-violet-100 text-violet-800 ring-violet-200",
  INSIDE: "bg-emerald-100 text-emerald-800 ring-emerald-200",
  OUTSIDE: "bg-slate-100 text-slate-700 ring-slate-200",
};

const PULSE_STATUSES = new Set(["ACTIVE", "UNDER_REVIEW", "WARNING", "INSIDE"]);

export default function StatusBadge({ status, className = "" }) {
  const label = String(status || "UNKNOWN").replace(/_/g, " ");
  const style = STATUS_STYLES[status] || "bg-slate-100 text-slate-700 ring-slate-200";
  const showPulse = PULSE_STATUSES.has(status);

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold uppercase tracking-wide ring-1 ring-inset ${style} ${className}`}
    >
      {showPulse && (
        <span className="relative flex h-2 w-2">
          <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-current opacity-40" />
          <span className="relative inline-flex h-2 w-2 rounded-full bg-current" />
        </span>
      )}
      {label}
    </span>
  );
}
