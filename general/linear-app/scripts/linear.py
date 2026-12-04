#!/usr/bin/env python3
"""Small, dependency-free Linear GraphQL client for agents (Python 3.10+)."""

import argparse
import json
import mimetypes
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

API_URL = "https://api.linear.app/graphql"
MAX_FILE_SIZE = 100 * 1024 * 1024
TYPE_REF = "kind name"
for _ in range(8):
    TYPE_REF = "kind name ofType { " + TYPE_REF + " }"
TYPE_QUERY = """query LinearApp($name: String!) {
  __type(name: $name) {
    name kind description
    fields(includeDeprecated: true) {
      name description isDeprecated deprecationReason
      args { name description defaultValue type { REF } }
      type { REF }
    }
    inputFields { name description defaultValue type { REF } }
    enumValues(includeDeprecated: true) { name description }
    possibleTypes { name }
  }
}""".replace("REF", TYPE_REF)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("whoami", help="Show authenticated person and workspace")
    schema = sub.add_parser("schema", help="Inspect live fields, arguments, input types or enums")
    schema.add_argument("type", help="Query, Mutation, IssueUpdateInput, etc.")
    schema.add_argument("--match", default="", help="Case-insensitive name substring")
    for command in ("query", "mutate"):
        p = sub.add_parser(command, help="Call one GraphQL root field")
        p.add_argument("field")
        args = p.add_mutually_exclusive_group()
        args.add_argument("--args", default="{}", help="JSON object of field arguments")
        args.add_argument("--args-file", help="JSON file, or - for stdin")
        p.add_argument("--text", nargs=2, action="append", default=[], metavar=("PATH", "FILE"),
                       help="Set a dotted argument path from a UTF-8 file; repeatable")
        p.add_argument("--select", default="", help="GraphQL fields, without outer braces")
        p.add_argument("--dry-run", action="store_true", help="Inspect schema and print request only")
        if command == "mutate":
            p.add_argument("--write", action="store_true", help="Explicitly permit this mutation")
        else:
            p.add_argument("--all", action="store_true", help="Collect all root connection nodes")
            p.add_argument("--max-pages", type=positive_int, default=100)
    upload = sub.add_parser("upload", help="Upload a private file; returns asset URL and Markdown")
    upload.add_argument("file")
    upload.add_argument("--write", action="store_true", required=True)
    download = sub.add_parser("download", help="Download a private uploads.linear.app file")
    download.add_argument("url")
    download.add_argument("--output", required=True, help="New destination file (never overwritten)")
    opts = parser.parse_args(argv)
    if opts.command == "mutate" and not (opts.write or opts.dry_run):
        parser.error("mutate requires --write (or --dry-run for a preview)")
    try:
        arguments = load_arguments(opts) if opts.command in ("query", "mutate") else None
        client = Client(credentials())
        if opts.command == "whoami":
            result = client.request("query LinearApp { viewer { id name email } organization { id name urlKey } }")
        elif opts.command == "schema":
            result = summarize_type(client.schema(opts.type), opts.match)
        elif opts.command == "upload":
            result = upload_file(client, Path(opts.file).expanduser())
        elif opts.command == "download":
            result = download_file(client, opts.url, Path(opts.output).expanduser())
        else:
            result = client.call(opts.command, opts.field, arguments, opts.select,
                                 all_pages=getattr(opts, "all", False),
                                 max_pages=getattr(opts, "max_pages", 100), dry_run=opts.dry_run)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (AppError, OSError, ValueError) as error:
        # Never print request headers, signed URLs, or server error bodies containing input text.
        print(f"linear-app: {error}", file=sys.stderr)
        return 1


class Client:
    def __init__(self, authorization, endpoint=API_URL):
        self.authorization = authorization
        self.endpoint = endpoint
        self.types = {}
        self.opener = urllib.request.build_opener(NoRedirect())

    def request(self, query, variables=None):
        body = json.dumps({"query": query, "variables": variables or {},
                           "operationName": "LinearApp"}).encode()
        raw = self.fetch(urllib.request.Request(self.endpoint, body, {
            "Authorization": self.authorization, "Content-Type": "application/json",
            "User-Agent": "pi-linear-app/1",
        }))
        try:
            result = json.loads(raw)
        except (ValueError, UnicodeError) as error:
            raise AppError("API returned invalid JSON; check the result before retrying a write.") from error
        if not isinstance(result, dict):
            raise AppError("Unexpected API response.")
        if result.get("errors"):
            # GraphQL may return partial data alongside errors, including on HTTP 200.
            codes = [str(e.get("extensions", {}).get("code", "GraphQL error"))
                     for e in result["errors"] if isinstance(e, dict)]
            raise AppError("API errors: " + ", ".join(codes) +
                           ". Inspect the live schema and permissions; check state before retrying writes.")
        if not isinstance(result.get("data"), dict):
            raise AppError("API returned no data.")
        return result["data"]

    def fetch(self, request):
        try:
            with self.opener.open(request, timeout=60) as response:
                data = response.read(MAX_FILE_SIZE + 1)
                if len(data) > MAX_FILE_SIZE:
                    raise AppError("Response exceeds the 100 MiB limit.")
                return data
        except urllib.error.HTTPError as error:
            retry = error.headers.get("Retry-After")
            suffix = f" Retry-After: {retry}." if retry else ""
            raise AppError(f"HTTP {error.code}.{suffix} No retry performed; check state before repeating writes.") from error
        except (urllib.error.URLError, TimeoutError) as error:
            raise AppError("Network request failed. No retry performed; check state before repeating writes.") from error

    def schema(self, name):
        if name not in self.types:
            value = self.request(TYPE_QUERY, {"name": name}).get("__type")
            if value is None:
                raise AppError(f"Unknown schema type: {name}")
            self.types[name] = value
        return self.types[name]

    def call(self, kind, field, arguments, selection, *, all_pages=False, max_pages=100, dry_run=False):
        root = "Mutation" if kind == "mutate" else "Query"
        if not re.fullmatch(r"[_A-Za-z][_0-9A-Za-z]*", field):
            raise AppError("Field must be a GraphQL name.")
        definition = next((f for f in self.schema(root)["fields"] if f["name"] == field), None)
        if definition is None:
            raise AppError(f"Unknown {root} field: {field}. Use schema {root} --match NAME.")
        arguments = dict(arguments)
        output_type = named_type(definition["type"])
        if all_pages:
            if root != "Query" or not output_type["name"].endswith("Connection"):
                raise AppError("--all requires a root connection with nodes and pageInfo.")
            if "last" in arguments or "before" in arguments:
                raise AppError("--all uses forward pagination; remove last/before.")
            if not isinstance(arguments.get("first", 50), int) or not 1 <= arguments.get("first", 50) <= 250:
                raise AppError("--all requires first between 1 and 250.")
            arguments.setdefault("first", 50)
            arguments.setdefault("after", None)
            selection += " pageInfo { hasNextPage endCursor }"
        if output_type["kind"] in ("OBJECT", "INTERFACE", "UNION"):
            if not selection.strip():
                raise AppError("Object results require --select; inspect schema " + output_type["name"] + ".")
            if root == "Mutation" and any(f["name"] == "success" for f in self.schema(output_type["name"]).get("fields", [])):
                selection += " success"
        elif selection.strip():
            raise AppError("Scalar/enum results take no --select.")
        query = build_operation(root, field, definition, arguments, selection)
        if dry_run:
            return {"query": query, "variables": arguments, "operationName": "LinearApp"}
        nodes, cursors = [], set()
        if arguments.get("after"):
            cursors.add(arguments["after"])
        for _ in range(max_pages if all_pages else 1):
            data = self.request(query, arguments)
            if field not in data:
                raise AppError("API response is missing the requested field.")
            value = data[field]
            if root == "Mutation" and (value is False or value is None or
                                      isinstance(value, dict) and value.get("success") is False):
                raise AppError("Mutation reported failure; check state before retrying.")
            if not all_pages:
                return value
            if not isinstance(value, dict) or not isinstance(value.get("nodes"), list):
                raise AppError("--all requires an unaliased nodes selection.")
            page = value.get("pageInfo", {})
            if not isinstance(page.get("hasNextPage"), bool):
                raise AppError("Missing pagination metadata; results may be incomplete.")
            nodes.extend(value["nodes"])
            if not page["hasNextPage"]:
                return {**value, "nodes": nodes}
            cursor = page.get("endCursor")
            if not cursor or cursor in cursors:
                raise AppError("Pagination cursor failed to advance; results are incomplete.")
            cursors.add(cursor)
            arguments["after"] = cursor
        raise AppError("Page limit reached; narrow the filter or increase --max-pages. Results are incomplete.")


def upload_file(client, path):
    if not path.is_file() or path.stat().st_size > MAX_FILE_SIZE:
        raise AppError("Upload must be a regular file of at most 100 MiB.")
    content = path.read_bytes()
    content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    result = client.call("mutate", "fileUpload", {
        "filename": path.name, "size": len(content), "contentType": content_type, "makePublic": False,
    }, "success uploadFile { uploadUrl assetUrl headers { key value } }")
    target = result.get("uploadFile")
    if not target:
        raise AppError("API returned no upload target.")
    validate_https(target["uploadUrl"])
    headers = {"Content-Type": content_type}
    headers.update({h["key"]: h["value"] for h in target["headers"]})
    # Only the signed upload headers go to storage; Linear's API credential stays at Linear.
    client.fetch(urllib.request.Request(target["uploadUrl"], content, headers, method="PUT"))
    label = re.sub(r"([\\\[\]])", r"\\\1", path.name).replace("\n", " ")
    prefix = "!" if content_type.startswith("image/") else ""
    return {"assetUrl": target["assetUrl"], "markdown": f"{prefix}[{label}](<{target['assetUrl']}>)",
            "attached": False}


def download_file(client, url, output):
    parsed = validate_https(url)
    if parsed.hostname != "uploads.linear.app":
        raise AppError("Authenticated downloads are restricted to https://uploads.linear.app.")
    if output.exists():
        raise AppError("Download destination already exists.")
    content = client.fetch(urllib.request.Request(url, headers={"Authorization": client.authorization}))
    # Exclusive creation protects existing work, including a symlink created during the request.
    with output.open("xb") as stream:
        os.chmod(output, 0o600)
        stream.write(content)
    return {"path": str(output), "bytes": len(content)}


def credentials():
    value = os.environ.get("LINEAR_API_KEY", "").strip()
    if not value:
        raise AppError("LINEAR_API_KEY is missing.")
    if any(c.isspace() for c in value):
        raise AppError("LINEAR_API_KEY must contain no whitespace.")
    return value


def load_arguments(opts):
    text = read_text(opts.args_file) if opts.args_file else opts.args
    try:
        value = json.loads(text)
    except ValueError as error:
        raise AppError("Arguments must be valid JSON.") from error
    if not isinstance(value, dict):
        raise AppError("Arguments must be a JSON object.")
    for dotted, filename in opts.text:
        keys = dotted.split(".")
        if not all(re.fullmatch(r"[_A-Za-z][_0-9A-Za-z]*", k) for k in keys):
            raise AppError("--text path must contain dot-separated GraphQL names.")
        parent = value
        for key in keys[:-1]:
            parent = parent.setdefault(key, {})
            if not isinstance(parent, dict):
                raise AppError("--text path crosses a non-object argument.")
        parent[keys[-1]] = read_text(filename)
    return value


def build_operation(root, field, definition, arguments, selection):
    definitions = {a["name"]: a for a in definition["args"]}
    unknown = arguments.keys() - definitions.keys()
    if unknown:
        raise AppError("Unknown arguments: " + ", ".join(sorted(unknown)))
    for name, arg in definitions.items():
        if arg["type"]["kind"] == "NON_NULL" and arg.get("defaultValue") is None and arguments.get(name) is None:
            raise AppError(f"Required argument: {name} ({type_name(arg['type'])})")
    variables = ", ".join(f"${name}: {type_name(definitions[name]['type'])}" for name in arguments)
    bindings = ", ".join(f"{name}: ${name}" for name in arguments)
    parameters = f"({variables})" if variables else ""
    call = f"{field}({bindings})" if bindings else field
    body = f" {{ {selection} }}" if selection.strip() else ""
    return f"{root.lower()} LinearApp{parameters} {{ {call}{body} }}"


def summarize_type(value, match):
    result = {k: value.get(k) for k in ("name", "kind", "description")}
    for key in ("fields", "inputFields", "enumValues", "possibleTypes"):
        if value.get(key) is not None:
            entries = []
            for entry in value[key]:
                if match.lower() not in entry["name"].lower():
                    continue
                entry = dict(entry)
                if "type" in entry:
                    entry["type"] = type_name(entry["type"])
                if "args" in entry:
                    entry["args"] = [{**a, "type": type_name(a["type"])} for a in entry["args"]]
                entries.append(entry)
            result[key] = entries
    return result


def type_name(value):
    if value["kind"] == "NON_NULL":
        return type_name(value["ofType"]) + "!"
    if value["kind"] == "LIST":
        return "[" + type_name(value["ofType"]) + "]"
    if not value.get("name"):
        raise AppError("Schema type nesting exceeds the supported depth.")
    return value["name"]


def named_type(value):
    while value.get("ofType"):
        value = value["ofType"]
    return value


def read_text(filename):
    return sys.stdin.read() if filename == "-" else Path(filename).expanduser().read_text(encoding="utf-8")


def validate_https(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.port not in (None, 443):
        raise AppError("File URL must be HTTPS on the standard port without embedded credentials.")
    return parsed


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return number


class AppError(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Redirects must never forward credentials or upload bytes to a different origin.
        return None


if __name__ == "__main__":
    sys.exit(main())
