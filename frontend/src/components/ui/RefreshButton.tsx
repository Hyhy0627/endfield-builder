"use client";

import { useRouter } from "next/navigation";
import { useTransition } from "react";

export default function RefreshButton() {
  const router = useRouter();
  const [pending, startTransition] = useTransition();

  return (
    <button
      type="button"
      disabled={pending}
      aria-busy={pending}
      onClick={() => startTransition(() => router.refresh())}
      className="inline-flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-md bg-[#ffda35] px-5 text-sm font-semibold text-zinc-950 hover:bg-[#ffcf00] focus-visible:outline-2 focus-visible:outline-offset-4 disabled:cursor-wait"
    >
      <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor"
        strokeWidth="2" className={`size-4 ${pending ? "motion-safe:animate-spin" : ""}`}>
        <path d="M20 11a8 8 0 1 0-2 6M20 4v7h-7" />
      </svg>
      {pending ? "Đang kiểm tra…" : "Kiểm tra lại"}
    </button>
  );
}
