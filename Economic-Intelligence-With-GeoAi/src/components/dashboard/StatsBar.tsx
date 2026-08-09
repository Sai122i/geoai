import { stats } from "./data";

export function StatsBar() {
  return (
    <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
      {stats.map((s) => (
        <div
          key={s.label}
          className="glass-panel rounded-3xl p-4 transition-transform duration-200 hover:-translate-y-0.5"
        >
          <p className="text-[10px] uppercase tracking-widest text-muted-foreground">{s.label}</p>
          <p className="accent-text mt-1 text-2xl font-semibold tracking-tight">{s.value}</p>
          <p className="mt-1 truncate text-[11px] text-muted-foreground">{s.sub}</p>
        </div>
      ))}
    </div>
  );
}
