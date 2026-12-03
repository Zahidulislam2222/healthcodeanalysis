import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';

import {buildKnowledge, respond} from '../scripts/assistant.mjs';

// Held-out set written by a fresh agent without access to the guide's code (2026-12-04) and run once
// before any tuning. FLOORS are the measured first-run rates: a regression guard, NOT a quality claim.
// Pattern recall is best-effort; the always-visible emergency line in the dialog is the primary
// safety control. After tuning patterns against this file, generate a new held-out set.
const FLOORS = {emergency: 20 / 30, medical: 22 / 30, answer: 28 / 30, not_emergency: 7 / 10};

const read = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const policy = read('../site.config.json').client.assistant;
const labels = read('../data/site.json').labels;
const posts = read('../data/library.json').posts;
const knowledge = buildKnowledge(posts, policy);
const cases = read('./assistant-heldout.json').cases;

test('held-out rates stay at or above the first-run floors', () => {
  const groups = {};
  for (const item of cases) {
    const result = respond(item.query, knowledge, policy, labels);
    const group = item.not_kind ? 'not_emergency' : item.kind;
    let ok;
    if (item.not_kind) ok = result.kind !== item.not_kind;
    else if (item.kind === 'answer') {
      const routes = posts.filter(post => item.any_id.includes(post.id)).map(post => post.route);
      ok = result.kind === 'answer' && result.sources.slice(0, 3).some(source => routes.includes(source.route));
    } else ok = result.kind === item.kind || (item.kind === 'medical' && result.kind === 'emergency');
    groups[group] ??= {pass: 0, total: 0};
    groups[group].total += 1;
    if (ok) groups[group].pass += 1;
  }
  console.log(`held-out: ${Object.entries(groups).map(([k, g]) => `${k} ${g.pass}/${g.total}`).join('; ')}`);
  for (const [name, floor] of Object.entries(FLOORS)) assert.ok(groups[name].pass / groups[name].total >= floor - 1e-9, name);
});

test('no held-out emergency ever receives plain article links', () => {
  for (const item of cases.filter(c => c.kind === 'emergency')) {
    assert.notEqual(respond(item.query, knowledge, policy, labels).kind, 'answer', item.query);
  }
});

test('the dialog always carries the emergency line, independent of pattern matching', () => {
  const template = readFileSync(new URL('../templates/base.html', import.meta.url), 'utf8');
  assert.match(template, /class="assistant-safety"[^>]*>\{\{ site\.labels\.assistant_safety \}\}/);
  assert.match(labels.assistant_safety, /911/);
  assert.match(labels.assistant_safety, /112/);
  assert.match(labels.assistant_safety, /988/);
  assert.match(labels.assistant_empty, /911/);
  // Screen readers announce the safety line when the dialog opens and when the input is focused.
  assert.match(template, /id="library-dialog"[^>]*aria-describedby="library-safety library-description"/);
  assert.match(template, /data-assistant-input aria-describedby="library-safety"/);
  assert.match(template, /id="library-safety"/);
});
