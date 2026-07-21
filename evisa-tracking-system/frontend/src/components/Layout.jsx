import { Link, Outlet, useNavigate } from "react-router-dom";
import RoleBadge from "./RoleBadge.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { getDashboardPath } from "../utils/auth.js";

const travellerLinks = [
  { to: "/traveller/dashboard", label: "Dashboard" },
  { to: "/traveller/apply", label: "Apply" },
  { to: "/traveller/documents", label: "Documents" },
  { to: "/traveller/history", label: "Travel History" },
  { to: "/traveller/notifications", label: "Notifications" },
];

const officerLinks = [
  { to: "/officer/verify", label: "Verify" },
  { to: "/officer/history", label: "History" },
];

export default function Layout() {
  const { user, isAuthenticated, logout, loading } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const renderNavLinks = () => {
    if (loading || (isAuthenticated && !user)) {
      return <span className="px-2 text-slate-400">...</span>;
    }

    if (!isAuthenticated || !user) {
      return (
        <>
          <Link to="/" className="portal-nav-link">
            Home
          </Link>
          <Link to="/login" className="portal-nav-link">
            Login
          </Link>
          <Link to="/register" className="btn-primary px-3 py-2">
            Register
          </Link>
        </>
      );
    }

    if (user.role === "traveller") {
      return (
        <>
          {travellerLinks.map((link) => (
            <Link key={link.to} to={link.to} className="portal-nav-link">
              {link.label}
            </Link>
          ))}
          <RoleBadge role={user.role} />
          <button type="button" onClick={handleLogout} className="btn-primary px-3 py-2">
            Logout
          </button>
        </>
      );
    }

    if (user.role === "admin") {
      return (
        <>
          <Link to="/admin/dashboard" className="portal-nav-link">
            Dashboard
          </Link>
          <RoleBadge role={user.role} />
          <button type="button" onClick={handleLogout} className="btn-primary px-3 py-2">
            Logout
          </button>
        </>
      );
    }

    if (user.role === "officer") {
      return (
        <>
          {officerLinks.map((link) => (
            <Link key={link.to} to={link.to} className="portal-nav-link">
              {link.label}
            </Link>
          ))}
          <RoleBadge role={user.role} />
          <button type="button" onClick={handleLogout} className="btn-primary px-3 py-2">
            Logout
          </button>
        </>
      );
    }

    return (
      <>
        <Link to={getDashboardPath(user.role)} className="portal-nav-link">
          Dashboard
        </Link>
        <RoleBadge role={user.role} />
        <button type="button" onClick={handleLogout} className="btn-primary px-3 py-2">
          Logout
        </button>
      </>
    );
  };

  return (
    <div className="flex min-h-screen flex-col">
      <header className="portal-header sticky top-0 z-50">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
          <Link
            to={isAuthenticated && user ? getDashboardPath(user.role) : "/"}
            className="flex items-center gap-3"
          >
            <span className="portal-logo">DV</span>
            <div>
              <p className="text-sm font-bold text-white">Digital Visa Portal</p>
              <p className="text-xs text-slate-300">Border Entry Authorization</p>
            </div>
          </Link>

          <nav className="flex items-center gap-2 text-sm sm:gap-3">{renderNavLinks()}</nav>
        </div>
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="portal-footer py-5 text-center text-xs">
        <p>Digital Visa & Border Entry Authorization Portal</p>
        <p className="mt-1 text-slate-400">Authorized use only — training simulation environment</p>
      </footer>
    </div>
  );
}
