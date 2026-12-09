import FreshnessBanner from "@/components/FreshnessBanner";
import MacroRatesPanel from "@/components/MacroRatesPanel";
import StockList from "@/components/StockList";

export default function Home() {
  return (
    <main className="mx-auto w-full max-w-5xl px-6 py-10">
      <h1 className="text-2xl font-bold">종목 대시보드</h1>
      <p className="mt-1 text-sm text-zinc-500">
        관심 종목의 일봉, 실적 일정, 뉴스 감성, 모델 전망을 한 화면에서 확인합니다. 보유 종목은 루트 holdings.json 으로
        정렬합니다.
      </p>
      <div className="mt-6 flex flex-col gap-4">
        <FreshnessBanner />
        <section className="rounded-xl border border-zinc-200 p-4 dark:border-zinc-800">
          <h2 className="mb-3 text-sm font-semibold text-zinc-500">국채 금리</h2>
          <MacroRatesPanel />
        </section>
        <StockList />
      </div>
    </main>
  );
}
