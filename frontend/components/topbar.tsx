"use client";

import { api } from "@/lib/api";
import { Loader2, RefreshCw, Search, Sparkles } from "lucide-react";
import { useRouter } from "next/navigation";
import { useState } from "react";

export function Topbar() {
  const router = useRouter();
  const [running, setRunning] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  async function runAnalysis() {
    setRunning(true);
    setMsg(null);
    try {
      const res = await api.runPipeline();
      setMsg(
        `Pipeline complete · ${res.opportunities ?? 0} opportunities · ${res.products ?? 0} products`
      );
      router.refresh();
    } catch {
      setMsg("Pipeline failed — is the backend running on :8000?");
    } finally {
      setRunning(false);
      setTimeout(() => setMsg(null), 6000);
    }
  }

  async function refresh() {
    setRefreshing(true);
    try {
      await api.collect();
      router.refresh();
    } finally {
      setRefreshing(false);
    }
  }

  return (
    <header className="sticky top-0 z-10 flex items-center gap-3 border-b border-line bg-white/80 px-6 py-3 backdrop-blur">
      <div className="relative flex-1 max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" />
        <input
          placeholder="Search signals, trends, products…"
          className="w-full rounded-lg border border-line bg-surface py-2 pl-9 pr-3 text-sm outline-none focus:border-ink/30"
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              const v = (e.target as HTMLInputElement).value;
              router.push(`/signals?q=${encodeURIComponent(v)}`);
            }
          }}
        />
      </div>

      {msg && <span className="hidden text-xs text-muted lg:inline">{msg}</span>}

      <button
        onClick={refresh}
        disabled={refreshing}
        className="inline-flex items-center gap-2 rounded-lg border border-line px-3 py-2 text-sm font-medium hover:bg-surface disabled:opacity-50"
      >
        {refreshing ? (
          <Loader2 className="h-4 w-4 animate-spin" />
        ) : (
          <RefreshCw className="h-4 w-4" />
        )}
        Refresh data
      </button>

      <button
        onClick={runAnalysis}
        disabled={running}
        className="inline-flex items-center gap-2 rounded-lg bg-ink px-3.5 py-2 text-sm font-medium text-white hover:bg-ink-soft disabled:opacity-60"
      >
        {running ? (
          <Loader2 className="h-4 w-4 animate-spin" />
        ) : (
          <Sparkles className="h-4 w-4" />
        )}
        Run AI analysis
      </button>
    </header>
  );
}
