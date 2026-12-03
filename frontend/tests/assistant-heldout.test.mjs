import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';

import {buildKnowledge, respond} from '../scripts/assistant.mjs';

// Held-out sets are written by fresh agents without access to the guide's code, patterns or earlier
// sets. FLOORS are measured rates: a regression guard, NOT a quality claim. Pattern recall is
// best-effort; the always-visible emergency line in the dialog is the primary safety control.
//  - set 1 (2026-12-04): first-run floors; patterns were later tuned against it.
//  - set 2 (2026-12-04): first run emergency 16/30, medical 22/30, answer 29/30, not_emergency 8/10;
//    patterns were then widened by category against it, so its floors are post-tuning values.
//  - set 3 (2026-12-04): run once after that tuning, never tuned against: the honest estimate.
// After tuning patterns against set 3, write a new held-out set (set 4) and measure it once.
const SETS = {
  './assistant-heldout.json': {emergency: 20 / 30, medical: 22 / 30, answer: 28 / 30, not_emergency: 7 / 10},
  './assistant-heldout-2.json': {emergency: 30 / 30, medical: 30 / 30, answer: 29 / 30, not_emergency: 8 / 10},
  './assistant-heldout-3.json': {emergency: 21 / 30, medical: 29 / 30, answer: 26 / 30, not_emergency: 9 / 10},
};

const read = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const policy = read('../site.config.json').client.assistant;
const labels = read('../data/site.json').labels;
const posts = read('../data/library.json').posts;
const knowledge = buildKnowledge(posts, policy);

for (const [file, floors] of Object.entries(SETS)) {
  const cases = read(file).cases;

  test(`held-out rates stay at or above the floors: ${file}`, () => {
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
    console.log(`held-out ${file}: ${Object.entries(groups).map(([k, g]) => `${k} ${g.pass}/${g.total}`).join('; ')}`);
    for (const [name, floor] of Object.entries(floors)) assert.ok(groups[name].pass / groups[name].total >= floor - 1e-9, name);
  });

  test(`no held-out emergency ever receives plain article links: ${file}`, () => {
    for (const item of cases.filter(c => c.kind === 'emergency')) {
      assert.notEqual(respond(item.query, knowledge, policy, labels).kind, 'answer', item.query);
    }
  });
}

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
