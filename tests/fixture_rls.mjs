// Opt-in in-memory Postgres test. Pass an npm prefix containing @electric-sql/pglite.
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { execFileSync } from "node:child_process";

const { PGlite } = createRequire(resolve(process.argv[2], "package.json"))("@electric-sql/pglite");
const db = new PGlite();
const [owner, outsider, workspace, source] = Array.from({ length: 4 }, () => randomUUID());
const sql = name => readFileSync("supabase/migrations/" + name + ".sql", "utf8");
const method = execFileSync(process.argv[3], ["-c",
  "from throwaway import fixture,core;print(fixture.extract((core.DATA/'upstreams/encode/httpx/reference.txt').read_bytes()),end='')"
], {encoding:"utf8"}).replaceAll("\r\n","\n");
await db.exec(`
  create role anon;
  create role authenticated;
  create schema auth;
  create table auth.users(id uuid primary key);
  create function auth.uid() returns uuid language sql as $$select current_setting('test.uid')::uuid$$;
  grant usage on schema auth to authenticated;
  ${sql("20261228000000_read_only_foundation").replace("create extension if not exists pgcrypto;", "")}
  ${sql("20261231231931_public_httpx_fixture")}
  insert into auth.users values ('${owner}'), ('${outsider}');
  insert into workspaces values ('${workspace}', 'test');
  insert into workspace_members values ('${workspace}', '${owner}');
  insert into sources values ('${source}', '${workspace}', 'encode/httpx','https://github.com/encode/httpx',
    'e347fb5e93b91f7cf63a575f595f33db8d90fe20', 'incomplete');
  set role authenticated;
  set test.uid = '${outsider}';
`);
const insert = text => db.query(`insert into symbols
  (workspace_id,source_id,revision,path,name,kind,start_line,end_line,source_text,description)
  values ('${workspace}','${source}','e347fb5e93b91f7cf63a575f595f33db8d90fe20',
    'httpx/_client.py','Client.get','method',1036,1063,$1,$2)`,
  [text,"Send a `GET` request.\n\n**Parameters**: See `httpx.request`."]);
const read = async () => (await db.query("select source_text from symbols where search_document @@ plainto_tsquery('english','send request')")).rows;
await assert.rejects(insert(method), {code:"42501"});
await db.exec(`set test.uid = '${owner}'`);
await assert.rejects(insert("wrong"), {code:"42501"});
await db.exec("begin");
await insert(method);
await db.exec("rollback");
assert.deepEqual(await read(), []);
await insert(method);
await assert.rejects(insert(method), {code:"23505"});
assert.deepEqual(await read(), [{source_text:method}]);
await db.exec(`set test.uid = '${outsider}'`);
assert.deepEqual(await read(), []);
await db.close();
console.log("Fixture RLS, recovery, uniqueness and full-text lookup passed");
