#!/usr/bin/env node
import { parseArgs } from "node:util";
import { pathToFileURL } from "node:url";

const BASE_URL = "https://kagi.com/api/v1";
const WORKFLOWS = ["search", "images", "videos", "news", "podcasts"];
const HELP = `Usage:
  node kagi.mjs search "query" [options]
  node kagi.mjs extract https://example.com/page [more URLs] [options]

Search options:
  --limit N        Maximum results, 1–1024 (default: 5)
  --workflow NAME search, images, videos, news, podcasts (default: search)
  --page N         Results page, 1–10
  --lens-id ID     Shared lens ID or URL
  --extract N     Extract content from 1–10 results (additional cost)
  --options JSON  Additional Kagi search request fields, e.g. lens or filters

Shared options:
  --timeout N     Kagi time budget in seconds (positive number)
  --json          Print the complete JSON response
  --help          Show this help

Requires KAGI_API_KEY. Extraction is billed separately from search.
`;

export async function run(args, { apiKey = process.env.KAGI_API_KEY, fetchImpl = fetch } = {}) {
  if (args.length === 0 || args[0] === "--help" || args[0] === "-h") return HELP;
  const [command, ...rest] = args;
  if (command !== "search" && command !== "extract") {
    throw new Error('Choose "search" or "extract". Use --help for usage.');
  }
  const { values, positionals } = parseArgs({
    args: rest,
    allowPositionals: true,
    options: {
      help: { type: "boolean", short: "h" },
      json: { type: "boolean" },
      timeout: { type: "string" },
      ...(command === "search" ? {
        limit: { type: "string" },
        workflow: { type: "string" },
        page: { type: "string" },
        "lens-id": { type: "string" },
        extract: { type: "string" },
        options: { type: "string" },
      } : {}),
    },
  });
  if (values.help) return HELP;
  const body = command === "search"
    ? searchRequest(positionals, values)
    : extractRequest(positionals);
  if (values.timeout !== undefined) body.timeout = Number(values.timeout);
  if (body.timeout !== undefined) positiveNumber(body.timeout, "timeout");
  if (!apiKey?.trim()) throw new Error("Set KAGI_API_KEY in the environment before using Kagi.");

  // Extraction has its own time budget in addition to the search time budget.
  const deadline = Math.max(120, (body.timeout ?? 0) + (body.extract?.timeout ?? 0) + 15);
  let response;
  try {
    response = await fetchImpl(`${BASE_URL}/${command}`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey.trim()}`,
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(deadline * 1000),
      redirect: "error",
    });
  } catch (error) {
    throw new Error(`Kagi request failed: ${error.message}`);
  }
  let result;
  try {
    result = await response.json();
  } catch {
    throw new Error(`Kagi returned a non-JSON response (HTTP ${response.status}).`);
  }
  if (!response.ok || result.error?.length) {
    const message = formatErrors(result.error ?? result.errors);
    throw new Error(`Kagi HTTP ${response.status}${message ? `: ${message}` : ""}`);
  }
  if (result.data === undefined || result.data === null) {
    throw new Error("Kagi response is missing data.");
  }
  if (values.json) return JSON.stringify(result, null, 2);
  return command === "search" ? formatSearch(result) : formatExtract(result);
}

function searchRequest(positionals, values) {
  if (positionals.length !== 1 || !positionals[0].trim()) {
    throw new Error('Provide one non-empty search query, quoted if it contains spaces.');
  }
  const extra = values.options === undefined ? {} : JSON.parse(values.options);
  requireObject(extra, "--options");
  // Query and response format belong to the CLI; advanced options cover API fields.
  const body = { workflow: "search", limit: 5, ...extra, query: positionals[0], format: "json" };
  if (values.workflow !== undefined) body.workflow = values.workflow;
  if (values.limit !== undefined) body.limit = Number(values.limit);
  if (values.page !== undefined) body.page = Number(values.page);
  if (values["lens-id"] !== undefined) body.lens_id = values["lens-id"];
  if (values.extract !== undefined) body.extract = { ...body.extract, count: Number(values.extract) };
  if (!WORKFLOWS.includes(body.workflow)) throw new Error(`workflow must be one of: ${WORKFLOWS.join(", ")}.`);
  integerInRange(body.limit, "limit", 1, 1024);
  if (body.page !== undefined) integerInRange(body.page, "page", 1, 10);
  if (body.extract !== undefined) {
    requireObject(body.extract, "extract");
    integerInRange(body.extract.count, "extract.count", 1, 10);
    if (body.extract.timeout !== undefined) positiveNumber(body.extract.timeout, "extract.timeout");
  }
  return body;
}

function extractRequest(urls) {
  integerInRange(urls.length, "number of URLs", 1, 10);
  for (const value of urls) {
    let url;
    try { url = new URL(value); } catch { throw new Error(`Invalid URL: ${value}`); }
    if (url.protocol !== "https:" || !url.hostname || url.username || url.password) {
      throw new Error(`Use an HTTPS URL without embedded credentials: ${value}`);
    }
  }
  return { pages: urls.map((url) => ({ url })), format: "json" };
}

function formatSearch(result) {
  requireObject(result.data, "search response data");
  const sections = [];
  for (const [group, items] of Object.entries(result.data)) {
    if (!Array.isArray(items) || items.length === 0) continue;
    sections.push(`## ${group}\n\n${items.map((item, index) => {
      const lines = [`### ${index + 1}. ${item.title ?? item.props?.question ?? group}`];
      if (item.url) lines.push(item.url);
      if (item.time) lines.push(`Date: ${item.time}`);
      if (item.snippet) lines.push(item.snippet);
      if (item.image?.url) lines.push(`Image: ${item.image.url}`);
      if (item.props && Object.keys(item.props).length) lines.push(`Metadata: ${JSON.stringify(item.props)}`);
      return lines.join("\n\n");
    }).join("\n\n")}`);
  }
  if (!sections.length) sections.push("No search results.");
  const warnings = formatErrors(result.errors);
  if (warnings) sections.push(`Warnings: ${warnings}`);
  return sections.join("\n\n");
}

function formatExtract(result) {
  if (!Array.isArray(result.data)) throw new Error("Expected an array of extracted pages.");
  const sections = result.data.map((page) => {
    const content = page.error ? `Extraction failed: ${page.error}` : (page.markdown ?? "No content returned.");
    return `## ${page.url}\n\n${content}`;
  });
  const warnings = formatErrors(result.errors);
  if (warnings) sections.push(`Warnings: ${warnings}`);
  return sections.join("\n\n") || "No extracted pages.";
}

function formatErrors(errors) {
  if (!errors) return "";
  if (!Array.isArray(errors)) return typeof errors === "string" ? errors : JSON.stringify(errors);
  return errors.map((error) => [error.code, error.message, error.location].filter(Boolean).join(": ")).join("; ");
}

function requireObject(value, name) {
  if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error(`${name} must be a JSON object.`);
}

function integerInRange(value, name, min, max) {
  if (!Number.isInteger(value) || value < min || value > max) {
    throw new Error(`${name} must be an integer between ${min} and ${max}.`);
  }
}

function positiveNumber(value, name) {
  if (typeof value !== "number" || !Number.isFinite(value) || value <= 0) {
    throw new Error(`${name} must be a positive number.`);
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  run(process.argv.slice(2)).then(
    (output) => console.log(output),
    (error) => {
      console.error(`Error: ${error.message}`);
      process.exitCode = 1;
    },
  );
}
