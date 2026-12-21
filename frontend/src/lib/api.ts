export type Health = "healthy" | "database-down" | "offline" | "timeout" | "invalid";

export async function getHealth(): Promise<Health> {
  const origin = process.env.BACKEND_URL || "http://127.0.0.1:8000";
  const signal = AbortSignal.timeout(7000);
  try {
    const response = await fetch(new URL("/api/v1/health", origin), {
      cache: "no-store",
      redirect: "error",
      signal,
    });
    if (response.status !== 200 && response.status !== 503) return "invalid";

    const body = await response.json();
    if (response.status === 200 && body?.backend === "ok" && body?.database === "ok") {
      return "healthy";
    }
    if (
      response.status === 503 &&
      body?.code === "DATABASE_UNAVAILABLE" &&
      body?.details?.backend === "ok" &&
      body?.details?.database === "unavailable"
    ) {
      return "database-down";
    }
    return "invalid";
  } catch (error) {
    if (signal.aborted || (error instanceof Error && error.name === "TimeoutError")) {
      return "timeout";
    }
    return error instanceof SyntaxError ? "invalid" : "offline";
  }
}
