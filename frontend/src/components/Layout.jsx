import { NavLink, useNavigate } from "react-router-dom";
import { ShieldHalf, LayoutGrid, Activity, Bell, LogOut, Radar } from "lucide-react";
import { useAuth } from "../context/AuthContext";

const NAV_ITEMS = [
  { to: "/", label: "Overview", icon: LayoutGrid, end: true },
  { to: "/traffic", label: "Traffic Monitor", icon: Activity },
  { to: "/alerts", label: "Alert Center", icon: Bell },
];

export default function Layout({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  return (
    <div className="min-h-screen flex bg-base-900 text-ink-100 font-sans">
      {/* Sidebar */}
      <aside className="w-64 shrink-0 border-r border-base-700 bg-base-950 flex flex-col">
        <div className="px-5 py-6 flex items-center gap-2.5 border-b border-base-700">
          <div className="relative flex items-center justify-center w-9 h-9 rounded-md bg-signal/10 border border-signal/30">
            <ShieldHalf size={18} className="text-signal" />
            <span className="absolute inset-0 rounded-md animate-pulse-dot bg-signal/10" />
          </div>
          <div>
            <p className="font-mono font-semibold text-sm tracking-wide leading-none">NetShield AI</p>
            <p className="text-[11px] text-ink-500 mt-1">Threat Monitoring</p>
          </div>
        </div>

        <nav className="flex-1 px-3 py-4 space-y-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${
                  isActive
                    ? "bg-signal/10 text-signal border border-signal/20"
                    : "text-ink-300 hover:bg-base-800 border border-transparent"
                }`
              }
            >
              <Icon size={16} />
              {label}
            </NavLink>
          ))}
        </nav>

        <div className="px-3 py-4 border-t border-base-700 space-y-3">
          <div className="flex items-center gap-2 px-2 text-xs text-ink-500">
            <Radar size={13} className="text-signal animate-pulse-dot" />
            <span className="font-mono">LIVE MONITORING</span>
          </div>
          <div className="px-2">
            <p className="text-sm font-medium truncate">{user?.full_name}</p>
            <p className="text-xs text-ink-500 truncate">{user?.role?.toUpperCase()} · {user?.team}</p>
          </div>
          <button
            onClick={() => {
              logout();
              navigate("/login");
            }}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm text-ink-300 hover:bg-base-800 hover:text-alert.critical transition-colors"
          >
            <LogOut size={15} />
            Sign out
          </button>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 min-w-0 bg-grid bg-grid bg-base-900">
        <div className="max-w-7xl mx-auto px-8 py-8">{children}</div>
      </main>
    </div>
  );
}
