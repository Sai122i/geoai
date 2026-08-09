import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { TopNav } from "@/components/dashboard/TopNav";
import { CategoryPanel } from "@/components/dashboard/CategoryPanel";
import { MapView } from "@/components/dashboard/MapView";
import { InsightsPanel } from "@/components/dashboard/InsightsPanel";
import { StatsBar } from "@/components/dashboard/StatsBar";
import type { Region } from "@/components/dashboard/data";

export const Route = createFileRoute("/")({
  head: () => ({
    meta: [
      { title: "Economic Intelligence with GeoAI | Location Dashboard" },
      {
        name: "description",
        content:
          "AI-powered geospatial decision support dashboard recommending suitable locations for agriculture, tourism, logistics and other economic sectors.",
      },
      { property: "og:title", content: "Economic Intelligence with GeoAI" },
      {
        property: "og:description",
        content:
          "Explore AI-ranked location suitability across regions for ten economic business categories.",
      },
    ],
  }),
  component: Dashboard,
});

function Dashboard() {
  const [category, setCategory] = useState<string | null>(null);
  const [region, setRegion] = useState<string | null>(null);

  return (
    <div className="relative min-h-screen overflow-x-hidden bg-background">
      <div
        aria-hidden
        className="pointer-events-none fixed inset-0 opacity-70"
        style={{
          background:
            "radial-gradient(60rem 40rem at 15% -10%, oklch(0.72 0.16 232 / 18%), transparent 60%), radial-gradient(50rem 35rem at 95% 110%, oklch(0.79 0.14 195 / 14%), transparent 60%)",
        }}
      />
      <TopNav />

      <main className="relative mx-auto max-w-[1800px] px-4 pb-6 pt-24 sm:px-6">
        <div className="grid gap-4 lg:grid-cols-[19rem_minmax(0,1fr)_21rem]">
          <CategoryPanel
            selected={category}
            onSelect={(id) => setCategory((c) => (c === id ? null : id))}
          />

          <section className="h-[60vh] min-h-[420px] lg:h-[calc(100vh-15rem)]">
            <MapView
              activeCategory={category}
              selectedRegion={region}
              onSelectRegion={(r: Region) => setRegion(r.name)}
            />
          </section>

          <InsightsPanel selected={category} selectedRegion={region} />
        </div>

        <div className="mt-4">
          <StatsBar />
        </div>
      </main>
    </div>
  );
}
