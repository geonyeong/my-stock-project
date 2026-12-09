import type {
  ApiResponse,
  Candle,
  DashboardSummary,
  EarningsEvent,
  LiveScore,
  NewsItem,
  PipelineStatus,
  Prediction,
  RatePoint,
  SentimentDay,
  Stock,
} from "./types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export class ApiError extends Error {}

async function request<T>(path: string, signal?: AbortSignal): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_BASE_URL}${path}`, { signal, cache: "no-store" });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") throw err;
    throw new ApiError("API 서버에 연결할 수 없습니다.");
  }

  const body = (await res.json().catch(() => null)) as ApiResponse<T> | null;
  if (!body || !body.success || body.data === null) {
    throw new ApiError(body?.error ?? "데이터를 불러오지 못했습니다.");
  }
  return body.data;
}

export const api = {
  health: (signal?: AbortSignal) => request<PipelineStatus>("/health", signal),
  dashboard: (signal?: AbortSignal) => request<DashboardSummary>("/dashboard/summary", signal),
  stocks: (signal?: AbortSignal) => request<Stock[]>("/stocks", signal),
  stock: (symbol: string, signal?: AbortSignal) =>
    request<Stock>(`/stocks/${encodeURIComponent(symbol)}`, signal),
  candles: (symbol: string, limit = 120, signal?: AbortSignal) =>
    request<Candle[]>(`/stocks/${encodeURIComponent(symbol)}/candles?limit=${limit}`, signal),
  news: (symbol: string, limit = 30, signal?: AbortSignal) =>
    request<NewsItem[]>(`/news?symbol=${encodeURIComponent(symbol)}&limit=${limit}`, signal),
  sentimentDaily: (symbol: string, days = 60, signal?: AbortSignal) =>
    request<SentimentDay[]>(
      `/news/sentiment-daily?symbol=${encodeURIComponent(symbol)}&days=${days}`,
      signal,
    ),
  predictions: (symbol: string, signal?: AbortSignal) =>
    request<Prediction[]>(`/predictions/${encodeURIComponent(symbol)}`, signal),
  predictionScore: (symbol?: string, signal?: AbortSignal) => {
    const query = symbol ? `?symbol=${encodeURIComponent(symbol)}` : "";
    return request<LiveScore>(`/predictions/score${query}`, signal);
  },
  earnings: (symbol: string, signal?: AbortSignal) =>
    request<EarningsEvent[]>(`/stocks/${encodeURIComponent(symbol)}/earnings`, signal),
  upcomingEarnings: (signal?: AbortSignal) => request<EarningsEvent[]>("/earnings/upcoming", signal),
  holidays: (signal?: AbortSignal) => request<string[]>("/calendar/holidays", signal),
  rates: (limit = 90, signal?: AbortSignal) => request<RatePoint[]>(`/macro/rates?limit=${limit}`, signal),
};
