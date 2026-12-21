import { execFileSync, spawn, type ChildProcess } from "node:child_process";
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { expect, test, type Locator, type Page } from "@playwright/test";

const FRONTEND_DIR = path.resolve(__dirname, "..");
const REPO_ROOT = path.resolve(FRONTEND_DIR, "..");
const BACKEND_DIR = path.join(REPO_ROOT, "backend");
const COMPOSE_FILE = path.join(REPO_ROOT, "docker-compose.yml");

// Môi trường test riêng hoàn toàn cô lập khỏi stack dev (5432 / 8000 / 3000 và volume a9e_pgdata)
const COMPOSE_PROJECT = "a9e-e2e";
const POSTGRES_PORT = process.env.E2E_POSTGRES_PORT || "55432";
const BACKEND_PORT = process.env.E2E_BACKEND_PORT || "18000";
const FRONTEND_PORT = process.env.E2E_FRONTEND_PORT || "13000";
const BACKEND_URL = `http://127.0.0.1:${BACKEND_PORT}`;
const FRONTEND_URL = `http://127.0.0.1:${FRONTEND_PORT}`;

const TEST_ENV: NodeJS.ProcessEnv = {
  ...process.env,
  POSTGRES_DB: "endfield_e2e",
  POSTGRES_USER: "endfield_e2e",
  POSTGRES_PORT,
  POSTGRES_PASSWORD: crypto.randomBytes(16).toString("hex"),
  BACKEND_URL,
};

function findBackendPython(): string {
  const candidates =
    process.platform === "win32"
      ? [path.join(BACKEND_DIR, ".venv", "Scripts", "python.exe")]
      : [path.join(BACKEND_DIR, ".venv", "bin", "python")];

  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) return candidate;
  }
  throw new Error(`Không tìm thấy Python venv của backend tại: ${candidates.join(", ")}`);
}

function runCompose(args: string[]): string {
  return execFileSync(
    "docker",
    ["compose", "-p", COMPOSE_PROJECT, "-f", COMPOSE_FILE, ...args],
    {
      cwd: REPO_ROOT,
      env: TEST_ENV,
      encoding: "utf-8",
      stdio: ["ignore", "pipe", "pipe"],
    },
  ).trim();
}

function killProcessTree(proc: ChildProcess | null): void {
  if (!proc || proc.pid === undefined || proc.exitCode !== null) return;
  try {
    if (process.platform === "win32") {
      execFileSync("taskkill", ["/PID", String(proc.pid), "/T", "/F"], {
        stdio: "ignore",
      });
    } else {
      proc.kill("SIGTERM");
    }
  } catch {
    // Tiến trình có thể đã kết thúc trước khi taskkill chạy
  }
}

async function waitForHttpStatus(
  url: string,
  expectedStatus: number,
  timeoutMs = 30_000,
): Promise<void> {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const response = await fetch(url, { cache: "no-store" });
      if (response.status === expectedStatus) return;
    } catch {
      // Dịch vụ đang khởi động
    }
    await new Promise((resolve) => setTimeout(resolve, 400));
  }
  throw new Error(`Hết thời gian chờ ${url} trả về HTTP ${expectedStatus}`);
}

async function waitForDbHealthy(timeoutMs = 30_000): Promise<void> {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const health = runCompose(["ps", "--format", "{{.Health}}", "db"]);
      if (health === "healthy") return;
    } catch {
      // Container đang khởi động lại
    }
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
  throw new Error("Hết thời gian chờ container PostgreSQL E2E đạt trạng thái healthy");
}

function serviceRow(page: Page, name: "FastAPI" | "PostgreSQL"): Locator {
  return page.locator("dl > div").filter({ hasText: name });
}

test.describe.serial("Phase 1 E2E — Next.js → FastAPI → PostgreSQL (môi trường riêng)", () => {
  let backendProc: ChildProcess | null = null;
  let frontendProc: ChildProcess | null = null;
  let sharedPage: Page;
  let expectedHead: string;

  test.beforeAll(async ({ browser }) => {
    // Dọn môi trường test cũ (nếu tồn tại) để đảm bảo khởi đầu sạch
    try {
      runCompose(["down", "-v"]);
    } catch {
      // Bỏ qua nếu stack a9e-e2e chưa tồn tại
    }

    // 1. Dựng PostgreSQL 17 riêng cho E2E
    runCompose(["up", "-d", "--wait"]);

    // 2. Chạy Alembic upgrade head trên DB E2E riêng
    const backendPython = findBackendPython();
    // Lấy kỳ vọng từ các file migration, độc lập với dữ liệu trong volume E2E.
    const readHead = [
      "from alembic.config import Config",
      "from alembic.script import ScriptDirectory",
      "scripts = ScriptDirectory.from_config(Config('alembic.ini'))",
      "print(scripts.get_current_head() or '')",
    ].join("\n");
    expectedHead = execFileSync(backendPython, ["-c", readHead], {
      cwd: BACKEND_DIR,
      env: TEST_ENV,
      encoding: "utf8",
    }).trim();
    expect(expectedHead, "Không tìm thấy revision head trong thư mục migration").not.toBe("");

    execFileSync(backendPython, ["-m", "alembic", "upgrade", "head"], {
      cwd: BACKEND_DIR,
      env: TEST_ENV,
      stdio: "pipe",
    });

    // 3. Khởi động FastAPI riêng trên cổng E2E
    backendProc = spawn(
      backendPython,
      ["-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", BACKEND_PORT],
      {
        cwd: BACKEND_DIR,
        env: TEST_ENV,
        stdio: "ignore",
      },
    );
    await waitForHttpStatus(`${BACKEND_URL}/api/v1/health`, 200);

    // 4. Đảm bảo đã có bản build Next.js rồi chạy Next.js riêng trên cổng E2E
    const buildIdPath = path.join(FRONTEND_DIR, ".next", "BUILD_ID");
    if (!fs.existsSync(buildIdPath)) {
      const npmCmd = process.platform === "win32" ? "npm.cmd" : "npm";
      execFileSync(npmCmd, ["run", "build"], {
        cwd: FRONTEND_DIR,
        env: TEST_ENV,
        stdio: "pipe",
      });
    }

    const nextBin = path.join(FRONTEND_DIR, "node_modules", "next", "dist", "bin", "next");
    frontendProc = spawn(
      process.execPath,
      [nextBin, "start", "-H", "127.0.0.1", "-p", FRONTEND_PORT],
      {
        cwd: FRONTEND_DIR,
        env: TEST_ENV,
        stdio: "ignore",
      },
    );
    await waitForHttpStatus(FRONTEND_URL, 200);

    sharedPage = await browser.newPage();
  });

  test.afterAll(async () => {
    if (sharedPage && !sharedPage.isClosed()) {
      await sharedPage.close();
    }
    killProcessTree(frontendProc);
    killProcessTree(backendProc);
    try {
      runCompose(["down", "-v"]);
    } catch {
      // Đảm bảo dọn sạch container/network/volume riêng của E2E
    }
  });

  test("1.4–1.6: hợp đồng FastAPI /health 200, /docs và chuẩn lỗi 404 JSON", async ({
    request,
  }) => {
    const healthRes = await request.get(`${BACKEND_URL}/api/v1/health`);
    expect(healthRes.status()).toBe(200);
    expect(healthRes.headers()["cache-control"]).toBe("no-store");
    expect(await healthRes.json()).toEqual({ backend: "ok", database: "ok" });

    const docsRes = await request.get(`${BACKEND_URL}/docs`);
    expect(docsRes.status()).toBe(200);
    expect(docsRes.headers()["content-type"]).toContain("text/html");

    const notFoundRes = await request.get(`${BACKEND_URL}/api/v1/khong-ton-tai`);
    expect(notFoundRes.status()).toBe(404);
    expect(await notFoundRes.json()).toEqual({
      code: "NOT_FOUND",
      message: "Not Found",
      details: null,
    });
  });

  test("1.9: trang chủ hiển thị hoạt động bình thường và bấm Kiểm tra lại không reload cứng", async () => {
    await sharedPage.goto(FRONTEND_URL, { waitUntil: "networkidle" });

    await expect(
      sharedPage.getByRole("heading", { name: "Trạng thái hệ thống" }),
    ).toBeVisible();
    await expect(sharedPage.getByText("SẴN SÀNG")).toBeVisible();
    await expect(
      sharedPage.getByRole("heading", { name: "Hệ thống hoạt động bình thường" }),
    ).toBeVisible();
    await expect(serviceRow(sharedPage, "FastAPI")).toContainText("Hoạt động");
    await expect(serviceRow(sharedPage, "PostgreSQL")).toContainText("Hoạt động");

    // Gắn dấu trong bộ nhớ trang để chứng minh router.refresh() không reload cứng trình duyệt
    await sharedPage.evaluate(() => {
      (window as Window & { __e2eSoftRefreshMarker?: string }).__e2eSoftRefreshMarker =
        "preserved";
    });

    const refreshBtn = sharedPage.getByRole("button", { name: "Kiểm tra lại" });
    await expect(refreshBtn).toBeEnabled();
    await refreshBtn.click();

    await expect(refreshBtn).toBeEnabled();
    await expect(
      sharedPage.getByRole("heading", { name: "Hệ thống hoạt động bình thường" }),
    ).toBeVisible();
    const marker = await sharedPage.evaluate(
      () => (window as Window & { __e2eSoftRefreshMarker?: string }).__e2eSoftRefreshMarker,
    );
    expect(marker).toBe("preserved");
  });

  test("1.5 + 1.9: tắt PostgreSQL không restart backend → 503 an toàn và bấm Kiểm tra lại cập nhật UI", async ({
    request,
  }) => {
    runCompose(["stop", "db"]);

    const healthDown = await request.get(`${BACKEND_URL}/api/v1/health`);
    expect(healthDown.status()).toBe(503);
    expect(healthDown.headers()["cache-control"]).toBe("no-store");
    expect(await healthDown.json()).toEqual({
      code: "DATABASE_UNAVAILABLE",
      message: "Không thể kết nối PostgreSQL.",
      details: { backend: "ok", database: "unavailable" },
    });

    await sharedPage.getByRole("button", { name: "Kiểm tra lại" }).click();

    await expect(sharedPage.getByText("CẦN KIỂM TRA")).toBeVisible();
    await expect(
      sharedPage.getByRole("heading", { name: "Mất kết nối PostgreSQL" }),
    ).toBeVisible();
    await expect(serviceRow(sharedPage, "FastAPI")).toContainText("Hoạt động");
    await expect(serviceRow(sharedPage, "PostgreSQL")).toContainText("Mất kết nối");
  });

  test("1.3 + 1.5 + 1.9: bật lại PostgreSQL giữ nguyên dữ liệu volume và tự phục hồi 200 + UI", async ({
    request,
  }) => {
    runCompose(["start", "db"]);
    await waitForDbHealthy();

    // Xác minh revision Alembic vẫn được giữ trong volume sau chu kỳ stop/start
    const revision = runCompose([
      "exec",
      "-T",
      "db",
      "psql",
      "-t",
      "-A",
      "-U",
      "endfield_e2e",
      "-d",
      "endfield_e2e",
      "-c",
      "SELECT version_num FROM alembic_version;",
    ]);
    expect(revision).toBe(expectedHead);

    const healthRecovered = await request.get(`${BACKEND_URL}/api/v1/health`);
    expect(healthRecovered.status()).toBe(200);
    expect(healthRecovered.headers()["cache-control"]).toBe("no-store");
    expect(await healthRecovered.json()).toEqual({ backend: "ok", database: "ok" });

    await sharedPage.getByRole("button", { name: "Kiểm tra lại" }).click();

    await expect(sharedPage.getByText("SẴN SÀNG")).toBeVisible();
    await expect(
      sharedPage.getByRole("heading", { name: "Hệ thống hoạt động bình thường" }),
    ).toBeVisible();
    await expect(serviceRow(sharedPage, "FastAPI")).toContainText("Hoạt động");
    await expect(serviceRow(sharedPage, "PostgreSQL")).toContainText("Hoạt động");
  });

  test("1.9: tắt FastAPI → bấm Kiểm tra lại không làm sập trang và hiển thị đúng trạng thái", async () => {
    killProcessTree(backendProc);
    backendProc = null;

    await sharedPage.getByRole("button", { name: "Kiểm tra lại" }).click();

    await expect(sharedPage.getByText("CẦN KIỂM TRA")).toBeVisible();
    await expect(
      sharedPage.getByRole("heading", { name: "Không thể kết nối FastAPI" }),
    ).toBeVisible();
    await expect(serviceRow(sharedPage, "FastAPI")).toContainText("Mất kết nối");
    await expect(serviceRow(sharedPage, "PostgreSQL")).toContainText("Chưa xác định");
  });
});
