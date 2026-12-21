import { Suspense } from "react";
import { connection } from "next/server";
import RefreshButton from "@/components/ui/RefreshButton";
import { getHealth, type Health } from "@/lib/api";

const messages: Record<Health, string> = {
  healthy: "Hệ thống hoạt động bình thường",
  "database-down": "Mất kết nối PostgreSQL",
  offline: "Không thể kết nối FastAPI",
  timeout: "FastAPI không phản hồi sau 7 giây",
  invalid: "Phản hồi API không hợp lệ",
};

function Terrain() {
  return (
    <svg aria-hidden="true" viewBox="0 0 480 210" fill="none"
      className="absolute right-0 bottom-0 h-full opacity-20 sm:opacity-60 md:opacity-100">
      <defs>
        <pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse">
          <path d="M26 0H0V26" stroke="#ffffff22" />
        </pattern>
        <linearGradient id="ridge">
          <stop stopColor="#ffda35" stopOpacity="0" />
          <stop offset=".65" stopColor="#ffda35" />
          <stop offset="1" stopColor="#fff6b0" />
        </linearGradient>
      </defs>
      <rect width="480" height="210" fill="url(#grid)" />
      <circle cx="350" cy="80" r="46" fill="#ffda35" />
      <g stroke="url(#ridge)" strokeWidth="1">
        {Array.from({ length: 32 }, (_, i) => (
          <path key={i} fill={i === 0 ? "#1c1e20" : "none"}
            d={`M0 ${164 + i * 2} L108 ${116 + i * 4} L145 ${129 + i * 3}
              L${254 + i * 2} ${49 + i * 5} L310 ${94 + i * 4}
              L${340 - i * 3} ${83 + i * 5} L409 ${128 + i * 3}
              L480 ${90 + i * 4} ${i === 0 ? "V210H0Z" : ""}`} />
        ))}
      </g>
    </svg>
  );
}

const labels = {
  ok: ["Hoạt động", "bg-emerald-50 text-emerald-800"],
  down: ["Mất kết nối", "bg-red-50 text-red-800"],
  timeout: ["Quá thời gian chờ", "bg-amber-50 text-amber-900"],
  unknown: ["Chưa xác định", "bg-zinc-100 text-zinc-600"],
};

function Service({ name, status }: {
  name: "FastAPI" | "PostgreSQL";
  status: keyof typeof labels;
}) {
  const [label, color] = labels[status];
  return (
    <div className="flex items-center justify-between gap-2 px-4 py-6 sm:px-8">
      <dt className="flex items-center gap-3">
        <svg aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" fill="none"
          strokeWidth="1.7" className="hidden size-11 rounded-lg border border-zinc-200 p-2.5 sm:block">
          {name === "FastAPI" ? (
            <path d="M14 2 4 14h7l-1 8 10-12h-7z" />
          ) : (
            <>
              <ellipse cx="12" cy="5" rx="8" ry="3" />
              <path d="M4 5v14a8 3 0 0 0 16 0V5M4 12a8 3 0 0 0 16 0" />
            </>
          )}
        </svg>
        <span className="font-semibold">{name}
          <span className="block text-xs font-normal text-zinc-600">
            {name === "FastAPI" ? "Backend" : "Cơ sở dữ liệu"}
          </span>
        </span>
      </dt>
      <dd className={`flex items-center gap-2 rounded-full px-3 py-1.5 text-xs font-semibold sm:text-sm ${color}`}>
        <span className="size-2 rounded-full bg-current" />{label}
      </dd>
    </div>
  );
}

async function Status() {
  await connection();
  const state = await getHealth();
  const healthy = state === "healthy";
  const backend = healthy || state === "database-down" ? "ok"
    : state === "offline" ? "down" : state === "timeout" ? "timeout" : "unknown";
  const database = healthy ? "ok" : state === "database-down" ? "down" : "unknown";
  const checked = new Date().toLocaleTimeString("vi-VN", { timeZone: "Asia/Ho_Chi_Minh" });

  return (
    <>
      <div className="relative isolate flex min-h-48 flex-col justify-center overflow-hidden bg-[#1c1e20] px-5 py-8 text-white sm:px-8">
        <Terrain />
        <div className="relative max-w-md">
          <div className="flex items-center gap-2.5 font-mono text-xs tracking-widest">
            <span className={`size-2.5 rounded-full ${healthy ? "bg-emerald-400" : "bg-amber-400"}`} />
            {healthy ? "SẴN SÀNG" : "CẦN KIỂM TRA"}
          </div>
          <h2 className="my-3 text-2xl font-semibold tracking-tight sm:text-[26px]">{messages[state]}</h2>
          <p className="text-sm text-zinc-300">Kiểm tra lúc {checked} (UTC+7)</p>
        </div>
      </div>
      <dl className="divide-y divide-zinc-200">
        <Service name="FastAPI" status={backend} />
        <Service name="PostgreSQL" status={database} />
      </dl>
    </>
  );
}

export default function Home() {
  return (
    <div className="min-h-screen bg-[#f5f5f2] font-sans text-[#1c1e20]">
      <header className="border-b border-zinc-200 bg-white">
        <div className="mx-auto flex max-w-5xl items-center gap-3 px-5 py-5">
          <svg aria-hidden="true" width="34" height="34" viewBox="0 0 34 34">
            <path fill="#ffda35" d="M0 0h34v34H0z" />
            <path fill="currentColor" d="M5 25 16 7h7L12 25zm11 0 7-11 6 11z" />
          </svg>
          <span className="text-lg font-extrabold tracking-tight">ENDFIELD</span>
          <span className="border-l border-zinc-300 pl-3 text-sm text-zinc-600">Team Builder</span>
        </div>
      </header>
      <main className="mx-auto max-w-5xl px-5 py-12 md:py-20">
        <div className="mb-7 flex flex-wrap items-center justify-between gap-5">
          <h1 className="text-3xl font-bold tracking-tight md:text-4xl">Trạng thái hệ thống</h1>
          <RefreshButton />
        </div>
        <section aria-live="polite" aria-label="Kết quả kiểm tra" className="overflow-hidden rounded-xl border border-zinc-200 bg-white shadow-sm">
          <Suspense fallback={<p className="p-8">Đang kiểm tra kết nối…</p>}>
            <Status />
          </Suspense>
        </section>
        <p className="mt-5 font-mono text-xs text-zinc-600">GET /api/v1/health</p>
      </main>
    </div>
  );
}
