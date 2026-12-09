"use client";

import Sparkline from "@/components/Sparkline";
import { useApi } from "@/hooks/useApi";
import { api } from "@/lib/api";

export default function SentimentSparkline({ symbol }: { symbol: string }) {
  const { data, loading, error } = useApi(
    (signal) => api.sentimentDaily(symbol, 60, signal),
    `sentiment-daily:${symbol}`,
  );
  if (loading || error || !data?.length) return null;
  const points = data.map((row) => ({ value: Number(row.sentiment_mean) }));
  const last = points.at(-1)?.value ?? 0;
  return (
    <div className="mt-3">
      <p className="mb-1 text-xs text-zinc-500">
        일별 평균 감성 (최근 {data.length}일) · 마지막 {last.toFixed(2)}
      </p>
      <Sparkline points={points} color={last >= 0 ? "#ef4444" : "#3b82f6"} />
    </div>
  );
}
