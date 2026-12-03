/**
 * Grounded site guide: deterministic, runs in the browser, no generative model, no network calls.
 * Answers only by pointing to pages published on this site. Patterns, limits and pages are data in
 * site.config.json (client.assistant); wording is data in site.json labels.
 */

export function normalize(text) {
  return String(text)
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLocaleLowerCase()
    .replace(/['\u2018\u2019\u02bc]/g, '')
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
}

export function stem(word) {
  if (word.length > 4 && word.endsWith('ies')) return `${word.slice(0, -3)}y`;
  if (word.length > 5 && word.endsWith('ing')) return word.slice(0, -3);
  if (word.length > 3 && word.endsWith('s') && !word.endsWith('ss')) return word.slice(0, -1);
  return word;
}

function words(text) {
  return normalize(text).split(' ').filter(Boolean).map(stem);
}

export function queryTokens(query, policy) {
  const stop = new Set(policy.stopwords.map(stem));
  return [...new Set(words(query).filter(word => word.length > 1 && !stop.has(word)))];
}

function variants(token, policy) {
  return [token, ...(policy.synonyms[token] || []).map(stem)];
}

function wordMatches(token, list) {
  return list.some(word => word === token || (token.length >= 4 && word.startsWith(token)));
}

function scoreDocument(tokens, fields, policy) {
  let score = 0;
  let matched = 0;
  for (const token of tokens) {
    let best = 0;
    for (const option of variants(token, policy)) {
      for (const [weight, list] of fields) if (weight > best && wordMatches(option, list)) best = weight;
    }
    if (best) { matched += 1; score += best; }
  }
  return {score, coverage: tokens.length ? matched / tokens.length : 0};
}

/**
 * Same-origin path check. Browsers treat "\" like "/" and drop tabs/newlines, so "/\evil.example"
 * or "/<TAB>/evil.example" would leave the site; only plain printable paths starting with one "/" pass.
 */
export function isSitePath(route) {
  return typeof route === 'string' && /^\/(?![/\\])[^\\\s\u0000-\u001f\u007f]*$/.test(route);
}

const safeRoute = isSitePath;

export function buildKnowledge(items, policy) {
  const weights = policy.weights;
  const articles = items.filter(item => safeRoute(item.route)).map(item => ({
    title: item.title,
    route: item.route,
    meta: `${item.category} · ${item.minutes} min read`,
    bonus: 1,
    fields: [[weights.title, words(item.title)], [weights.category, words(item.category)], [weights.excerpt, words(item.excerpt)]],
  }));
  const pages = policy.pages.filter(page => safeRoute(page.route)).map(page => ({
    title: page.title,
    route: page.route,
    meta: page.meta,
    bonus: weights.page_bonus,
    fields: [[weights.title, words(page.title)], [weights.keywords, page.keywords.flatMap(words)]],
  }));
  return [...pages, ...articles];
}

export function search(query, knowledge, policy) {
  const tokens = queryTokens(query, policy);
  if (!tokens.length) return [];
  return knowledge
    .map(doc => ({doc, ...scoreDocument(tokens, doc.fields, policy)}))
    .filter(match => match.score >= policy.min_score && match.coverage >= policy.min_coverage)
    .sort((a, b) => b.score * b.doc.bonus * b.coverage - a.score * a.doc.bonus * a.coverage)
    .slice(0, policy.result_limit)
    .map(match => ({title: match.doc.title, route: match.doc.route, meta: match.doc.meta}));
}

function matchesAny(text, patterns) {
  return patterns.some(pattern => new RegExp(pattern, 'i').test(text));
}

/** Returns {kind, message, sources}. Never returns markup; callers must render with textContent. */
export function respond(rawQuery, knowledge, policy, labels) {
  const query = String(rawQuery ?? '').trim();
  if (!query) return {kind: 'empty', message: labels.assistant_intro, sources: []};
  if (query.length > policy.max_query_chars) return {kind: 'too_long', message: labels.assistant_too_long, sources: []};
  // Fold apostrophe look-alikes (curly, modifier letter, grave/acute, prime, fullwidth) before safety matching.
  const text = query.replace(/[\u2018\u2019\u02bc\u0060\u00b4\u2032\uff07]/g, "'");
  if (matchesAny(text, policy.emergency_patterns)) return {kind: 'emergency', message: labels.assistant_emergency, sources: []};
  if (matchesAny(text, policy.medical_patterns)) {
    return {kind: 'medical', message: labels.assistant_medical, sources: search(query, knowledge, policy)};
  }
  if (matchesAny(text, policy.contact_patterns)) {
    const contact = knowledge.find(doc => doc.route === policy.contact_route);
    return {kind: 'contact', message: labels.assistant_contact, sources: contact ? [{title: contact.title, route: contact.route, meta: contact.meta}] : []};
  }
  if (matchesAny(text, policy.greeting_patterns)) return {kind: 'greeting', message: labels.assistant_greeting, sources: []};
  if (matchesAny(text, policy.help_patterns)) return {kind: 'help', message: labels.assistant_help, sources: []};
  const sources = search(query, knowledge, policy);
  if (!sources.length) return {kind: 'no_match', message: labels.assistant_empty, sources: []};
  return {kind: 'answer', message: labels.assistant_answer, sources};
}
