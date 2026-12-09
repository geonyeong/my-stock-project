interface SparkPoint {
  value: number;
}

export default function Sparkline({
  points,
  color = "#71717a",
  width = 160,
  height = 36,
}: {
  points: SparkPoint[];
  color?: string;
  width?: number;
  height?: number;
}) {
  if (points.length < 2) return <p className="text-xs text-zinc-500">시계열이 부족합니다.</p>;
  const values = points.map((p) => p.value);
  const min = Math.min(...values);
  const max = Math.max(...values);
  const span = max - min || 1;
  const path = points
    .map((p, i) => {
      const x = (i / (points.length - 1)) * width;
      const y = height - ((p.value - min) / span) * (height - 4) - 2;
      return `${i === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="h-9 w-40" role="img" aria-label="스파크라인">
      <path d={path} fill="none" stroke={color} strokeWidth={1.5} />
    </svg>
  );
}
