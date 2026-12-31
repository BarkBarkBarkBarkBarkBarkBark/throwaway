-- No client write permissions are granted until authenticated staged ingestion exists.
create extension if not exists pgcrypto;

create table public.workspaces (
  id uuid primary key default gen_random_uuid(),
  name text not null
);

create table public.workspace_members (
  workspace_id uuid not null references public.workspaces(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  primary key (workspace_id, user_id)
);

create table public.sources (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.workspaces(id) on delete cascade,
  repository text not null,
  repository_url text not null,
  active_revision text,
  index_state text not null default 'incomplete'
    check (index_state in ('complete', 'stale', 'incomplete')),
  unique (workspace_id, id),
  check (index_state <> 'complete' or active_revision is not null)
);

create table public.symbols (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null,
  source_id uuid not null,
  revision text not null,
  path text not null,
  name text not null,
  kind text not null,
  start_line integer not null check (start_line > 0),
  end_line integer not null check (end_line >= start_line),
  source_text text not null check (octet_length(source_text) <= 32768),
  description text not null default '',
  search_document tsvector generated always as (
    to_tsvector('english', coalesce(name, '') || ' ' || coalesce(path, '') || ' ' || coalesce(description, ''))
  ) stored,
  foreign key (workspace_id, source_id) references public.sources(workspace_id, id) on delete cascade,
  unique (source_id, revision, path, name, start_line)
);

create index symbols_search_idx on public.symbols using gin(search_document);
create index symbols_scope_idx on public.symbols(workspace_id, source_id, revision);
create index workspace_members_user_idx on public.workspace_members(user_id, workspace_id);

alter table public.workspaces enable row level security;
alter table public.workspace_members enable row level security;
alter table public.sources enable row level security;
alter table public.symbols enable row level security;

revoke all on public.workspaces, public.workspace_members, public.sources, public.symbols from public, anon, authenticated;
grant select on public.workspaces, public.workspace_members, public.sources, public.symbols to authenticated;

create policy member_self on public.workspace_members for select to authenticated
  using (user_id = (select auth.uid()));
create policy workspace_member on public.workspaces for select to authenticated
  using (exists (select 1 from public.workspace_members m where m.workspace_id = id and m.user_id = (select auth.uid())));
create policy source_member on public.sources for select to authenticated
  using (exists (select 1 from public.workspace_members m where m.workspace_id = sources.workspace_id and m.user_id = (select auth.uid())));
create policy symbol_member on public.symbols for select to authenticated
  using (exists (select 1 from public.workspace_members m where m.workspace_id = symbols.workspace_id and m.user_id = (select auth.uid())));
