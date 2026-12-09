"use client";

import Sparkline from "@/components/Sparkline";
import StatusMessage from "@/components/StatusMessage";
import { useApi } from "@/hooks/useApi";
import { api } from "@/lib/api";

const SERIES = [
  { code: "US10Y", label: "미국 10년" },
  { code: "US5Y", label: "미국 5년" },
  { code: "US3M", label: "미국 3개월" },
] as const;

export default function MacroRatesPanel() {
  const { data, error, loading } = useApi((signal) => api.rates(60, signal), "macro:rates");
  if (loading || error || !data?.length) {
    return <StatusMessage loading={loading} error={error} empty={!data?.length} emptyText="금리 데이터가 없습니다." />;
  }

  return (
    <div className="grid gap-3 sm:grid-cols-3">
      {SERIES.map((series) => {
        const points = data
          .filter((row) => row.series_code === series.code)
          .map((row) => ({ value: Number(row.value) }));
        const last = points.at(-1)?.value;
        return (
          <div key={series.code}>
            <p className="text-xs text-zinc-500">{series.label}</p>
            <p className="text-sm font-semibold tabular-nums">{last !== undefined ? `${last.toFixed(2)}%` : "-"}</p>
            <Sparkline points={points} color="#0f766e" />
          </div>
        );
      })}
    </div>
  );
}
