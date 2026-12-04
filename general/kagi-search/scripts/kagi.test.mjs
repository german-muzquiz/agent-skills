import assert from "node:assert/strict";
import test from "node:test";
import { run } from "./kagi.mjs";

const jsonResponse = (body, status = 200) => new Response(JSON.stringify(body), {
  status,
  headers: { "Content-Type": "application/json" },
});

test("search sends v1 Bearer request, preserves advanced options, and renders all result groups", async () => {
  const output = await run([
    "search", "postgres",
    "--options", JSON.stringify({ limit: 99, filters: { region: "DE" }, lens: { time_relative: "week" } }),
    "--limit", "2", "--extract", "1",
  ], {
    apiKey: "test-key",
    fetchImpl: async (url, init) => {
      assert.equal(url, "https://kagi.com/api/v1/search");
      assert.equal(init.method, "POST");
      assert.equal(init.headers.Authorization, "Bearer test-key");
      assert.deepEqual(JSON.parse(init.body), {
        query: "postgres", workflow: "search", format: "json", limit: 2,
        filters: { region: "DE" }, lens: { time_relative: "week" }, extract: { count: 1 },
      });
      return jsonResponse({ data: {
        search: [
          { title: "One", url: "https://example.com/one", snippet: "# Extracted content" },
          { title: "Two", url: "https://example.com/two", time: "2026-01-02" },
        ],
        news: [{ title: "News", url: "https://example.com/news" }],
        related_search: [],
      } });
    },
  });
  for (const text of ["One", "Two", "# Extracted content", "2026-01-02", "## news", "https://example.com/news"]) {
    assert.ok(output.includes(text), text);
  }
  assert.ok(!output.includes("related_search"));
});

test("batch extraction preserves successful pages and exposes partial failures", async () => {
  const output = await run(["extract", "https://example.com/one", "https://example.org/two", "--timeout", "3.5"], {
    apiKey: "test-key",
    fetchImpl: async (url, init) => {
      assert.equal(url, "https://kagi.com/api/v1/extract");
      assert.deepEqual(JSON.parse(init.body), {
        pages: [{ url: "https://example.com/one" }, { url: "https://example.org/two" }],
        format: "json", timeout: 3.5,
      });
      return jsonResponse({
        data: [
          { url: "https://example.com/one", markdown: "# Page one" },
          { url: "https://example.org/two", error: "Upstream timeout" },
        ],
        errors: [{ code: "extract.timeout", message: "Timed out", location: "pages[1]" }],
      });
    },
  });
  assert.match(output, /https:\/\/example.com\/one\n\n# Page one/);
  assert.match(output, /https:\/\/example.org\/two\n\nExtraction failed: Upstream timeout/);
  assert.match(output, /Warnings: extract.timeout: Timed out: pages\[1\]/);
});

test("invalid and unauthenticated requests fail before making paid calls", async () => {
  const fetchImpl = async () => assert.fail("Invalid request reached Kagi");
  const invalid = [
    ["search", ""], ["search", "a", "b"],
    ["search", "q", "--limit", "0"], ["search", "q", "--page", "11"],
    ["search", "q", "--workflow", "typo"], ["search", "q", "--extract", "11"],
    ["search", "q", "--options", "[]"], ["search", "q", "--options", '{"extract":{"count":0}}'],
    ["search", "q", "--timeout", "NaN"], ["search", "q", "--timeout", "-1"],
    ["extract"], ["extract", "http://example.com"], ["extract", "not-a-url"],
    ["extract", ...Array(11).fill("https://example.com")],
  ];
  for (const args of invalid) {
    await assert.rejects(run(args, { apiKey: "test-key", fetchImpl }), undefined, args.join(" "));
  }
  await assert.rejects(run(["search", "q"], { apiKey: "", fetchImpl }), /KAGI_API_KEY/);
});

test("HTTP, API, non-JSON, and network errors are surfaced without retrying", async () => {
  const failures = [
    [() => jsonResponse({ error: [{ code: "auth.invalid", message: "Invalid key" }] }, 401), /HTTP 401: auth.invalid: Invalid key/],
    [() => jsonResponse({ error: [{ code: "search.failed" }] }), /search.failed/],
    [() => new Response("Bad gateway", { status: 502 }), /non-JSON.*502/],
    [() => { throw new Error("offline"); }, /request failed: offline/],
  ];
  for (const [respond, expected] of failures) {
    let calls = 0;
    await assert.rejects(run(["search", "q"], {
      apiKey: "test-key",
      fetchImpl: async () => { calls++; return respond(); },
    }), expected);
    assert.equal(calls, 1);
  }
});

test("JSON mode preserves metadata and empty search results are explicit", async () => {
  const body = { meta: { trace: "trace-id" }, data: { search: [] } };
  const options = { apiKey: "test-key", fetchImpl: async () => jsonResponse(body) };
  assert.deepEqual(JSON.parse(await run(["search", "q", "--json"], options)), body);
  assert.equal(await run(["search", "q"], options), "No search results.");
});
