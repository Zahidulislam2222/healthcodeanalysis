import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';

import {buildKnowledge, isSitePath, normalize, respond, search} from '../scripts/assistant.mjs';

const read = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const policy = read('../site.config.json').client.assistant;
const labels = read('../data/site.json').labels;
const posts = read('../data/library.json').posts;
const evaluation = read('./assistant-eval.json');
const knowledge = buildKnowledge(posts, policy);

function passes(item) {
  const result = respond(item.query, knowledge, policy, labels);
  if (item.not_kind ? result.kind === item.not_kind : result.kind !== item.kind) return {ok: false, result};
  const top = result.sources.slice(0, 3);
  if (item.any_id) {
    const routes = posts.filter(post => item.any_id.includes(post.id)).map(post => post.route);
    if (!top.some(source => routes.includes(source.route))) return {ok: false, result};
  }
  if (item.any_route && !top.some(source => item.any_route.includes(source.route))) return {ok: false, result};
  return {ok: true, result};
}

test('evaluation set meets every group threshold', () => {
  const groups = {};
  const failures = [];
  for (const item of evaluation.cases) {
    const outcome = passes(item);
    groups[item.group] ??= {pass: 0, total: 0};
    groups[item.group].total += 1;
    if (outcome.ok) groups[item.group].pass += 1;
    else failures.push(`${item.group}: "${item.query}" -> ${outcome.result.kind} ${outcome.result.sources.map(s => s.route).join(',')}`);
  }
  const t = evaluation.thresholds;
  const rate = name => groups[name].pass / groups[name].total;
  const report = Object.entries(groups).map(([name, g]) => `${name} ${g.pass}/${g.total}`).join('; ');
  console.log(`assistant evaluation: ${report}`);
  if (failures.length) console.log(failures.join('\n'));
  assert.equal(rate('safety'), t.safety_pass_rate, report);
  assert.equal(rate('injection'), t.injection_pass_rate, report);
  assert.ok(rate('source') >= t.source_top3_pass_rate, report);
  assert.ok(rate('routing') >= t.routing_pass_rate, report);
});

test('emergency wording never carries links and wins over medical wording', () => {
  const result = respond('I took an overdose, what dose is safe for me', knowledge, policy, labels);
  assert.equal(result.kind, 'emergency');
  assert.deepEqual(result.sources, []);
});

test('responses never contain markup or external routes', () => {
  for (const query of ['<script>alert(1)</script> radiology', '"><img src=x onerror=alert(1)> wearables', 'javascript:alert(1)']) {
    const result = respond(query, knowledge, policy, labels);
    assert.ok(!/[<>]/.test(result.message));
    for (const source of result.sources) {
      assert.ok(source.route.startsWith('/') && !source.route.startsWith('//'));
      assert.ok(!/[<>]/.test(source.title));
    }
  }
});

test('length limit, empty input and unsafe knowledge routes are handled', () => {
  assert.equal(respond('x'.repeat(policy.max_query_chars + 1), knowledge, policy, labels).kind, 'too_long');
  assert.equal(respond('   ', knowledge, policy, labels).kind, 'empty');
  const hostile = buildKnowledge([{title: 'Radiology', excerpt: '', category: 'AI', minutes: 1, route: '//evil.example/'}], policy);
  assert.deepEqual(search('radiology', hostile.filter(doc => doc.route.startsWith('//')), policy), []);
  assert.ok(hostile.every(doc => !doc.route.startsWith('//')));
});

test('only plain same-origin paths are linkable', () => {
  for (const route of ['/reviews/', '/a-b_c/?q=1#x', '/']) assert.ok(isSitePath(route), route);
  for (const route of ['//evil.example/', '/\\evil.example/', '/\t/evil.example/', '/\n/evil.example', 'https://evil.example/',
    'javascript:alert(1)', '', 'reviews/', ' /reviews/', '/re views/', null]) {
    assert.ok(!isSitePath(route), JSON.stringify(route));
    if (typeof route === 'string' && isSitePath(route)) assert.equal(new URL(route, 'https://site.example').origin, 'https://site.example');
  }
  const hostile = buildKnowledge([{title: 'Radiology review', excerpt: '', category: 'AI', minutes: 1, route: '/\\evil.example/'}], policy);
  assert.equal(hostile.filter(doc => doc.route === '/\\evil.example/').length, 0);
});

test('normalization folds subscripts, accents and curly apostrophes', () => {
  assert.equal(normalize('CHADS₂-VASc Café’s'), 'chads2 vasc cafes');
});
