const STYLES = {
  low: "text-alert-low bg-alert-low/10 border-alert-low/30",
  medium: "text-alert-medium bg-alert-medium/10 border-alert-medium/30",
  high: "text-alert-high bg-alert-high/10 border-alert-high/30",
  critical: "text-alert-critical bg-alert-critical/10 border-alert-critical/30",
};

export default function SeverityBadge({ severity }) {
  const style = STYLES[severity] || STYLES.low;
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-mono uppercase tracking-wide border ${style}`}>
      {severity}
    </span>
  );
}
