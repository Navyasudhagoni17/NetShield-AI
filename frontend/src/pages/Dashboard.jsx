import { useEffect, useState, useCallback } from "react";
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  BarChart, Bar,
} from "recharts";
import { Activity, ShieldAlert, Gauge, TrendingUp, Zap } from "lucide-react";
import api from "../api/client";
import StatCard from "../components/StatCard";

const SEVERITY_COLORS = {
  low: "#5B8DEF",
  medium: "#F2B84B",
  high: "#FF7A45",
  critical: "#FF4757",
};

export default function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [simLoading, setSimLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchSummary = useCallback(async () => {
    try {
      const res = await api.get("/dashboard/summary");
      setSummary(res.data);
    } catch (e) {
      setError("Unable to load dashboard data. Is the backend running?");
    }
  }, []);

  useEffect(() => {
    fetchSummary();
    const interval = setInterval(fetchSummary, 8000);
    return () => clearInterval(interval);
  }, [fetchSummary]);

  const simulate = async () => {
    setSimLoading(true);
    try {
      await api.post("/traffic/simulate", { count: 30, attack_ratio: 0.35 });
      await fetchSummary();
    } finally {
      setSimLoading(false);
    }
  };

  if (error) {
    return <div className="text-alert-critical text-sm">{error}</div>;
  }

  if (!summary) {
    return <div className="text-ink-500 text-sm font-mono">Loading threat telemetry…</div>;
  }

  const severityData = Object.entries(summary.severity_breakdown).map(([key, value]) => ({
    name: key,
    value,
  }));

  return (
    <div className="space-y-6">
      {/* Header + live pulse strip */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-xl font-semibold tracking-tight">Security Operations Overview</h1>
          <p className="text-ink-500 text-sm mt-1">Real-time network anomaly detection & threat intelligence</p>
        </div>
        <button
          onClick={simulate}
          disabled={simLoading}
          className="flex items-center gap-2 bg-signal/10 border border-signal/30 text-signal px-4 py-2 rounded-lg text-sm font-medium hover:bg-signal/20 transition-colors disabled:opacity-50"
        >
          <Zap size={14} className={simLoading ? "animate-pulse-dot" : ""} />
          {simLoading ? "Ingesting traffic…" : "Simulate live traffic batch"}
        </button>
      </div>

      {/* Pulse scan bar - signature element */}
      <div className="relative h-1.5 rounded-full bg-base-800 overflow-hidden border border-base-700">
        <div className="absolute inset-y-0 left-0 w-1/3 bg-gradient-to-r from-transparent via-signal/70 to-transparent animate-scan" />
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Traffic Flows Analyzed" value={summary.total_traffic} icon={Activity} accent="signal" />
        <StatCard label="Anomalies Detected" value={summary.total_anomalies} sub={`${summary.detection_rate}% detection rate`} icon={ShieldAlert} accent="high" />
        <StatCard label="Open Alerts" value={summary.total_alerts_open} icon={Gauge} accent="critical" />
        <StatCard label="Avg. Risk Score" value={summary.avg_risk_score} sub="/ 100" icon={TrendingUp} accent="medium" />
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 rounded-xl border border-base-700 bg-base-800/60 p-5">
          <p className="text-xs font-mono uppercase tracking-wider text-ink-500 mb-4">Traffic vs Anomalies</p>
          <ResponsiveContainer width="100%" height={260}>
            <AreaChart data={summary.timeseries}>
              <defs>
                <linearGradient id="total" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#37E6C4" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#37E6C4" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="anomalies" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#FF4757" stopOpacity={0.4} />
                  <stop offset="95%" stopColor="#FF4757" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#171F31" vertical={false} />
              <XAxis dataKey="label" tick={{ fill: "#6B7690", fontSize: 11 }} axisLine={{ stroke: "#212B40" }} tickLine={false} />
              <YAxis tick={{ fill: "#6B7690", fontSize: 11 }} axisLine={false} tickLine={false} />
              <Tooltip contentStyle={{ background: "#111726", border: "1px solid #212B40", borderRadius: 8, fontSize: 12 }} />
              <Area type="monotone" dataKey="total" stroke="#37E6C4" fill="url(#total)" strokeWidth={2} name="Total flows" />
              <Area type="monotone" dataKey="anomalies" stroke="#FF4757" fill="url(#anomalies)" strokeWidth={2} name="Anomalies" />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        <div className="rounded-xl border border-base-700 bg-base-800/60 p-5">
          <p className="text-xs font-mono uppercase tracking-wider text-ink-500 mb-4">Alert Severity</p>
          <div className="space-y-3 mt-2">
            {severityData.map((s) => (
              <div key={s.name}>
                <div className="flex justify-between text-xs mb-1">
                  <span className="uppercase font-mono text-ink-300">{s.name}</span>
                  <span className="font-mono">{s.value}</span>
                </div>
                <div className="h-2 rounded-full bg-base-900 overflow-hidden">
                  <div
                    className="h-full rounded-full"
                    style={{
                      width: `${Math.min(100, (s.value / Math.max(1, summary.total_alerts_open || s.value)) * 100)}%`,
                      backgroundColor: SEVERITY_COLORS[s.name],
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="rounded-xl border border-base-700 bg-base-800/60 p-5">
        <p className="text-xs font-mono uppercase tracking-wider text-ink-500 mb-4">Top Attack Types Classified</p>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={summary.top_attack_types}>
            <CartesianGrid strokeDasharray="3 3" stroke="#171F31" vertical={false} />
            <XAxis dataKey="attack_type" tick={{ fill: "#6B7690", fontSize: 11 }} axisLine={{ stroke: "#212B40" }} tickLine={false} />
            <YAxis tick={{ fill: "#6B7690", fontSize: 11 }} axisLine={false} tickLine={false} allowDecimals={false} />
            <Tooltip contentStyle={{ background: "#111726", border: "1px solid #212B40", borderRadius: 8, fontSize: 12 }} />
            <Bar dataKey="count" fill="#37E6C4" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
