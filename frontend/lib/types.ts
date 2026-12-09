// 백엔드는 Decimal 값을 문자열로 직렬화한다.
export type DecimalString = string;

export interface ApiResponse<T> {
  success: boolean;
  data: T | null;
  error: string | null;
}

export interface Stock {
  symbol: string;
  name: string;
  market: string;
  sector: string | null;
  is_active: boolean;
}

export interface Candle {
  time: string;
  open_price: DecimalString;
  high_price: DecimalString;
  low_price: DecimalString;
  close_price: DecimalString;
  volume: number;
  trading_value: DecimalString | null;
  flctu_rate: DecimalString | null;
}

export type Direction = "up" | "down" | "flat";

export interface WalkForward {
  accuracy: number;
  baseline_accuracy: number;
  confident_n?: number;
  confident_accuracy?: number | null;
  test_start: string;
  test_end: string;
}

export interface Prediction {
  time: string;
  target_date: string;
  model_name: string;
  direction_signal: Direction;
  win_probability: DecimalString | null;
  predicted_close: DecimalString | null;
  upper_bound: DecimalString | null;
  lower_bound: DecimalString | null;
  evaluation: WalkForward | null;
}

export interface LiveScore {
  model_name: string;
  symbol: string | null;
  n_settled: number;
  n_directional: number;
  hit_rate: number | null;
  confident_n: number;
  confident_hit_rate: number | null;
  brier: number | null;
}

export interface PipelineStatus {
  status: string;
  database: string;
  expected_session: string;
  latest_rate_day: string | null;
  candles: Record<string, string>;
  predictions: Record<string, string>;
  news: Record<string, string>;
  stale_candle_symbols: string[];
  stale_prediction_symbols: string[];
  ok: boolean;
}

export interface DashboardItem {
  symbol: string;
  name: string;
  market: string;
  sector: string | null;
  is_holding: boolean;
  close_price: DecimalString | null;
  flctu_rate: DecimalString | null;
  candle_day: string | null;
  candle_stale: boolean;
  direction_signal: Direction | null;
  win_probability: DecimalString | null;
  target_date: string | null;
  prediction_time: string | null;
  news_tone_5d: DecimalString | null;
  next_earnings: string | null;
}

export interface DashboardSummary {
  expected_session: string;
  items: DashboardItem[];
  live_score: LiveScore;
}

export type SentimentLabel = "positive" | "negative" | "neutral";

export interface EarningsEvent {
  time: string;
  symbol: string;
  eps_estimate: DecimalString | null;
  eps_reported: DecimalString | null;
  surprise_pct: DecimalString | null;
}

export interface NewsItem {
  time: string;
  symbol: string | null;
  source: string;
  title: string;
  url: string | null;
  sentiment_label: SentimentLabel;
  sentiment_score: DecimalString;
  impact_score: DecimalString | null;
  summary: string | null;
}

export interface SentimentDay {
  day: string;
  sentiment_mean: DecimalString;
  news_count: number;
}

export interface RatePoint {
  time: string;
  series_code: string;
  value: DecimalString;
}
