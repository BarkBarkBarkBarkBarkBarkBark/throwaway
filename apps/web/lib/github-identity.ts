import type { User } from "@supabase/supabase-js";

export function hasGitHubIdentity(user: User | null): boolean {
  return !!user && !user.is_anonymous && user.identities?.some(({ provider }) => provider === "github") === true;
}
