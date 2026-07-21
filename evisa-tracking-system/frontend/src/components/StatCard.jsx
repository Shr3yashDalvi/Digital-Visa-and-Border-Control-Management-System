export default function StatCard({ label, value, hint, valueClass = "", accent = "" }) {
  return (
    <div className={`card-flat ${accent}`}>
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
        {label}
      </p>
      <div className={`mt-2 text-2xl font-bold text-slate-900 ${valueClass}`}>{value}</div>
      {hint && <p className="mt-1 text-xs text-slate-500">{hint}</p>}
    </div>
  );
}
