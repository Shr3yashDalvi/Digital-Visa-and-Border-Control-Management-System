import { Link } from "react-router-dom";

const features = [
  {
    title: "Digital Visa Application",
    description: "Submit travel authorization requests and upload required identity documents.",
  },
  {
    title: "Airport Verification",
    description: "Border officers verify 6-digit codes and QR credentials at entry checkpoints.",
  },
  {
    title: "Entry/Exit Tracking",
    description: "Record border crossings and monitor authorised stay duration.",
  },
  {
    title: "Schengen Stay Monitoring",
    description: "Track 90/180 day usage for compliant border management.",
  },
];

const timeline = [
  "Submit application",
  "Upload documents",
  "Admin review",
  "Digital visa issued",
  "Airport verification",
];

export default function Home() {
  return (
    <div className="mx-auto max-w-6xl px-4 py-10">
      <section className="page-hero">
        <p className="text-sm font-semibold uppercase tracking-widest text-blue-300">
          Official Digital Authorization Platform
        </p>
        <h1 className="mt-2 max-w-3xl text-3xl font-bold leading-tight md:text-4xl">
          Digital Visa &amp; Border Entry Authorization Portal
        </h1>
        <p className="mt-4 max-w-2xl text-slate-300">
          Apply for digital travel authorization, track visa validity, manage documents,
          and verify entry at border control.
        </p>

        <div className="mt-8 flex flex-wrap gap-3">
          <Link to="/register" className="btn-primary">
            Apply as Traveller
          </Link>
          <Link to="/login" className="btn-secondary border-slate-500 bg-transparent text-white hover:bg-slate-800">
            Login to Portal
          </Link>
        </div>
      </section>

      <section className="mt-10">
        <h2 className="portal-section-title">Core services</h2>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          {features.map((feature) => (
            <article key={feature.title} className="portal-card">
              <h3 className="font-semibold text-slate-900">{feature.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-slate-600">
                {feature.description}
              </p>
            </article>
          ))}
        </div>
      </section>

      <section className="mt-10">
        <h2 className="portal-section-title">Traveller portal</h2>
        <div className="mt-4 grid gap-4 lg:grid-cols-1">
          <article className="portal-card flex flex-col">
            <h3 className="font-semibold text-slate-900">Traveller Portal</h3>
            <p className="mt-2 flex-1 text-sm text-slate-600">
              Apply for visa, upload documents, track status, and view your digital visa QR
              code.
            </p>
            <Link to="/register" className="btn-primary mt-4 inline-flex justify-center">
              Apply as Traveller
            </Link>
          </article>
        </div>
      </section>

      <section className="mt-10 portal-card">
        <h2 className="portal-section-title">Authorization process</h2>
        <ol className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {timeline.map((step, index) => (
            <li
              key={step}
              className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3 text-sm"
            >
              <p className="text-xs font-semibold uppercase text-blue-700">
                Step {index + 1}
              </p>
              <p className="mt-1 font-medium text-slate-800">{step}</p>
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}
