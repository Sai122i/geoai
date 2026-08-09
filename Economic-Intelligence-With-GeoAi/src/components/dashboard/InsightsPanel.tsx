import { Sparkles, MapPin, TrendingUp } from "lucide-react";
import { categories, potentialColor, potentialLabel, regions } from "./data";

const primaryRegions = ["Yangon", "Mandalay", "Naypyidaw", "Bago"];

export function InsightsPanel({
  selected,
  selectedRegion,
}: {
  selected: string | null;
  selectedRegion: string | null;
}) {
  const category = categories.find((c) => c.id === selected);
  const list = regions.filter((r) => primaryRegions.includes(r.name));

  return (
    <aside className="glass-panel flex flex-col gap-4 rounded-3xl p-4">
      <div>
        <h2 className="text-sm font-semibold tracking-tight">Location Insights</h2>
        <p className="mt-2 text-xs leading-relaxed text-muted-foreground">
          {category
            ? `Showing geospatial suitability signals for ${category.name}. Select a marker on the map to inspect a region.`
            : "Select a business category to explore suitable locations."}
        </p>
      </div>

      <div className="space-y-2">
        <p className="text-[10px] uppercase tracking-widest text-muted-foreground">
          Potential Regions
        </p>
        {list.map((r) => (
          <div
            key={r.name}
            className={`flex items-center gap-3 rounded-2xl border px-3 py-2.5 transition-colors ${
              selectedRegion === r.name
                ? "border-primary/50 bg-primary/12"
                : "border-border bg-secondary/40"
            }`}
          >
            <MapPin className="h-4 w-4 shrink-0" style={{ color: potentialColor[r.potential] }} />
            <div className="min-w-0 flex-1">
              <p className="truncate text-sm font-medium">{r.name}</p>
              <p className="text-[10px] text-muted-foreground">{potentialLabel[r.potential]}</p>
            </div>
            <span className="shrink-0 text-sm font-semibold tabular-nums">
              {category ? r.score : "—"}
            </span>
          </div>
        ))}
      </div>

      <div className="space-y-2">
        <p className="text-[10px] uppercase tracking-widest text-muted-foreground">Legend</p>
        <div className="flex flex-wrap gap-x-4 gap-y-2">
          {(["high", "medium", "low"] as const).map((p) => (
            <span key={p} className="flex items-center gap-2 text-xs text-muted-foreground">
              <span
                className="h-2.5 w-2.5 rounded-full"
                style={{ backgroundColor: potentialColor[p] }}
              />
              {potentialLabel[p]}
            </span>
          ))}
        </div>
      </div>

      <div className="rounded-2xl border border-primary/25 bg-primary/8 p-3">
        <div className="mb-1.5 flex items-center gap-2">
          <Sparkles className="h-4 w-4 text-accent" />
          <p className="text-xs font-semibold">AI Recommendation</p>
        </div>
        <p className="text-xs leading-relaxed text-muted-foreground">
          The AI will analyze economic and geospatial indicators to recommend the most suitable
          locations.
        </p>
        <div className="mt-3 flex items-center gap-2 text-[10px] text-muted-foreground">
          <TrendingUp className="h-3.5 w-3.5 text-accent" />
          Model idle · awaiting sector selection
        </div>
      </div>
    </aside>
  );
}
