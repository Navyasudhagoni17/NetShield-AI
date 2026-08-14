export default function StatCard({ label, value, sub, icon: Icon, accent = "signal" }) {
  const accentClasses = {
    signal: "text-signal border-signal/20 bg-signal/5",
    critical: "text-alert-critical border-alert-critical/20 bg-alert-critical/5",
    high: "text-alert-high border-alert-high/20 bg-alert-high/5",
    medium: "text-alert-medium border-alert-medium/20 bg-alert-medium/5",
  };
  return (
    <div className="rounded-xl border border-base-700 bg-base-800/60 p-5 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <span className="text-xs font-mono uppercase tracking-wider text-ink-500">{label}</span>
        {Icon && (
          <div className={`w-8 h-8 rounded-md border flex items-center justify-center ${accentClasses[accent]}`}>
            <Icon size={15} />
          </div>
        )}
      </div>
      <div>
        <p className="text-3xl font-semibold font-mono tabular-nums">{value}</p>
        {sub && <p className="text-xs text-ink-500 mt-1">{sub}</p>}
      </div>
    </div>
  );
}
