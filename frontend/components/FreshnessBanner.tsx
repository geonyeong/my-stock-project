"use client";

import { useApi } from "@/hooks/useApi";
import { api } from "@/lib/api";

export default function FreshnessBanner({ symbol }: { symbol?: string }) {
  const { data } = useApi((signal) => api.health(signal), "health:pipeline");
  if (!data) return null;

  const candleStale = symbol
    ? data.stale_candle_symbols.includes(symbol)
    : data.stale_candle_symbols.length > 0;
  const predStale = symbol
    ? data.stale_prediction_symbols.includes(symbol)
    : data.stale_prediction_symbols.length > 0;
  if (!candleStale && !predStale && data.ok) return null;

  const candleMsg = candleStale
    ? symbol
      ? `이 종목 일봉이 직전 거래일(${data.expected_session})이 아닙니다.`
      : `일봉이 오래된 종목: ${data.stale_candle_symbols.join(", ")}`
    : null;
  const predMsg = predStale
    ? symbol
      ? `이 종목 LightGBM 예측 기준일이 직전 거래일과 다릅니다.`
      : `예측이 오래된 종목: ${data.stale_prediction_symbols.join(", ")}`
    : null;

  return (
    <div className="rounded-lg border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900 dark:border-amber-700 dark:bg-amber-950 dark:text-amber-100">
      <p className="font-medium">데이터가 최신이 아닐 수 있습니다</p>
      <p className="mt-1 text-xs">기대 거래일 {data.expected_session}. collectors.prices.run 과 prediction.run_lightgbm 을 확인하세요.</p>
      {candleMsg && <p className="mt-1">{candleMsg}</p>}
      {predMsg && <p className="mt-1">{predMsg}</p>}
    </div>
  );
}
