import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { cpSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

import { componentEntityV1alpha1Validator } from '@backstage/catalog-model';
import { parse } from 'yaml';

const skillsDir = fileURLToPath(new URL('../skills/', import.meta.url));
const skillsCli = fileURLToPath(import.meta.resolve('skills/bin/cli.mjs'));
const read = path => readFileSync(new URL(`../${path}`, import.meta.url), 'utf8');
const names = readdirSync(skillsDir, { withFileTypes: true })
  .filter(entry => entry.isDirectory()).map(entry => entry.name).sort();

test('each specialist is a standalone Agent Skill with matching metadata', () => {
  for (const name of names) {
    const text = read(`skills/${name}/SKILL.md`);
    const frontmatter = /^---\r?\n([\s\S]+?)\r?\n---\r?\n/.exec(text);
    assert.ok(frontmatter, `${name}: missing frontmatter`);
    const metadata = parse(frontmatter[1]);
    assert.equal(metadata.name, name);
    assert.match(name, /^[a-z0-9]+(?:-[a-z0-9]+)*$/);
    assert.ok(typeof metadata.description === 'string' && metadata.description.trim().length > 0);
  }
});

test('catalog descriptors pass upstream validation and reject missing ownership', async () => {
  for (const path of ['catalog-info.yaml', 'templates/catalog-info.yaml']) {
    const entity = parse(read(path));
    assert.equal(await componentEntityV1alpha1Validator.check(entity), true);
    delete entity.spec.owner;
    await assert.rejects(() => componentEntityV1alpha1Validator.check(entity), /owner/);
  }
});

test('registries and node template provide usable references and read-only CI', () => {
  const { preferences } = parse(read('standards/libraries.yaml'));
  assert.ok(preferences.every(({ packages, use_when }) => packages.length && use_when.trim()));
  const { tools } = parse(read('standards/tools.yaml'));
  for (const { source, use_when } of Object.values(tools)) {
    assert.equal(new URL(source).protocol, 'https:');
    assert.ok(use_when.trim());
  }
  const workflow = parse(read('templates/node/.github/workflows/check.yml'));
  assert.ok(workflow.on.includes('pull_request'));
  assert.deepEqual(workflow.permissions, { contents: 'read' });
  const recipes = read('templates/node/Justfile');
  for (const { run } of workflow.jobs.check.steps.filter(step => step.run)) {
    assert.ok(recipes.includes(run), `local recipe missing: ${run}`);
  }
});

test('fresh Git project can install one or all skills and resolve activation content', t => {
  const cwd = mkdtempSync(join(tmpdir(), 'engineering-config-'));
  t.after(() => rmSync(cwd, { recursive: true, force: true }));
  execFileSync('git', ['init', '--quiet'], { cwd });
  mkdirSync(join(cwd, '.github'));
  for (const path of ['AGENTS.md', '.github/copilot-instructions.md']) {
    cpSync(new URL(`../${path}`, import.meta.url), join(cwd, path));
  }
  assert.match(readFileSync(join(cwd, '.github/copilot-instructions.md'), 'utf8'), /\(\.\.\/AGENTS\.md\)/);
  const installed = join(cwd, '.agents', 'skills');
  const env = { ...process.env, DISABLE_TELEMETRY: '1', DO_NOT_TRACK: '1' };
  const skill = (...args) => execFileSync(process.execPath, [skillsCli, ...args], {
    cwd, env, encoding: 'utf8',
  });
  const install = name => skill('add', skillsDir, '--skill', name, '--agent', 'codex',
    'github-copilot', '--project', '--copy', '--yes', '--no-config', '--no-telemetry',
    '--no-gitignore', '--no-lockfile');
  install('software-architecture');
  assert.deepEqual(readdirSync(installed), ['software-architecture']);
  install('*');
  install('*');
  assert.deepEqual(readdirSync(installed).sort(), names);
  for (const name of names) {
    assert.equal(readFileSync(join(installed, name, 'SKILL.md'), 'utf8'), read(`skills/${name}/SKILL.md`));
  }
  const activation = skill('use', installed, '--skill', 'software-architecture');
  assert.ok(activation.includes('one authoritative writer'));
  assert.doesNotMatch(activation, /name: frontend-design/);
  cpSync(new URL('./fixtures/headless/', import.meta.url), join(cwd, 'headless'), { recursive: true });
  delete env.NODE_TEST_CONTEXT;
  const compliance = execFileSync(process.execPath, [
    '--test', '--test-reporter=tap', join('headless', 'contract.test.mjs'),
  ], { cwd, env, encoding: 'utf8' });
  assert.match(compliance, /rejects a stale write/);
});

test('canonical guidance connects discovery, human review and the scientific skill', () => {
  const guidance = read('AGENTS.md');
  for (const required of ['discover-before-build', 'source links', 'concrete gap',
    'typed', 'scientific intent', 'Superpowers']) {
    assert.ok(guidance.includes(required), 'Missing policy reference ' + required);
  }
  assert.match(read('skills/discover-before-build/SKILL.md'), /review record/);
  assert.match(read('skills/scientific-computing/SKILL.md'), /AGENTS\.md/);
});

test('reviewed API records retain source, status and verification evidence', () => {
  const { reviews } = parse(read('standards/libraries.yaml'));
  assert.ok(reviews.length);
  for (const record of reviews) {
    assert.ok(['candidate', 'evaluated', 'preferred', 'replacement-candidate'].includes(record.status));
    for (const url of [record.upstream, record.docs]) assert.equal(new URL(url).protocol, 'https:');
    assert.ok(record.version && record.license && record.symbols.length && record.limits && record.decision);
    assert.ok(read(record.evidence).length);
  }
});
