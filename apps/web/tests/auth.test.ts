import assert from "node:assert/strict";
import test from "node:test";
import { NextRequest } from "next/server";
import { GET, POST } from "../app/auth/[action]/route";

const origin = "https://engram.example";
const context = (action: string) => ({ params: Promise.resolve({ action }) });

test("GitHub sign-in sets a private PKCE cookie and redirects to the configured Supabase project", async () => {
  process.env.NEXT_PUBLIC_SUPABASE_URL = "https://project.supabase.co";
  process.env.SUPABASE_PUBLISHABLE_KEY = "test-publishable-key";
  const response = await POST(new NextRequest(`${origin}/auth/github`, {
    method: "POST",
    headers: { origin },
  }), context("github"));
  assert.equal(response.status, 303);
  assert.equal(response.headers.get("cache-control"), "no-store");
  const location = new URL(response.headers.get("location") ?? "");
  assert.equal(location.origin, "https://project.supabase.co");
  assert.equal(location.pathname, "/auth/v1/authorize");
  assert.equal(location.searchParams.get("provider"), "github");
  assert.equal(location.searchParams.get("redirect_to"), `${origin}/auth/callback`);
  assert.equal(location.searchParams.get("code_challenge_method"), "s256");
  assert.match(location.searchParams.get("code_challenge") ?? "", /^[A-Za-z0-9_-]{43}$/);
  const cookie = response.headers.get("set-cookie") ?? "";
  assert.match(cookie, /code-verifier=/);
  assert.match(cookie, /;\s*HttpOnly/i);
  assert.match(cookie, /;\s*Secure/i);
  assert.match(cookie, /;\s*SameSite=Lax/i);
});

test("cross-origin sign-in and sign-out are rejected", async () => {
  for (const action of ["github", "signout"]) {
    const response = await POST(new NextRequest(`${origin}/auth/${action}`, {
      method: "POST",
      headers: { origin: "https://other.example" },
    }), context(action));
    assert.equal(response.status, 403);
    assert.equal(response.headers.get("set-cookie"), null);
  }
});

test("OAuth uses the browser-facing Host when Next normalizes the loopback URL", async () => {
  const response = await POST(new NextRequest("http://localhost:3000/auth/github", {
    method: "POST",
    headers: { host: "127.0.0.1:3000", origin: "http://127.0.0.1:3000" },
  }), context("github"));
  assert.equal(response.status, 303);
  const location = new URL(response.headers.get("location") ?? "");
  assert.equal(location.searchParams.get("redirect_to"), "http://127.0.0.1:3000/auth/callback");
});

test("OAuth callback errors return to Throwaway without propagating a caller-supplied redirect", async () => {
  const response = await GET(new NextRequest(`${origin}/auth/callback?error=denied&next=https://other.example`), context("callback"));
  assert.equal(response.status, 303);
  assert.equal(response.headers.get("location"), "/?auth=failed");
  assert.equal(response.headers.get("cache-control"), "no-store");
});

test("the browser isolation check is disabled unless explicitly configured", async () => {
  delete process.env.ENGRAM_ISOLATION_FIXTURE;
  const response = await GET(new NextRequest(`${origin}/auth/isolation`), context("isolation"));
  assert.equal(response.status, 404);
  assert.equal(response.headers.get("cache-control"), "no-store");
});

test("the browser isolation check reports a Supabase leak as a failure", async () => {
  const [workspace, source, symbol, member, nonMember] = [1, 2, 3, 4, 5]
    .map(id => `00000000-0000-0000-0000-00000000000${id}`);
  process.env.ENGRAM_ISOLATION_FIXTURE = [workspace, source, symbol, member, nonMember].join(":");
  process.env.ENGRAM_INSTANCE_ID = "test-instance";
  process.env.NEXT_PUBLIC_SUPABASE_URL = "https://project.supabase.co";
  process.env.SUPABASE_PUBLISHABLE_KEY = "test-publishable-key";
  const originalFetch = globalThis.fetch;
  try {
    for (const [id, leaked] of [[member, false], [nonMember, false], [nonMember, true]] as const) {
      globalThis.fetch = async (input, init) => {
        const url = new URL(input instanceof Request ? input.url : String(input));
        assert.equal(new Headers(init?.headers).get("authorization"), "Bearer user-token");
        switch (url.pathname) {
          case "/auth/v1/user":
            return Response.json({ id, identities: [{ provider: "github" }] });
          case "/rest/v1/symbols":
            assert.equal(url.searchParams.get("select"), "id");
            assert.equal(url.searchParams.get("id"), `eq.${symbol}`);
            return Response.json(id === member || leaked ? [{ id: symbol, source_text: "should not appear" }] : []);
          default:
            throw new Error(`Unexpected request: ${url.pathname}`);
        }
      };
      const session = Buffer.from(JSON.stringify({
        access_token: "user-token", refresh_token: "refresh-token", expires_at: Math.floor(Date.now() / 1000) + 3600,
      })).toString("base64url");
      const response = await GET(new NextRequest(`${origin}/auth/isolation`, {
        headers: { Cookie: `sb-project-auth-token=base64-${session}` },
      }), context("isolation"));
      assert.equal(response.status, leaked ? 502 : 200);
      assert.deepEqual(await response.json(), {
        status: leaked ? "FAIL" : "PASS",
        account: id === member ? "member" : "non-member",
        expected: id === member ? "fixture visible" : "fixture hidden",
        supabase: { passed: !leaked, http_status: 200 },
      });
    }
  } finally {
    globalThis.fetch = originalFetch;
    delete process.env.ENGRAM_ISOLATION_FIXTURE;
  }
});

test("session reports only a verified GitHub account and never returns tokens", async () => {
  process.env.NEXT_PUBLIC_SUPABASE_URL = "https://project.supabase.co";
  process.env.SUPABASE_PUBLISHABLE_KEY = "test-publishable-key";
  const original = globalThis.fetch;
  const session = Buffer.from(JSON.stringify({
    access_token: "test-access", refresh_token: "test-refresh", expires_at: Date.now() / 1000 + 3600,
  })).toString("base64url");
  try {
    for (const provider of ["github", "email"]) {
      globalThis.fetch = async () => Response.json({
        id: "test", email: "demo@example.org", identities: [{ provider }],
      });
      const response = await GET(new NextRequest(`${origin}/auth/session`, {
        headers: { Cookie: `sb-project-auth-token=base64-${session}` },
      }), context("session"));
      assert.equal(response.headers.get("cache-control"), "no-store");
      assert.deepEqual(await response.json(), { email: provider === "github" ? "demo@example.org" : null });
    }
  } finally {
    globalThis.fetch = original;
  }
});

test("missing configuration is unavailable, never a signed-in session", async () => {
  delete process.env.SUPABASE_PUBLISHABLE_KEY;
  const response = await GET(new NextRequest(`${origin}/auth/session`), context("session"));
  assert.equal(response.status, 503);
  assert.deepEqual(await response.json(), { email: null });
});
