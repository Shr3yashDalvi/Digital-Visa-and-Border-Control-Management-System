import { getDaysLeftTone } from "../utils/daysLeft.js";

export default function DaysLeftDisplay({ daysLeft, expiryDate }) {
  const tone = getDaysLeftTone(daysLeft);
  const displayValue =
    daysLeft === null || daysLeft === undefined ? "—" : daysLeft;

  return (
    <div className={`rounded-xl border px-4 py-3 ${tone.bg} ${tone.border}`}>
      <div className="flex items-center justify-between gap-2">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-600">
          Days left
        </p>
        <span className={`text-xs font-medium ${tone.text}`}>{tone.label}</span>
      </div>
      <p className={`mt-1 text-3xl font-bold ${tone.text}`}>{displayValue}</p>
      {expiryDate && (
        <p className="mt-1 text-xs text-slate-600">Expires {expiryDate}</p>
      )}
    </div>
  );
}
