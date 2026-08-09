import { Bell, Globe2, Search, Settings2 } from "lucide-react";

export function TopNav() {
  return (
    <header className="fixed inset-x-0 top-0 z-50 border-b border-border/70 bg-background/70 backdrop-blur-xl">
      <div className="mx-auto grid max-w-[1800px] grid-cols-[minmax(0,1fr)_auto] items-center gap-3 px-4 py-3 sm:px-6 lg:grid-cols-[auto_minmax(0,1fr)_auto] lg:gap-6">
        <div className="flex min-w-0 items-center gap-3">
          <div className="accent-surface grid h-10 w-10 shrink-0 place-items-center rounded-2xl">
            <Globe2 className="h-5 w-5 text-primary-foreground" strokeWidth={2.2} />
          </div>
          <div className="min-w-0">
            <h1 className="truncate text-sm font-semibold tracking-tight sm:text-base">
              Economic Intelligence <span className="accent-text">with GeoAI</span>
            </h1>
            <p className="hidden truncate text-xs text-muted-foreground sm:block">
              Geospatial decision support platform
            </p>
          </div>
        </div>

        <div className="col-span-2 order-last lg:order-none lg:col-span-1 lg:max-w-xl lg:justify-self-center">
          <label className="glass-panel flex items-center gap-2 rounded-2xl px-4 py-2.5 transition-colors focus-within:border-primary/60">
            <Search className="h-4 w-4 shrink-0 text-muted-foreground" />
            <input
              type="search"
              placeholder="Search regions, sectors or indicators..."
              className="w-full bg-transparent text-sm outline-none placeholder:text-muted-foreground"
            />
            <kbd className="hidden rounded-md border border-border px-1.5 py-0.5 text-[10px] text-muted-foreground sm:block">
              ⌘K
            </kbd>
          </label>
        </div>

        <div className="flex items-center gap-2 justify-self-end">
          <button
            aria-label="Settings"
            className="hidden h-10 w-10 place-items-center rounded-2xl border border-border bg-secondary/50 text-muted-foreground transition-colors hover:text-foreground sm:grid"
          >
            <Settings2 className="h-4 w-4" />
          </button>
          <button
            aria-label="Notifications"
            className="relative grid h-10 w-10 place-items-center rounded-2xl border border-border bg-secondary/50 text-muted-foreground transition-colors hover:text-foreground"
          >
            <Bell className="h-4 w-4" />
            <span className="absolute right-2.5 top-2.5 h-2 w-2 rounded-full bg-accent" />
          </button>
          <div className="flex items-center gap-2 rounded-2xl border border-border bg-secondary/50 py-1 pl-1 pr-1 sm:pr-3">
            <div className="accent-surface grid h-8 w-8 shrink-0 place-items-center rounded-xl text-xs font-semibold text-primary-foreground">
              THA
            </div>
            <div className="hidden leading-tight sm:block">
              <p className="text-xs font-medium">Thet Htoo Aung</p>
              <p className="text-[10px] text-muted-foreground">Student</p>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}
