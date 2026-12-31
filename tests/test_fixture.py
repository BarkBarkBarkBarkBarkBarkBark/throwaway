import json
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import httpx

from throwaway import fixture


class FixtureTests(unittest.TestCase):
    def test_missing_source_total_stops_before_symbol_lookup(self):
        def handle(request):
            self.assertEqual(request.method, "GET")
            self.assertEqual(request.url.path, "/rest/v1/sources")
            return httpx.Response(200, json=[{"id": str(uuid4())}])

        with httpx.Client(transport=httpx.MockTransport(handle)) as client:
            with self.assertRaisesRegex(ValueError, "Incomplete cloud response"):
                fixture.publish(client, "https://fixture.supabase.co", {}, uuid4(), None)

    def test_clean_client_never_publishes_on_miss(self):
        def handle(request):
            self.assertEqual(request.method, "GET")
            if request.url.path.endswith("/sources"):
                return httpx.Response(200, json=[{"id": str(uuid4())}], headers={"Content-Range": "0-0/1"})
            return httpx.Response(200, json=[], headers={"Content-Range": "*/0"})

        with httpx.Client(transport=httpx.MockTransport(handle)) as client:
            with self.assertRaisesRegex(ValueError, "Absent or ambiguous publication"):
                fixture.publish(client, "https://fixture.supabase.co", {}, uuid4(), None)

    def test_truncated_cloud_result_blocks_insert(self):
        def handle(request):
            self.assertEqual(request.method, "GET")
            if request.url.path.endswith("/sources"):
                return httpx.Response(200, json=[{"id": str(uuid4())}], headers={"Content-Range": "0-0/1"})
            return httpx.Response(200, json=[], headers={"Content-Range": "*/1"})

        with httpx.Client(transport=httpx.MockTransport(handle)) as client:
            with self.assertRaisesRegex(ValueError, "Incomplete cloud response"):
                fixture.publish(client, "https://fixture.supabase.co", {}, uuid4(), Path("missing"))

    def test_untrusted_cache(self):
        with self.assertRaises(ValueError):
            fixture.extract(b"private text")

    def test_retry_and_clean_read(self):
        workspace = uuid4()
        source = str(uuid4())
        rows = []
        calls = []

        def handle(request):
            calls.append(request.method)
            if request.method == "GET":
                self.assertEqual(request.headers.get("Prefer"), "count=exact")
            if request.url.path.endswith("/sources"):
                return httpx.Response(200, json=[{"id": source}], headers={"Content-Range": "0-0/1"})
            if request.method == "POST":
                rows.append(json.loads(request.content))
                raise httpx.ReadTimeout("lost acknowledgement")
            return httpx.Response(200, json=rows, headers={"Content-Range": "0-0/1" if rows else "*/0"})

        with httpx.Client(transport=httpx.MockTransport(handle)) as client:
            with (
                patch.object(fixture, "METHOD_HASH", sha256(b"verified").hexdigest()),
                patch.object(fixture, "extract", return_value="verified"),
                patch("pathlib.Path.read_bytes", return_value=b"fixture"),
            ):
                args = client, "https://fixture.supabase.co", {}, workspace
                with self.assertRaises(httpx.ReadTimeout):
                    fixture.publish(*args, Path("staging"))
                self.assertIn("verified", fixture.publish(*args, Path("staging")))
                self.assertIn("verified", fixture.publish(*args, None))
                rows[0]["source_text"] = "tampered"
                with self.assertRaises(ValueError):
                    fixture.publish(*args, None)
        self.assertEqual(calls.count("POST"), 1)
