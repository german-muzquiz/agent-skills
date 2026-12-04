"""Offline boundary tests: a local HTTP server stands in for external Linear."""

import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

import linear


def ref(name, kind="SCALAR", required=False):
    value = {"name": name, "kind": kind, "ofType": None}
    return {"kind": "NON_NULL", "name": None, "ofType": value} if required else value


def arg(name, type_):
    return {"name": name, "type": type_, "defaultValue": None}


def field(name, type_, args=()):
    return {"name": name, "type": type_, "args": list(args)}


TYPES = {
    "Query": {"fields": [
        field("issues", ref("IssueConnection", "OBJECT"), [arg("first", ref("Int")), arg("after", ref("String"))]),
        field("issue", ref("Issue", "OBJECT"), [arg("id", ref("String", required=True))]),
    ]},
    "Mutation": {"fields": [field("issueCreate", ref("IssuePayload", "OBJECT"), [
        arg("input", ref("IssueCreateInput", "INPUT_OBJECT", required=True)),
    ])]},
    "IssuePayload": {"fields": [field("success", ref("Boolean"))]},
}


class BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requests = []
        cls.respond = None

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                cls.requests.append((request, dict(self.headers)))
                if "__type(name:" in request["query"]:
                    status, result = 200, {"data": {"__type": TYPES.get(request["variables"]["name"])}}
                else:
                    status, result = cls.respond(request)
                self.send_response(status)
                if status == 302:
                    self.send_header("Location", cls.url + "/credential-leak")
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(result).encode())

            def do_GET(self):
                cls.requests.append(("redirect-followed", dict(self.headers)))
                self.send_response(200)
                self.end_headers()

            def log_message(self, *args):
                pass

        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        type(self).requests.clear()
        self.client = linear.Client("test-private-token", self.url)

    def test_all_pages_preserves_two_records_and_advances_cursor(self):
        def respond(request):
            after = request["variables"]["after"]
            return 200, {"data": {"issues": {
                "nodes": [{"id": "two" if after else "one"}],
                "pageInfo": {"hasNextPage": not bool(after), "endCursor": "end" if after else "next"},
            }}}
        type(self).respond = staticmethod(respond)
        result = self.client.call("query", "issues", {}, "nodes { id }", all_pages=True)
        self.assertEqual([n["id"] for n in result["nodes"]], ["one", "two"])
        self.assertFalse(result["pageInfo"]["hasNextPage"])

    def test_incomplete_pagination_fails_instead_of_reporting_complete_data(self):
        type(self).respond = staticmethod(lambda request: (200, {"data": {"issues": {
            "nodes": [{"id": "one"}], "pageInfo": {"hasNextPage": True, "endCursor": "stuck"},
        }}}))
        with self.assertRaisesRegex(linear.AppError, "cursor"):
            self.client.call("query", "issues", {}, "nodes { id }", all_pages=True)
        with self.assertRaisesRegex(linear.AppError, "Page limit"):
            self.client.call("query", "issues", {}, "nodes { id }", all_pages=True, max_pages=1)

    def test_typed_variables_keep_markdown_out_of_query_and_omit_unspecified_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "body.md"
            path.write_text('## Notes\n\n"quoted" \\ path 🌱\n', encoding="utf-8")
            opts = type("Options", (), {"args": '{"input":{"teamId":"team"}}', "args_file": None,
                                        "text": [("input.description", str(path))]})()
            args = linear.load_arguments(opts)
            result = self.client.call("mutate", "issueCreate", args, "issue { id }", dry_run=True)
        self.assertIn("$input: IssueCreateInput!", result["query"])
        self.assertNotIn("quoted", result["query"])
        self.assertEqual(result["variables"]["input"], {"teamId": "team", "description": '## Notes\n\n"quoted" \\ path 🌱\n'})
        self.assertNotIn("mutation LinearApp", "\n".join(r[0]["query"] for r in self.requests))

    def test_invalid_arguments_never_send_the_operation(self):
        for args in ({}, {"id": "ENG-1", "typo": True}):
            with self.assertRaises(linear.AppError):
                self.client.call("query", "issue", args, "id")
        self.assertTrue(all("__type(name:" in r[0]["query"] for r in self.requests))

    def test_graphql_partial_errors_and_unsuccessful_mutations_fail_without_retry(self):
        for response in (
            {"data": {"issueCreate": {"success": True}}, "errors": [{"message": "private body", "extensions": {"code": "FORBIDDEN"}}]},
            {"data": {"issueCreate": {"success": False}}},
        ):
            type(self).respond = staticmethod(lambda request, body=response: (200, body))
            before = len([r for r in self.requests if r[0]["query"].startswith("mutation")])
            with self.assertRaises(linear.AppError) as failure:
                self.client.call("mutate", "issueCreate", {"input": {"title": "Example"}}, "issue { id }")
            self.assertNotIn("private body", str(failure.exception))
            writes = [r for r in self.requests if r[0]["query"].startswith("mutation")]
            self.assertEqual(len(writes), before + 1)
            self.assertIn("success", writes[-1][0]["query"])

    def test_http_failure_and_redirect_do_not_retry_or_forward_credentials(self):
        for status in (429, 500, 302):
            type(self).respond = staticmethod(lambda request, status=status: (status, {}))
            before = len(self.requests)
            with self.assertRaisesRegex(linear.AppError, f"HTTP {status}"):
                self.client.request("query LinearApp { viewer { id } }")
            self.assertEqual(len(self.requests), before + 1)
            self.assertNotIn("redirect-followed", [r[0] for r in self.requests])

    def test_cli_requires_explicit_write_before_reading_credentials(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(SystemExit) as exit_:
                linear.main(["mutate", "issueCreate", "--args", '{}'])
        self.assertEqual(exit_.exception.code, 2)
        self.assertIn("--write", stderr.getvalue())
        self.assertEqual(self.requests, [])

    def test_api_key_environment_is_sent_as_raw_authorization(self):
        type(self).respond = staticmethod(lambda request: (200, {"data": {"viewer": {"id": "user"}}}))
        with patch.dict(os.environ, {"LINEAR_API_KEY": "test-key"}, clear=True):
            client = linear.Client(linear.credentials(), self.url)
            client.request("query LinearApp { viewer { id } }")
        self.assertEqual(self.requests[-1][1]["Authorization"], "test-key")
        for environment in ({}, {"LINEAR_API_KEY": ""}, {"LINEAR_API_KEY": "bad key"}):
            with patch.dict(os.environ, environment, clear=True):
                with self.assertRaises(linear.AppError):
                    linear.credentials()

    def test_download_rejects_credential_leak_urls_before_network(self):
        for url in ("https://example.com/a", "https://uploads.linear.app.evil.test/a",
                    "http://uploads.linear.app/a", "https://user@uploads.linear.app/a",
                    "https://uploads.linear.app:444/a"):
            with self.assertRaises(linear.AppError):
                linear.download_file(self.client, url, Path("unused.png"))
        self.assertEqual(self.requests, [])


if __name__ == "__main__":
    unittest.main()
