import assert from "node:assert/strict";
import { test } from "node:test";
import { getHealth } from "./api.ts";

test("GET uses the server URL and bypasses the cache", async (t) => {
  const previous = process.env.BACKEND_URL;
  process.env.BACKEND_URL = "http://localhost:8765/";
  t.after(() => {
    if (previous === undefined) delete process.env.BACKEND_URL;
    else process.env.BACKEND_URL = previous;
  });
  const fetch = t.mock.method(globalThis, "fetch", async () =>
    Response.json({ backend: "ok", database: "ok" }),
  );
  assert.equal(await getHealth(), "healthy");
  const [url, options] = fetch.mock.calls[0].arguments;
  assert.equal(url.href, "http://localhost:8765/api/v1/health");
  assert.equal(options.method ?? "GET", "GET");
  assert.equal(options.cache, "no-store");
  assert.ok(options.signal instanceof AbortSignal);
});

test("503 distinguishes a working API from an unavailable database", async (t) => {
  t.mock.method(globalThis, "fetch", async () =>
    Response.json({
      code: "DATABASE_UNAVAILABLE",
      message: "Không thể kết nối PostgreSQL.",
      details: { backend: "ok", database: "unavailable" },
    }, { status: 503 }),
  );
  assert.equal(await getHealth(), "database-down");
});

for (const [name, response] of [
  ["unexpected HTTP error", new Response("private error", { status: 500 })],
  ["unrecognized 503", Response.json({}, { status: 503 })],
  ["bad JSON", new Response("private details")],
  ["missing database status", Response.json({ backend: "ok" })],
]) {
  test(name, async (t) => {
    t.mock.method(globalThis, "fetch", async () => response);
    assert.equal(await getHealth(), "invalid");
  });
}

for (const [state, error] of [
  ["offline", new TypeError("private address")],
  ["timeout", new DOMException("private details", "TimeoutError")],
]) {
  test(state, async (t) => {
    t.mock.method(globalThis, "fetch", async () => { throw error; });
    assert.equal(await getHealth(), state);
  });
}
