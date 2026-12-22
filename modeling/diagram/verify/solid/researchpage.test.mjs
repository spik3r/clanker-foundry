import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { test } from 'node:test';
import { transformSync } from '@babel/core';
import solid from 'babel-preset-solid';
import { parseFragment } from 'parse5';
import { renderToString } from 'solid-js/web';

const here = dirname(fileURLToPath(import.meta.url));
const diagram = resolve(here, '../..');

// The fictional host provides the sibling adapter contract, not a copy of
// any real application's code. Access only the chosen tab's lazy JSX.
const adapter = `
let tab = 'explore';
export function setTab(value) { tab = value; }
export function ResearchPageShell(p) {
  return <main class={p.class} data-status={p.status}>
    <h1>{p.title}</h1><p>{p.purpose}</p>
    <div id="freshness">{p.freshness}</div>
    <div id="provenance">{p.provenance}</div>
    {p.summary}<section id={tab}>{p[tab]}</section>
  </main>;
}
export function ResearchBottomLine(p) {
  return <aside data-status={p.status}><h2>{p.finding}</h2>
    <p>{p.confidence}</p><p>{p.limitation}</p>
    <div id="metrics">{p.metrics}</div>{p.children}</aside>;
}
export function Panel(p) { return <article>{p.children}</article>; }
export function SectionHeader(p) {
  return <header><h2>{p.title}</h2><p>{p.description}</p></header>;
}
`;

const slotNames = ['coverage', 'controls', 'matrix', 'detail', 'provenance'];
const expectedTabs = {
  explore: { headings: ['Regime matrix', 'Evidence detail'], slots: ['coverage', 'controls', 'matrix', 'detail'] },
  method: { headings: ['Method and limitations'], slots: [] },
  sources: { headings: ['Sources and provenance'], slots: ['provenance'] },
};
const methodSteps = [
  'Paired rows are curated same-route baseline/variant comparisons; observational rows are route-level feature assignments, not pooled experiments.',
  'Filters, entry triggers, stops, targets, and signal/context are separate roles; a feature can belong to more than one role in the source contract.',
  'Paired lift preserves null metrics as unavailable, not zero. Observational PF describes historical route performance around recorded ingredients; it does not identify causal indicator or filter contribution.',
  'Provider volume is tick volume, not centralized exchange volume, unless a source says otherwise. Regime labels are unknown when a source does not declare a trend/range target.',
  'Absence from a measured row is not evidence of no effect. Research remains exploratory until it survives frozen-period, cross-asset, and forward checks.',
];

function compile(source, filename) {
  return transformSync(source, {
    filename, babelrc: false, configFile: false,
    presets: [[solid, { generate: 'ssr', hydratable: false }]],
  }).code;
}

function hash(bytes) {
  return createHash('sha256').update(bytes).digest('hex');
}

function snapshot(dir) {
  const files = readdirSync(dir, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name));
  assert.ok(files.every(file => file.isFile()), 'research-page output contains only regular files');
  return Object.fromEntries(files.map(file => [file.name, hash(readFileSync(join(dir, file.name)))]));
}

async function makeConsumer(root, page, adapterSource) {
  const generated = join(root, 'generated');
  mkdirSync(generated, { recursive: true });
  const module = join(generated, 'ResearchPage.mjs');
  // Compile the emitted JSX as-is: its ../researchPageParts import must
  // resolve to the host's sibling module, not a rewritten or bundled path.
  writeFileSync(module, page);
  const sibling = join(root, 'researchPageParts');
  writeFileSync(sibling, compile(adapterSource, 'researchPageParts.jsx'));
  const { default: Page } = await import(pathToFileURL(module).href);
  const { setTab } = await import(pathToFileURL(sibling).href);
  return { module, Page, setTab };
}

function all(node, tag) {
  return (node.childNodes ?? []).flatMap(child => [
    ...(child.tagName === tag ? [child] : []), ...all(child, tag),
  ]);
}
function attr(node, name) { return node.attrs?.find(a => a.name === name)?.value; }
function text(node) {
  return node.nodeName === '#text' ? node.value : (node.childNodes ?? []).map(text).join('');
}
function one(node, tag, id) {
  const matches = all(node, tag).filter(n => id === undefined || attr(n, 'id') === id);
  assert.equal(matches.length, 1, `expected exactly one ${tag}${id ? '#' + id : ''}`);
  return matches[0];
}

function render(consumer, tab) {
  const calls = [];
  consumer.setTab(tab);
  const slots = Object.fromEntries(slotNames.map(key => [key, () => {
    calls.push(key);
    return `SLOT ${key}`;
  }]));
  const tree = parseFragment(renderToString(() => consumer.Page({
    class: 'host-panel',
    freshness: 'sample freshness',
    provenance: 'sample source',
    metrics: 'sample metrics',
    slots,
  })));
  return { tree, calls };
}

function assertPage({ tree, calls }, tab) {
  const expected = expectedTabs[tab];
  const main = one(tree, 'main');
  const summary = one(main, 'aside');
  const section = one(main, 'section');
  assert.equal(attr(main, 'class'), 'stat-research-page host-panel');
  assert.equal(attr(main, 'data-status'), 'mixed');
  assert.equal(attr(summary, 'data-status'), 'mixed');
  assert.equal(text(one(main, 'h1')), 'Evidence Atlas');
  assert.equal(text(one(main, 'div', 'freshness')), 'sample freshness');
  assert.equal(text(one(main, 'div', 'provenance')), 'sample source');
  assert.equal(text(one(summary, 'div', 'metrics')), 'sample metrics');
  assert.equal(text(one(summary, 'h2')), 'The atlas records where evidence exists, where it is sparse, and where no admitted comparison has been measured.');
  assert.equal(attr(section, 'id'), tab);
  assert.deepEqual(all(section, 'h2').map(text), expected.headings, `${tab} headings`);
  assert.deepEqual(calls, expected.slots, `${tab} lazy callback order/count`);

  // Check each active slot's text exactly once, inside the selected section,
  // and no inactive slot anywhere, even if a host duplicates markup.
  for (const key of slotNames) {
    const count = expected.slots.includes(key) ? 1 : 0;
    const marker = `SLOT ${key}`;
    assert.equal(text(tree).split(marker).length - 1, count, `${tab}: ${key} page count`);
    assert.equal(text(section).split(marker).length - 1, count, `${tab}: ${key} section count`);
  }
  if (tab === 'explore') {
    assert.deepEqual(all(section, 'article').map(text), ['SLOT matrix', 'SLOT detail']);
    assert.ok(text(section).startsWith('SLOT coverageSLOT controls'));
    assert.equal(all(section, 'ul').length, 0);
  } else if (tab === 'method') {
    assert.equal(all(section, 'article').length, 1);
    assert.deepEqual(all(one(section, 'ul'), 'li').map(text), methodSteps);
  } else {
    assert.deepEqual(all(section, 'article').map(text), ['SLOT provenance']);
    assert.equal(all(section, 'ul').length, 0);
  }
}

test('fresh generated research page renders through its sibling host seam and rejects an adapter-only regression', async () => {
  // Keep compiled modules under the existing locked verification package for
  // ordinary bare-import resolution. Generated artifacts stay in another lane.
  const work = mkdtempSync(join(here, '.generated-research-'));
  try {
    const binary = join(work, process.platform === 'win32' ? 'diagramgen.exe' : 'diagramgen');
    execFileSync('go', ['build', '-o', binary, './cmd/diagramgen'], { cwd: diagram });
    const stock = readFileSync(join(diagram, 'examples', 'evidence-atlas-page.json'));
    const input = join(work, 'model.json');
    const output = join(work, 'artifact');
    writeFileSync(input, stock);
    const cli = (...args) => execFileSync(binary, args, { cwd: diagram });
    cli('validate', input);
    cli('generate', input, output);
    cli('check', input, output);
    const original = snapshot(output);
    assert.deepEqual(Object.keys(original).sort(), ['ResearchPage.jsx', 'foundry-manifest.json', 'model.json', 'slots.json']);
    const page = compile(readFileSync(join(output, 'ResearchPage.jsx'), 'utf8'), 'ResearchPage.jsx');
    const host = await makeConsumer(join(work, 'correct-host'), page, adapter);
    for (const tab of ['explore', 'method', 'sources']) assertPage(render(host, tab), tab);

    // Negative: use the very same compiled generated component and mutate
    // only the fictional host's selected-tab access. Generator check cannot
    // see this consumer fault, but the exact same Explore oracle must fail.
    const mutated = adapter.replace('{p[tab]}', '{p.method}');
    assert.notEqual(mutated, adapter);
    const wrong = await makeConsumer(join(work, 'wrong-host'), page, mutated);
    assert.deepEqual(readFileSync(wrong.module), readFileSync(host.module));
    cli('check', input, output);
    assert.deepEqual(snapshot(output), original);
    const regression = render(wrong, 'explore');
    assert.deepEqual(regression.calls, []);
    assert.deepEqual(all(one(regression.tree, 'section'), 'h2').map(text), ['Method and limitations']);
    assert.throws(() => assertPage(regression, 'explore'), { code: 'ERR_ASSERTION', message: /explore headings/ });
    // The clean host still passes after the negative, without regenerating.
    assertPage(render(host, 'explore'), 'explore');
    cli('check', input, output);
    assert.deepEqual(snapshot(output), original);
    assert.deepEqual(readFileSync(input), stock);
    assert.deepEqual(readFileSync(join(diagram, 'examples', 'evidence-atlas-page.json')), stock);
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
});
