const ROLE_STYLES = {
  traveller: "bg-sky-100 text-sky-800",
  admin: "bg-violet-100 text-violet-800",
  officer: "bg-emerald-100 text-emerald-800",
};

export default function RoleBadge({ role }) {
  const style = ROLE_STYLES[role] || "bg-slate-100 text-slate-700";

  return (
    <span
      className={`inline-flex rounded-full px-2.5 py-1 text-xs font-semibold capitalize ${style}`}
    >
      {role || "user"}
    </span>
  );
}
