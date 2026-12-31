-- Opt in by provisioning one incomplete source in a private workspace.
-- No client can create sources, grant membership, change revisions or mark completion.
grant insert (workspace_id, source_id, revision, path, name, kind, start_line, end_line, source_text, description)
  on public.symbols to authenticated;

create policy httpx_fixture_insert on public.symbols for insert to authenticated
with check (
  revision = 'e347fb5e93b91f7cf63a575f595f33db8d90fe20'
  and path = 'httpx/_client.py' and name = 'Client.get' and kind = 'method'
  and start_line = 1036 and end_line = 1063
  and description = E'Send a `GET` request.\n\n**Parameters**: See `httpx.request`.'
  and encode(sha256(convert_to(source_text, 'UTF8')), 'hex') =
    'bf9a61d7562ded6a62750e4c68761766d23309c5cad2723caeb0dcad50c00945'
  and exists (
    select 1 from public.sources s
    join public.workspace_members m on m.workspace_id = s.workspace_id
    where s.workspace_id = symbols.workspace_id and s.id = symbols.source_id
      and m.user_id = (select auth.uid())
      and s.repository = 'encode/httpx' and s.repository_url = 'https://github.com/encode/httpx'
      and s.active_revision = symbols.revision and s.index_state = 'incomplete'
  )
);
