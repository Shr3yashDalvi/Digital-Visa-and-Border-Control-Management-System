export default function AuthCard({ title, subtitle, children }) {
  return (
    <div className="mx-auto w-full max-w-md px-4 py-10">
      <div className="overflow-hidden rounded-2xl border border-slate-200/80 bg-white shadow-lg">
        <div className="bg-gradient-to-r from-slate-800 to-slate-700 px-8 py-5 text-white">
          <h1 className="text-2xl font-bold">{title}</h1>
          {subtitle && <p className="mt-1 text-sm text-slate-300">{subtitle}</p>}
        </div>
        <div className="p-8">{children}</div>
      </div>
    </div>
  );
}
