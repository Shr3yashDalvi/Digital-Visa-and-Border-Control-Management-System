export default function TravellerLayout({ title, subtitle, children }) {
  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      {(title || subtitle) && (
        <div className="mb-6">
          {title && <h1 className="portal-section-title text-2xl">{title}</h1>}
          {subtitle && <p className="mt-1 text-sm text-slate-600">{subtitle}</p>}
        </div>
      )}
      {children}
    </div>
  );
}
