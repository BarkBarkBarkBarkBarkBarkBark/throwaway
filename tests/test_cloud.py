import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.parse import parse_qs, urlsplit

import httpx

from throwaway import cloud

PROJECT = "https://fixture.supabase.co"
CONFIG = {"url": PROJECT, "key": "public-fixture"}
USER = "00000000-0000-0000-0000-000000000001"
WORKSPACE = "00000000-0000-0000-0000-000000000002"


class DesktopTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.vault = Mock()
        self.vault.get_password.return_value = None
        self.enterContext(patch.object(cloud, "vault", return_value=self.vault))
        client = httpx.Client(transport=httpx.MockTransport(self.respond))
        self.enterContext(patch.object(cloud.httpx, "Client", return_value=client))
        self.provider = "github"
        self.requests = []

    def respond(self, request):
        self.requests.append(request.url.path)
        self.assertEqual(request.url.host, "fixture.supabase.co")
        user = dict(
            id=USER,
            app_metadata={},
            user_metadata={},
            aud="authenticated",
            created_at="2025-01-01T00:00:00Z",
            identities=[
                dict(
                    id=USER,
                    identity_id=USER,
                    user_id=USER,
                    identity_data={},
                    provider=self.provider,
                    created_at="2025-01-01T00:00:00Z",
                )
            ],
        )
        if request.url.path == "/auth/v1/token":
            if request.url.params["grant_type"] == "pkce":
                self.assertTrue(json.loads(request.content)["code_verifier"])
            return httpx.Response(
                200,
                json=dict(
                    access_token="opaque",
                    refresh_token="rotated",
                    token_type="bearer",
                    expires_in=3600,
                    user=user,
                ),
            )
        self.assertEqual(request.headers["authorization"], "Bearer opaque")
        if request.url.path == "/auth/v1/user":
            return httpx.Response(200, json=user)
        self.assertEqual(request.url.path, "/rest/v1/workspace_members")
        self.assertEqual(request.method, "GET")
        self.assertEqual(request.url.params["user_id"], "eq." + USER)
        return httpx.Response(200, headers={"content-range": "0-0/1"}, json=[{"workspace_id": WORKSPACE}])

    def test_missing_membership(self):
        from uuid import UUID

        self.vault.get_password.return_value = "token"
        result = cloud.run(CONFIG, self.root, "ingest", workspace=UUID(USER))
        self.assertIn("not authorized", result)
        self.assertEqual(self.requests[-1], "/rest/v1/workspace_members")

    def test_pkce_login(self):
        with patch.object(cloud, "authorization_code", return_value="fixture") as callback:
            self.assertEqual(cloud.session(CONFIG, self.root, "login"), "Connected")
        params = parse_qs(urlsplit(callback.call_args.args[0]).query)
        self.assertEqual(params["redirect_to"], [cloud.CALLBACK])
        self.assertEqual(params["code_challenge_method"], ["s256"])
        self.vault.set_password.assert_called_once_with("Throwaway:" + PROJECT, "refresh", "rotated")

    def test_no_session_no_sync(self):
        self.assertEqual(cloud.session(CONFIG, self.root, "sync"), cloud.SIGNED_OUT)
        self.assertFalse(self.requests)

    def test_no_github_no_membership_read(self):
        self.provider = "email"
        self.vault.get_password.return_value = "previous"
        self.assertIn("required", cloud.session(CONFIG, self.root, "sync"))
        self.assertNotIn("/rest/v1/workspace_members", self.requests)

    def test_membership_refresh_and_local_logout(self):
        self.vault.get_password.return_value = "previous"
        self.assertEqual(cloud.session(CONFIG, self.root, "sync"), "Memberships refreshed: 1")
        with closing(sqlite3.connect(self.root / "health.sqlite3")) as db:
            self.assertEqual(db.execute("SELECT * FROM memberships").fetchall(), [(PROJECT, USER, WORKSPACE)])
            cloud.session(CONFIG, self.root, "logout")
            self.assertFalse(db.execute("SELECT * FROM memberships").fetchall())
        self.vault.delete_password.assert_called_once()
