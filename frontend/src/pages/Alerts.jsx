import { useEffect, useState, useCallback } from "react";
import api from "../api/client";
import SeverityBadge from "../components/SeverityBadge";

const STATUS_OPTIONS = ["open", "investigating", "resolved", "dismissed"];

export default function Alerts() {
  const [alerts, setAlerts] = useState([]);
  const [severityFilter, setSeverityFilter] = useState("");
  const [loading, setLoading] = useState(true);

  const fetchAlerts = useCallback(async (severity) => {
    setLoading(true);
    try {
      const res = await api.get("/alerts/", { params: severity ? { severity } : {} });
      setAlerts(res.data);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAlerts(severityFilter);
    const interval = setInterval(() => fetchAlerts(severityFilter), 10000);
    return () => clearInterval(interval);
  }, [severityFilter, fetchAlerts]);

  const updateStatus = async (id, status) => {
    await api.patch(`/alerts/${id}`, { status });
    setAlerts((prev) => prev.map((a) => (a.id === id ? { ...a, status } : a)));
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold tracking-tight">Alert & Incident Center</h1>
        <p className="text-ink-500 text-sm mt-1">Prioritized threat alerts generated from anomaly & intrusion prediction models</p>
      </div>

      <div className="flex items-center gap-2">
        <button
          onClick={() => setSeverityFilter("")}
          className={`px-3 py-1.5 rounded-lg text-xs font-mono border ${!severityFilter ? "bg-signal/10 border-signal/30 text-signal" : "border-base-700 text-ink-500"}`}
        >
          ALL
        </button>
        {["low", "medium", "high", "critical"].map((s) => (
          <button
            key={s}
            onClick={() => setSeverityFilter(s)}
            className={`px-3 py-1.5 rounded-lg text-xs font-mono uppercase border ${severityFilter === s ? "bg-base-700 border-base-600 text-ink-100" : "border-base-700 text-ink-500"}`}
          >
            {s}
          </button>
        ))}
      </div>

      <div className="space-y-3">
        {alerts.map((a) => (
          <div key={a.id} className="rounded-xl border border-base-700 bg-base-800/60 p-4 flex items-start justify-between gap-4">
            <div className="min-w-0">
              <div className="flex items-center gap-2 mb-1.5">
                <SeverityBadge severity={a.severity} />
                <span className="text-xs font-mono text-ink-500">Risk {a.risk_score.toFixed(0)}/100</span>
                <span className="text-xs font-mono text-ink-700">·</span>
                <span className="text-xs font-mono text-ink-500">{new Date(a.created_at).toLocaleString()}</span>
              </div>
              <p className="text-sm font-medium truncate">{a.title}</p>
              <p className="text-xs text-ink-500 mt-1">{a.description}</p>
            </div>
            <select
              value={a.status}
              onChange={(e) => updateStatus(a.id, e.target.value)}
              className="shrink-0 bg-base-900 border border-base-600 rounded-lg px-2.5 py-1.5 text-xs font-mono uppercase focus:outline-none focus:border-signal/50"
            >
              {STATUS_OPTIONS.map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
        ))}
        {!loading && alerts.length === 0 && (
          <div className="rounded-xl border border-base-700 bg-base-800/60 p-10 text-center text-ink-500 text-sm">
            No alerts match this filter. Threats will appear here as anomalous traffic is detected.
          </div>
        )}
      </div>
    </div>
  );
}
