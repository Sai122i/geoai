import { categories } from "./data";

export function CategoryPanel({
  selected,
  onSelect,
}: {
  selected: string | null;
  onSelect: (id: string) => void;
}) {
  return (
    <aside className="glass-panel flex flex-col rounded-3xl p-4">
      <div className="mb-3 flex items-baseline justify-between">
        <h2 className="text-sm font-semibold tracking-tight">Economics Sectors</h2>
        <span className="text-[10px] uppercase tracking-widest text-muted-foreground">
          {categories.length} sectors
        </span>
      </div>

      <div className="scroll-slim grid grid-cols-2 gap-2 overflow-y-auto pr-1 lg:grid-cols-1 lg:max-h-[calc(100vh-19rem)]">
        {categories.map((c) => {
          const Icon = c.icon;
          const active = selected === c.id;
          return (
            <button
              key={c.id}
              onClick={() => onSelect(c.id)}
              aria-pressed={active}
              className={`group flex items-center gap-3 rounded-2xl border px-3 py-3 text-left transition-all duration-200 active:scale-[0.97] ${
                active
                  ? "glow-ring border-primary/50 bg-primary/12"
                  : "border-border bg-secondary/40 hover:-translate-y-0.5 hover:border-primary/30 hover:bg-secondary/70"
              }`}
            >
              <span
                className="grid h-9 w-9 shrink-0 place-items-center rounded-xl transition-transform duration-200 group-hover:scale-110"
                style={{ backgroundColor: `color-mix(in oklab, ${c.tint} 18%, transparent)` }}
              >
                <Icon className="h-4 w-4" style={{ color: c.tint }} strokeWidth={2.2} />
              </span>
              <span className="min-w-0 truncate text-sm font-medium">{c.name}</span>
            </button>
          );
        })}
      </div>
    </aside>
  );
}
