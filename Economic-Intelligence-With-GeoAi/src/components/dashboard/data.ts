import {
  Wheat,
  Factory,
  Plane,
  ShoppingBag,
  Cpu,
  Zap,
  Truck,
  Fish,
  Pickaxe,
  HeartPulse,
  type LucideIcon,
} from "lucide-react";

export type Category = {
  id: string;
  name: string;
  icon: LucideIcon;
  tint: string;
};

export const categories: Category[] = [
  { id: "agriculture", name: "Agriculture", icon: Wheat, tint: "oklch(0.78 0.18 152)" },
  { id: "manufacturing", name: "Manufacturing", icon: Factory, tint: "oklch(0.74 0.13 255)" },
  { id: "tourism", name: "Tourism", icon: Plane, tint: "oklch(0.8 0.14 195)" },
  { id: "retail", name: "Retail", icon: ShoppingBag, tint: "oklch(0.8 0.15 88)" },
  { id: "technology", name: "Technology", icon: Cpu, tint: "oklch(0.72 0.16 232)" },
  { id: "energy", name: "Energy", icon: Zap, tint: "oklch(0.82 0.16 70)" },
  { id: "logistics", name: "Logistics", icon: Truck, tint: "oklch(0.76 0.12 270)" },
  { id: "fisheries", name: "Fisheries", icon: Fish, tint: "oklch(0.78 0.13 210)" },
  { id: "mining", name: "Mining", icon: Pickaxe, tint: "oklch(0.72 0.1 60)" },
  { id: "healthcare", name: "Healthcare", icon: HeartPulse, tint: "oklch(0.72 0.16 12)" },
];

export type Potential = "high" | "medium" | "low";

export type Region = {
  name: string;
  potential: Potential;
  score: number;
  /** position in % within the map frame */
  x: number;
  y: number;
};

export const regions: Region[] = [
  { name: "Yangon", potential: "high", score: 92, x: 27.3, y: 59.2 },
  { name: "Mandalay", potential: "high", score: 87, x: 27.1, y: 40.0 },
  { name: "Naypyidaw", potential: "medium", score: 71, x: 27.2, y: 48.2 },
  { name: "Bago", potential: "medium", score: 64, x: 28.9, y: 57.4 },
  { name: "Sittwe", potential: "low", score: 38, x: 12.9, y: 46.8 },
  { name: "Myitkyina", potential: "medium", score: 58, x: 32.9, y: 26.9 },
  { name: "Dawei", potential: "low", score: 41, x: 36.4, y: 69.4 },
  { name: "Taunggyi", potential: "high", score: 79, x: 31.2, y: 44.4 },
];

export const potentialLabel: Record<Potential, string> = {
  high: "High Potential",
  medium: "Medium Potential",
  low: "Low Potential",
};

export const potentialColor: Record<Potential, string> = {
  high: "var(--high)",
  medium: "var(--medium)",
  low: "var(--low)",
};

export const stats = [
  { label: "Business Categories", value: "10", sub: "Economic sectors indexed" },
  { label: "Available Regions", value: "24", sub: "States & regions covered" },
  { label: "AI Confidence", value: "94.2%", sub: "Model reliability score" },
  { label: "Data Sources", value: "18", sub: "Geospatial & economic feeds" },
];
