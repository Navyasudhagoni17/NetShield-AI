import { useEffect, useState, useCallback } from "react";
import { Zap, Filter } from "lucide-react";
import api from "../api/client";

export default function TrafficMonitor() {
  const [records, setRecords] = useState([]);
  const [onlyAnomalies, setOnlyAnomalies] = useState(false);
  const [simLoading, setSimLoading] = useState(false);
  const [loading, setLoading] = useState(true);

  const fetchTraffic = useCallback(async (anomaliesOnly) => {
    setLoading(true);
    try {
      const res = await api.get("/traffic/", { params: { limit: 60, only_anomalies: anomaliesOnly } });
      setRecords(res.data);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchTraffic(onlyAnomalies);
    const interval = setInterval(() => fetchTraffic(onlyAnomalies), 8000);
    return () => clearInterval(interval);
  }, [onlyAnomalies, fetchTraffic]);

  const simulate = async () => {
    setSimLoading(true);
    try {
      await api.post("/traffic/simulate", { count: 25, attack_ratio: 0.35 });
      await fetchTraffic(onlyAnomalies);
    } finally {
      setSimLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-xl font-semibold tracking-tight">Network Traffic Monitor</h1>
          <p className="text-ink-500 text-sm mt-1">Packet-derived flow features, protocol analysis & anomaly classification</p>
        </div>
        <button
          onClick={simulate}
          disabled={simLoading}
          className="flex items-center gap-2 bg-signal/10 border border-signal/30 text-signal px-4 py-2 rounded-lg text-sm font-medium hover:bg-signal/20 transition-colors disabled:opacity-50"
        >
          <Zap size={14} className={simLoading ? "animate-pulse-dot" : ""} />
          {simLoading ? "Capturing…" : "Capture traffic batch"}
        </button>
      </div>

      <div className="flex items-center gap-2">
        <Filter size={14} className="text-ink-500" />
        <button
          onClick={() => setOnlyAnomalies(false)}
          className={`px-3 py-1.5 rounded-lg text-xs font-mono border ${!onlyAnomalies ? "bg-signal/10 border-signal/30 text-signal" : "border-base-700 text-ink-500"}`}
        >
          ALL FLOWS
        </button>
        <button
          onClick={() => setOnlyAnomalies(true)}
          className={`px-3 py-1.5 rounded-lg text-xs font-mono border ${onlyAnomalies ? "bg-alert-high/10 border-alert-high/30 text-alert-high" : "border-base-700 text-ink-500"}`}
        >
          ANOMALIES ONLY
        </button>
      </div>

      <div className="rounded-xl border border-base-700 bg-base-800/60 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-base-700 text-ink-500 text-xs font-mono uppercase tracking-wide">
                <th className="text-left px-4 py-3">Source</th>
                <th className="text-left px-4 py-3">Destination</th>
                <th className="text-left px-4 py-3">Protocol</th>
                <th className="text-right px-4 py-3">Packets</th>
                <th className="text-right px-4 py-3">Duration</th>
                <th className="text-left px-4 py-3">Classification</th>
                <th className="text-right px-4 py-3">Risk</th>
              </tr>
            </thead>
            <tbody>
              {records.map((r) => (
                <tr key={r.id} className="border-b border-base-700/50 hover:bg-base-700/20">
                  <td className="px-4 py-2.5 font-mono text-xs text-ink-300">{r.src_ip}:{r.src_port}</td>
                  <td className="px-4 py-2.5 font-mono text-xs text-ink-300">{r.dst_ip}:{r.dst_port}</td>
                  <td className="px-4 py-2.5 text-xs">{r.protocol}</td>
                  <td className="px-4 py-2.5 text-right font-mono text-xs">{Math.round(r.packet_count)}</td>
                  <td className="px-4 py-2.5 text-right font-mono text-xs">{r.duration.toFixed(2)}s</td>
                  <td className="px-4 py-2.5">
                    <span className={`text-xs font-medium ${r.predicted_attack_type === "Normal" ? "text-signal" : "text-alert-high"}`}>
                      {r.predicted_attack_type}
                    </span>
                  </td>
                  <td className="px-4 py-2.5 text-right font-mono text-xs">
                    <span className={r.risk_score >= 55 ? "text-alert-critical" : r.risk_score >= 30 ? "text-alert-medium" : "text-ink-500"}>
                      {r.risk_score.toFixed(0)}
                    </span>
                  </td>
                </tr>
              ))}
              {!loading && records.length === 0 && (
                <tr>
                  <td colSpan={7} className="px-4 py-10 text-center text-ink-500 text-sm">
                    No traffic captured yet. Click "Capture traffic batch" to simulate a live feed.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
