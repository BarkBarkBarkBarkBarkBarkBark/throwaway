import json
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import httpx

from throwaway import fixture


class FixtureTests(unittest.TestCase):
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
            if request.url.path.endswith("/sources"):
                return httpx.Response(200, json=[{"id": source}])
            if request.method == "POST":
                rows.append(json.loads(request.content))
                raise httpx.ReadTimeout("lost acknowledgement")
            return httpx.Response(200, json=rows)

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
