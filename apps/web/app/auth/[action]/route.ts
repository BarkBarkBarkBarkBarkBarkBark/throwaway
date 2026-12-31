import { createServerClient } from "@supabase/ssr";
import { createClient } from "@supabase/supabase-js";
import { NextRequest, NextResponse } from "next/server";
import { hasGitHubIdentity } from "../../../lib/github-identity";

const noStore = { "Cache-Control": "no-store", "Referrer-Policy": "no-referrer" };

function redirect(location: string) {
  return new NextResponse(null, { status: 303, headers: { ...noStore, Location: location } });
}

function sessionResponse(email: string | null, status = 200) {
  return NextResponse.json({ email }, { status, headers: noStore });
}

function isolationResponse(body: object, status = 200) {
  return NextResponse.json(body, { status, headers: noStore });
}

function createAuth(request: NextRequest) {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.SUPABASE_PUBLISHABLE_KEY;
  if (!url || !key) return null;

  const cookies = new NextResponse();
  const { auth } = createServerClient(url, key, {
    cookieOptions: { httpOnly: true, secure: request.nextUrl.protocol === "https:", sameSite: "lax" },
    cookies: {
      getAll: () => request.cookies.getAll(),
      setAll: (updates) => {
        for (const { name, value, options } of updates) cookies.cookies.set(name, value, options);
      },
    },
  });
  return {
    auth,
    url,
    key,
    respond(response: NextResponse) {
      for (const cookie of cookies.cookies.getAll()) response.cookies.set(cookie);
      return response;
    },
  };
}

function validUuid(value: string | null): value is string {
  return value !== null && /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(value);
}

async function checkIsolation(request: NextRequest) {
  const setting = process.env.ENGRAM_ISOLATION_FIXTURE;
  if (!setting) return isolationResponse({ status: "NOT_FOUND" }, 404);
  const ids = setting.split(":");
  const [workspaceId, sourceId, symbolId, memberId, nonMemberId] = ids;
  if (ids.length !== 5 || !ids.every(validUuid) || memberId.toLowerCase() === nonMemberId.toLowerCase()) {
    return isolationResponse({ status: "UNAVAILABLE", reason: "Invalid isolation fixture configuration." }, 503);
  }
  const client = createAuth(request);
  if (!client) return isolationResponse({ status: "UNAVAILABLE", reason: "Sign-in is not configured." }, 503);

  const { data: { session }, error: sessionError } = await client.auth.getSession();
  if (!session) {
    const unavailable = sessionError && sessionError.name !== "AuthSessionMissingError";
    return client.respond(unavailable
      ? isolationResponse({ status: "UNAVAILABLE", reason: "Could not load the browser session." }, 503)
      : isolationResponse({ status: "NOT_AUTHORIZED", reason: "Sign in to Throwaway first." }, 401));
  }
  const token = session.access_token;
  const { data: { user }, error: userError } = await client.auth.getUser(token);
  if (userError && userError.status !== 401 && userError.status !== 403) {
    return client.respond(isolationResponse({ status: "UNAVAILABLE", reason: "Could not verify the browser session." }, 503));
  }
  if (!user || !hasGitHubIdentity(user) || (user.id !== memberId && user.id !== nonMemberId)) {
    return client.respond(isolationResponse({ status: "NOT_AUTHORIZED", reason: "Use one of the designated GitHub test accounts." }, 403));
  }

  const member = user.id === memberId;
  const headers = { Authorization: `Bearer ${token}` };
  const db = createClient(client.url, client.key, {
    global: { headers },
    auth: { persistSession: false, autoRefreshToken: false, detectSessionInUrl: false },
  });
  const direct = await db.from("symbols").select("id")
    .eq("workspace_id", workspaceId).eq("source_id", sourceId).eq("id", symbolId).limit(1);
  const directPass = !direct.error && (member ? direct.data?.[0]?.id === symbolId : direct.data?.length === 0);
  const passed = directPass;
  return client.respond(isolationResponse({
    status: passed ? "PASS" : "FAIL",
    account: member ? "member" : "non-member",
    expected: member ? "fixture visible" : "fixture hidden",
    supabase: { passed: directPass, http_status: direct.status },
  }, passed ? 200 : 502));
}

type Context = { params: Promise<{ action: string }> };

export async function GET(request: NextRequest, { params }: Context) {
  const { action } = await params;
  if (action === "isolation") return checkIsolation(request);
  if (action !== "callback" && action !== "session") return sessionResponse(null, 404);
  const client = createAuth(request);
  if (!client) return action === "session" ? sessionResponse(null, 503) : redirect("/?auth=unavailable");

  if (action === "callback") {
    const code = request.nextUrl.searchParams.get("code");
    if (!code) return redirect("/?auth=failed");
    const { error } = await client.auth.exchangeCodeForSession(code);
    return client.respond(redirect(error ? "/?auth=failed" : "/"));
  }

  const { data: { user }, error } = await client.auth.getUser();
  const anonymous = error?.name === "AuthSessionMissingError" || error?.status === 401 || error?.status === 403 || (!error && !hasGitHubIdentity(user));
  return client.respond(error && !anonymous ? sessionResponse(null, 503) : sessionResponse(anonymous ? null : user?.email ?? null));
}

export async function POST(request: NextRequest, { params }: Context) {
  const { action } = await params;
  if (action !== "github" && action !== "signout") return sessionResponse(null, 404);
  const host = request.headers.get("host") ?? request.nextUrl.host;
  const origin = `${request.nextUrl.protocol}//${host}`;
  if (request.headers.get("origin") !== origin) return sessionResponse(null, 403);
  const client = createAuth(request);
  if (!client) return redirect("/?auth=unavailable");

  if (action === "github") {
    const { data, error } = await client.auth.signInWithOAuth({
      provider: "github",
      options: { redirectTo: `${origin}/auth/callback`, scopes: "read:user user:email" },
    });
    return client.respond(redirect(!error && data.url ? data.url : "/?auth=failed"));
  }

  const { error } = await client.auth.signOut({ scope: "local" });
  return client.respond(redirect(error ? "/?auth=signout" : "/"));
}
