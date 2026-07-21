import { NavLink } from "react-router-dom";

const links = [
  { to: "/traveller/dashboard", label: "Dashboard" },
  { to: "/traveller/apply", label: "Apply" },
  { to: "/traveller/documents", label: "Documents" },
  { to: "/traveller/history", label: "Travel History" },
  { to: "/traveller/notifications", label: "Notifications" },
];

export default function TravellerNav() {
  return (
    <nav className="border-b border-slate-200 bg-white">
      <div className="mx-auto flex max-w-6xl gap-1 overflow-x-auto px-4 py-2">
        {links.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            className={({ isActive }) =>
              `whitespace-nowrap rounded-md px-3 py-2 text-sm font-medium ${
                isActive
                  ? "bg-slate-800 text-white"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
              }`
            }
          >
            {link.label}
          </NavLink>
        ))}
      </div>
    </nav>
  );
}
