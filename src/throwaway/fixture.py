"""One approved public method. The local snapshot is staging only."""

import ast
from hashlib import sha256
from pathlib import Path
from uuid import UUID

import httpx

REVISION = "e347fb5e93b91f7cf63a575f595f33db8d90fe20"
FILE_HASH = "ed717b3ac00debb48d089daeb4dd7fbaf47cb5642ebc4a6e76f3a2fc6cfc0f70"
METHOD_HASH = "bf9a61d7562ded6a62750e4c68761766d23309c5cad2723caeb0dcad50c00945"
URL = "https://github.com/encode/httpx"
FIELDS = dict(
    revision=REVISION,
    path="httpx/_client.py",
    name="Client.get",
    kind="method",
    start_line=1036,
    end_line=1063,
    description="Send a `GET` request.\n\n**Parameters**: See `httpx.request`.",
)


def extract(raw: bytes) -> str:
    if sha256(raw).hexdigest() != FILE_HASH:
        raise ValueError("Unverified staging file")
    text = raw.decode()
    for node in ast.parse(text).body:
        if isinstance(node, ast.ClassDef) and node.name == "Client":
            for method in node.body:
                if isinstance(method, ast.FunctionDef) and method.name == "get":
                    source = ast.get_source_segment(text, method)
                    if (
                        source
                        and ast.get_docstring(method) == FIELDS["description"]
                        and sha256(source.encode()).hexdigest() == METHOD_HASH
                    ):
                        return source
    raise ValueError("Method provenance mismatch")


def publish(
    http: httpx.Client, project: str, headers: dict[str, str], workspace: UUID, staging: Path | None
) -> str:
    """None means read only. Reconcile a lost response before considering any insert."""
    api = project + "/rest/v1/"
    scope = {"workspace_id": "eq." + str(workspace)}

    def fetch(table: str, filters: dict[str, str]) -> list[dict]:
        response = http.get(
            api + table,
            headers={**headers, "Prefer": "count=exact"},
            params={**scope, **filters, "limit": "2"},
        ).raise_for_status()
        rows = response.json()
        total = response.headers.get("content-range", "").partition("/")[2]
        if not isinstance(rows, list) or total != str(len(rows)):
            raise ValueError("Incomplete cloud response")
        return rows

    sources = fetch(
        "sources",
        {
            "select": "id",
            "repository": "eq.encode/httpx",
            "repository_url": "eq." + URL,
            "active_revision": "eq." + REVISION,
            "index_state": "eq.incomplete",
        },
    )
    if len(sources) != 1:
        return "Expected one authorized HTTPX fixture source"
    source = str(UUID(sources[0]["id"]))
    expected = dict(FIELDS, workspace_id=str(workspace), source_id=source)

    def read():
        return fetch(
            "symbols",
            {
                "source_id": "eq." + source,
                "revision": "eq." + REVISION,
                "select": ",".join(expected) + ",source_text",
            },
        )

    rows = read()
    if not rows and staging is not None:
        text = extract((staging / "upstreams/encode/httpx/reference.txt").read_bytes())
        http.post(api + "symbols", headers=headers, json=dict(expected, source_text=text)).raise_for_status()
        rows = read()
    if len(rows) != 1:
        raise ValueError("Absent or ambiguous publication")
    text = rows[0].pop("source_text")
    if rows[0] != expected or sha256(text.encode()).hexdigest() != METHOD_HASH:
        raise ValueError("Cloud verification failed")
    return f"Cloud verified · partial · {URL}/blob/{REVISION}/httpx/_client.py#L1036-L1063\n{text}"
