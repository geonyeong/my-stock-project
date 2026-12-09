"use client";

import Link from "next/link";

import StatusMessage from "@/components/StatusMessage";
import { useApi } from "@/hooks/useApi";
import { api } from "@/lib/api";
import { calendarDaysUntil } from "@/lib/calendar";
import { formatDate, formatPercent, formatPrice, formatRate, rateColor } from "@/lib/format";
import type { DashboardItem, Direction, LiveScore } from "@/lib/types";

const DIRECTION_TEXT: Record<Direction, string> = { up: "상승", down: "하락", flat: "중립" };
const DIRECTION_STYLE: Record<Direction, string> = {
  up: "text-red-500",
  down: "text-blue-500",
  flat: "text-zinc-500",
};

function LiveScoreLine({ score }: { score: LiveScore }) {
  if (score.n_directional === 0) {
    return <p className="text-sm text-zinc-500">목표일이 지난 LightGBM 예측이 아직 없어 실전 성적을 계산하지 못했습니다.</p>;
  }
  return (
    <p className="text-sm text-zinc-600 dark:text-zinc-400">
      실전 적중률 {formatPercent(score.hit_rate)} ({score.n_directional}건)
      {score.confident_hit_rate !== null && (
        <>
          {" "}
          · 확신 구간 {formatPercent(score.confident_hit_rate)} ({score.confident_n}건)
        </>
      )}
      {score.brier !== null && <> · Brier {score.brier.toFixed(3)}</>}
    </p>
  );
}

function StockCard({ item }: { item: DashboardItem }) {
  const days = item.next_earnings ? calendarDaysUntil(item.next_earnings) : null;
  return (
    <li>
      <Link
        href={`/stocks/${encodeURIComponent(item.symbol)}`}
        className="block rounded-xl border border-zinc-200 p-4 transition hover:border-zinc-400 hover:shadow-sm dark:border-zinc-800 dark:hover:border-zinc-600"
      >
        <div className="flex items-baseline justify-between gap-2">
          <span className="font-semibold">
            {item.name}
            {item.is_holding && <span className="ml-2 text-xs font-medium text-teal-700 dark:text-teal-400">보유</span>}
          </span>
          <span className="font-mono text-xs text-zinc-500">{item.symbol}</span>
        </div>
        <div className="mt-2 flex flex-wrap gap-2 text-xs text-zinc-500">
          <span className="rounded bg-zinc-100 px-1.5 py-0.5 dark:bg-zinc-800">{item.market}</span>
          {item.sector && <span className="rounded bg-zinc-100 px-1.5 py-0.5 dark:bg-zinc-800">{item.sector}</span>}
          {item.candle_stale && (
            <span className="rounded bg-amber-100 px-1.5 py-0.5 text-amber-800 dark:bg-amber-950 dark:text-amber-200">일봉 지연</span>
          )}
        </div>
        <div className="mt-3 flex items-end justify-between gap-2">
          <div className="tabular-nums">
            <p className="text-lg font-semibold">{formatPrice(item.close_price)}</p>
            <p className={`text-sm ${rateColor(item.flctu_rate)}`}>{formatRate(item.flctu_rate)}</p>
          </div>
          {item.direction_signal && (
            <div className="text-right text-sm">
              <p className={`font-medium ${DIRECTION_STYLE[item.direction_signal]}`}>
                {DIRECTION_TEXT[item.direction_signal]}
              </p>
              {item.win_probability !== null && (
                <p className="text-xs text-zinc-500">{formatPercent(item.win_probability)}</p>
              )}
            </div>
          )}
        </div>
        {item.news_tone_5d !== null && (
          <p className="mt-2 text-xs text-zinc-500">뉴스 톤 5일 {Number(item.news_tone_5d).toFixed(2)}</p>
        )}
        {item.next_earnings && days !== null && (
          <p className={`mt-2 text-xs ${days <= 14 ? "font-medium text-amber-700 dark:text-amber-400" : "text-zinc-500"}`}>
            다음 실적 {formatDate(item.next_earnings)}
            {days <= 14 && ` · ${days === 0 ? "오늘" : `${days}일 후`}`}
          </p>
        )}
      </Link>
    </li>
  );
}

export default function StockList() {
  const { data, error, loading } = useApi((signal) => api.dashboard(signal), "dashboard:summary");

  if (loading || error || !data?.items.length) {
    return (
      <StatusMessage
        loading={loading}
        error={error}
        empty={!data?.items.length}
        emptyText="등록된 종목이 없습니다. 백엔드에서 scripts.seed_stocks 를 실행하세요."
      />
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="rounded-xl border border-zinc-200 p-4 dark:border-zinc-800">
        <h2 className="text-sm font-semibold text-zinc-500">야간 배치 실전 성적</h2>
        <p className="mt-1 text-xs text-zinc-500">기대 거래일 {data.expected_session}. 목표일이 지난 LightGBM 방향만 집계합니다.</p>
        <div className="mt-2">
          <LiveScoreLine score={data.live_score} />
        </div>
      </div>
      <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {data.items.map((item) => (
          <StockCard key={item.symbol} item={item} />
        ))}
      </ul>
    </div>
  );
}
