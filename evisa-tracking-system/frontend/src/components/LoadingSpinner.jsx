export default function LoadingSpinner({ label = "Loading...", fullPage = false }) {
  return (
    <div
      className={`flex flex-col items-center justify-center gap-4 text-slate-500 ${
        fullPage ? "min-h-[50vh]" : "min-h-[30vh]"
      }`}
    >
      <div className="relative">
        <div className="h-10 w-10 animate-spin rounded-full border-2 border-slate-200 border-t-slate-700" />
        <div className="absolute inset-1 rounded-full border border-slate-100" />
      </div>
      <p className="text-sm font-medium">{label}</p>
    </div>
  );
}
