/** Shared days-left color logic for visa countdown displays. */
export function getDaysLeftTone(daysLeft) {
  if (daysLeft === null || daysLeft === undefined) {
    return {
      text: "text-slate-700",
      bg: "bg-slate-100",
      border: "border-slate-200",
      label: "Unknown",
    };
  }
  if (daysLeft < 0) {
    return {
      text: "text-red-700",
      bg: "bg-red-50",
      border: "border-red-200",
      label: "Expired",
    };
  }
  if (daysLeft <= 7) {
    return {
      text: "text-red-700",
      bg: "bg-red-50",
      border: "border-red-200",
      label: "Critical",
    };
  }
  if (daysLeft <= 30) {
    return {
      text: "text-amber-700",
      bg: "bg-amber-50",
      border: "border-amber-200",
      label: "Warning",
    };
  }
  return {
    text: "text-emerald-700",
    bg: "bg-emerald-50",
    border: "border-emerald-200",
    label: "Healthy",
  };
}
