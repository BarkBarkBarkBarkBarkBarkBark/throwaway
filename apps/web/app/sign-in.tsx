"use client";

import { useEffect, useState } from "react";

type Session = { email: string | null; unavailable: boolean };

export function SignIn() {
  const [session, setSession] = useState<Session | null>(null);
  const [notice, setNotice] = useState<string>();

  useEffect(() => {
    const status = new URLSearchParams(window.location.search).get("auth");
    if (status === "failed") setNotice("GitHub sign-in did not complete. Try again.");
    if (status === "unavailable") setNotice("GitHub sign-in is not configured for this deployment.");
    if (status === "signout") setNotice("Sign-out did not complete. Try again.");

    const controller = new AbortController();
    void fetch("/auth/session", { signal: controller.signal, cache: "no-store" })
      .then(async (response) => {
        if (!response.ok) throw new Error("Session check failed.");
        const { email } = await response.json();
        setSession({ email, unavailable: false });
      })
      .catch(() => {
        if (!controller.signal.aborted) setSession({ email: null, unavailable: true });
      });
    return () => controller.abort();
  }, []);

  return (
    <section aria-label="Throwaway account">
      {notice && <p role="alert">{notice}</p>}
      {!session && <p role="status">Checking your sign-in status...</p>}
      {session?.email && (
        <form action="/auth/signout" method="post">
          <p>Signed in to this browser as {session.email}</p>
          <button type="submit">Sign out</button>
        </form>
      )}
      {session && !session.email && !session.unavailable && (
        <form action="/auth/github" method="post">
          <button type="submit">Continue with GitHub</button>
        </form>
      )}
      {session?.unavailable && !notice && <p role="alert">Sign-in is unavailable. Try reloading this page.</p>}
    </section>
  );
}
