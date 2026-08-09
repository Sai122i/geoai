import { useState } from "react";
import { Compass, Layers, Locate, Maximize2, Minus, Plus } from "lucide-react";
import { potentialColor, potentialLabel, regions, type Region } from "./data";

const TILE_X = [48, 49, 50, 51];
const TILE_Y = [26, 27, 28, 29, 30];

export function MapView({
  activeCategory,
  onSelectRegion,
  selectedRegion,
}: {
  activeCategory: string | null;
  onSelectRegion: (r: Region) => void;
  selectedRegion: string | null;
}) {
  const [zoom, setZoom] = useState(1);

  return (
    <div className="relative h-full w-full overflow-hidden rounded-3xl border border-border bg-secondary/30 shadow-[var(--shadow-panel)]">
      <div className="absolute inset-0 flex items-center justify-center overflow-hidden">
        <div
          className="relative grid grid-cols-4 transition-transform duration-500 ease-out"
          style={{
            height: "150%",
            aspectRatio: "4 / 5",
            transform: `scale(${zoom})`,
          }}
        >
          {TILE_Y.map((y) =>
            TILE_X.map((x) => (
              <img
                key={`${x}-${y}`}
                src={`https://tile.openstreetmap.org/6/${x}/${y}.png`}
                alt=""
                aria-hidden
                loading="lazy"
                className="h-full w-full object-cover opacity-70 [filter:invert(1)_hue-rotate(185deg)_saturate(0.55)_brightness(0.95)_contrast(0.95)]"
              />
            )),
          )}

          {regions.map((r) => {
            const dim = activeCategory === null;
            const isActive = selectedRegion === r.name;
            return (
              <button
                key={r.name}
                onClick={() => onSelectRegion(r)}
                className="group absolute -translate-x-1/2 -translate-y-1/2"
                style={{ left: `${r.x}%`, top: `${r.y}%` }}
                aria-label={`${r.name} — ${potentialLabel[r.potential]}`}
              >
                <span className="relative grid place-items-center">
                  <span
                    className="marker-pulse absolute h-4 w-4 rounded-full"
                    style={{ backgroundColor: potentialColor[r.potential] }}
                  />
                  <span
                    className={`relative h-4 w-4 rounded-full border-2 border-background transition-transform duration-200 group-hover:scale-150 ${
                      isActive ? "scale-150" : ""
                    }`}
                    style={{
                      backgroundColor: potentialColor[r.potential],
                      opacity: dim ? 0.6 : 1,
                      boxShadow: `0 0 14px ${potentialColor[r.potential]}`,
                    }}
                  />
                </span>
                <span
                  className={`pointer-events-none absolute left-1/2 top-6 -translate-x-1/2 whitespace-nowrap rounded-lg border border-border bg-popover/90 px-2 py-1 text-[10px] font-medium backdrop-blur transition-opacity duration-200 ${
                    isActive ? "opacity-100" : "opacity-0 group-hover:opacity-100"
                  }`}
                  style={{ transform: `translateX(-50%) scale(${1 / zoom})` }}
                >
                  {r.name} · {r.score}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* top-left status chip */}
      <div className="pointer-events-none absolute left-4 top-4 flex flex-wrap items-center gap-2">
        <span className="glass-panel rounded-xl px-3 py-1.5 text-[11px] font-medium">
          Myanmar · Suitability Layer
        </span>
        <span className="glass-panel rounded-xl px-3 py-1.5 text-[11px] text-muted-foreground">
          {activeCategory ? `Filtered: ${activeCategory}` : "No sector filter"}
        </span>
      </div>

      {/* floating controls */}
      <div className="absolute right-4 top-4 flex flex-col gap-2">
        <div className="glass-panel flex flex-col overflow-hidden rounded-2xl">
          <button
            aria-label="Zoom in"
            onClick={() => setZoom((z) => Math.min(3, +(z * 1.25).toFixed(3)))}
            className="grid h-10 w-10 place-items-center text-muted-foreground transition-colors hover:bg-primary/15 hover:text-foreground"
          >
            <Plus className="h-4 w-4" />
          </button>
          <span className="h-px bg-border" />
          <button
            aria-label="Zoom out"
            onClick={() => setZoom((z) => Math.max(1, +(z / 1.25).toFixed(3)))}
            className="grid h-10 w-10 place-items-center text-muted-foreground transition-colors hover:bg-primary/15 hover:text-foreground"
          >
            <Minus className="h-4 w-4" />
          </button>
        </div>
        {[Locate, Layers, Compass, Maximize2].map((Icon, i) => (
          <button
            key={i}
            aria-label="Map control"
            onClick={() => i === 0 && setZoom(1)}
            className="glass-panel grid h-10 w-10 place-items-center rounded-2xl text-muted-foreground transition-colors hover:bg-primary/15 hover:text-foreground"
          >
            <Icon className="h-4 w-4" />
          </button>
        ))}
      </div>

      {/* legend */}
      <div className="glass-panel absolute bottom-4 left-4 flex flex-wrap items-center gap-3 rounded-2xl px-3 py-2">
        {(["high", "medium", "low"] as const).map((p) => (
          <span key={p} className="flex items-center gap-1.5 text-[11px] text-muted-foreground">
            <span
              className="h-2.5 w-2.5 rounded-full"
              style={{ backgroundColor: potentialColor[p] }}
            />
            {potentialLabel[p]}
          </span>
        ))}
      </div>

      <div className="pointer-events-none absolute bottom-4 right-4 rounded-lg bg-background/60 px-2 py-1 text-[10px] text-muted-foreground backdrop-blur">
        © OpenStreetMap contributors
      </div>
    </div>
  );
}
