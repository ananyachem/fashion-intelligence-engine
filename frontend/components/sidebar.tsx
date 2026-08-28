"use client";

import { cn } from "@/lib/utils";
import {
  Boxes,
  GitFork,
  LayoutDashboard,
  Radio,
  Settings,
  Shirt,
  Sparkles,
  Target,
  TrendingUp,
} from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
  { href: "/trends", label: "Trends", icon: TrendingUp },
  { href: "/insights", label: "Insights", icon: Sparkles },
  { href: "/signals", label: "Signals", icon: Radio },
  { href: "/graph", label: "Knowledge Graph", icon: GitFork },
  { href: "/opportunities", label: "Opportunities", icon: Target },
  { href: "/products", label: "Designs", icon: Shirt },
  { href: "/competitors", label: "Competitors", icon: Boxes },
  { href: "/settings", label: "Settings", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();
  return (
    <aside className="hidden w-60 shrink-0 flex-col border-r border-line bg-surface px-3 py-5 md:flex">
      <div className="mb-7 flex items-center gap-2 px-2">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-ink text-white">
          <Sparkles className="h-4 w-4" />
        </div>
        <div className="leading-tight">
          <div className="text-sm font-semibold">dangocloset</div>
          <div className="text-[11px] text-muted">Trend → Design Studio</div>
        </div>
      </div>
      <nav className="flex flex-col gap-0.5">
        {NAV.map(({ href, label, icon: Icon }) => {
          const active = href === "/" ? pathname === "/" : pathname.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors",
                active
                  ? "bg-white font-medium text-ink shadow-card"
                  : "text-muted hover:bg-white/70 hover:text-ink"
              )}
            >
              <Icon className="h-4 w-4" />
              {label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
