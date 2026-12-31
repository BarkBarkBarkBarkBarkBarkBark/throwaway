"""User-initiated desktop PKCE and a read-only workspace membership snapshot."""

import os
import sqlite3
import webbrowser
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Literal
from urllib.parse import parse_qs, urlsplit
from uuid import UUID

import httpx
from filelock import FileLock, Timeout
from supabase_auth import SyncGoTrueClient

CALLBACK = "http://127.0.0.1:43879/auth/callback"
SIGNED_OUT = "Online · desktop not signed in"
Action = Literal["login", "logout", "sync", "status", "ingest", "retrieve"]


def authorization_code(url: str) -> str:
    codes: list[str] = []

    class Callback(BaseHTTPRequestHandler):
        timeout = 5

        def log_message(self, *args: object) -> None:
            pass  # Never log authorization codes.

        def do_GET(self) -> None:
            path = urlsplit(self.path)
            values = parse_qs(path.query).get("code", [])
            if (
                self.headers.get("Host") != urlsplit(CALLBACK).netloc
                or path.path != "/auth/callback"
                or len(values) != 1
            ):
                self.send_error(400)
                return
            codes.extend(values)
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(b"Return to Throwaway to check desktop sign-in.")

    with HTTPServer(("127.0.0.1", 43879), Callback) as server:
        server.timeout = 120
        if webbrowser.open(url):
            server.handle_request()
    if not codes:
        raise TimeoutError("No desktop callback")
    return codes[0]


def snapshot(data: Path, project: str, user: str, workspaces: list[str]) -> None:
    with closing(sqlite3.connect(data / "health.sqlite3")) as db, db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS memberships "
            "(project TEXT, account TEXT, workspace TEXT, PRIMARY KEY(project, account, workspace))"
        )
        db.execute("DELETE FROM memberships WHERE project=?", (project,))
        db.executemany(
            "INSERT INTO memberships VALUES (?,?,?)", ((project, user, workspace) for workspace in workspaces)
        )


def vault():
    from keyring.backends.Windows import WinVaultKeyring

    backend = WinVaultKeyring()
    backend.persist = "local machine"
    return backend


def run(config: dict[str, str], data: Path, action: Action, *, workspace: UUID | None = None) -> str:
    if not config:
        return "Set up project"
    if os.name != "nt":
        return SIGNED_OUT if action == "status" else "Desktop login requires Windows"
    try:
        data.mkdir(parents=True, exist_ok=True)
        # Supabase rotates refresh tokens. Serialize tray and CLI operations.
        with FileLock(data / "session.lock", timeout=1):
            return session(config, data, action, workspace=workspace)
    except Timeout:
        return "Desktop sign-in busy"
    except TimeoutError:
        return "Check the desktop callback URL and retry"
    except Exception:
        return "Desktop session unavailable · check connection or sign in again"


def session(config: dict[str, str], data: Path, action: Action, *, workspace: UUID | None = None) -> str:
    project = config["url"]
    service = "Throwaway:" + project
    credentials = vault()
    token = credentials.get_password(service, "refresh")
    if action == "logout":
        if token:
            credentials.delete_password(service, "refresh")
        snapshot(data, project, "", [])
        return "Desktop credentials removed"
    if not token and action != "login":
        return SIGNED_OUT
    headers = {"apikey": config["key"]}
    with httpx.Client(timeout=8, follow_redirects=False) as http:
        auth = SyncGoTrueClient(
            url=project + "/auth/v1",
            headers=headers,
            http_client=http,
            flow_type="pkce",
            auto_refresh_token=False,
            persist_session=False,
        )
        if action == "login":
            oauth = auth.sign_in_with_oauth(
                {"provider": "github", "options": {"redirect_to": CALLBACK, "scopes": "read:user user:email"}}
            )
            result = auth.exchange_code_for_session({"auth_code": authorization_code(oauth.url)})
        else:
            result = auth.refresh_session(token)
        current = result.session
        if not current or not current.refresh_token:
            return SIGNED_OUT
        if action != "login":
            credentials.set_password(service, "refresh", current.refresh_token)
        verified = auth.get_user(current.access_token)
        user = verified.user if verified else None
        if not user or user.is_anonymous or not any(i.provider == "github" for i in user.identities or []):
            snapshot(data, project, "", [])
            return "Verified GitHub identity required"
        if action == "login":
            snapshot(data, project, "", [])
            credentials.set_password(service, "refresh", current.refresh_token)
        if action not in ("sync", "ingest", "retrieve"):
            return "Connected"

        response = http.get(
            project + "/rest/v1/workspace_members",
            headers={**headers, "Authorization": "Bearer " + current.access_token, "Prefer": "count=exact"},
            params={"select": "workspace_id", "user_id": "eq." + str(UUID(user.id))},
        )
        response.raise_for_status()
        ids = [str(UUID(row["workspace_id"])) for row in response.json()]
        if response.headers.get("content-range", "").split("/")[-1] != str(len(ids)):
            return "Incomplete membership response · cache unchanged"
        if action in ("ingest", "retrieve"):
            if workspace is None or str(workspace) not in ids:
                return "Workspace not authorized"
            from .fixture import publish

            try:
                return publish(
                    http,
                    project,
                    {**headers, "Authorization": "Bearer " + current.access_token},
                    workspace,
                    data if action == "ingest" else None,
                )
            except (ValueError, OSError, httpx.HTTPError, KeyError):
                return "Cloud fixture unverified - check source, permission and connectivity before retry"
        snapshot(data, project, user.id, ids)
        return f"Memberships refreshed: {len(ids)}"
