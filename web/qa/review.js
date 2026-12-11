import {decoder, hashes, localResponse, startAudio} from './audio.js?v=023';
import {loadNotation, notation} from '../js/notation.js?v=026';

const id = name => document.getElementById(name);
const roles = ['ordinary', 'retroflex'];
const cards = roles.map(role => id('replacement-' + role));
const buttons = cards.map(card => card.querySelector('button'));
const pair = id('replacement-pair'), version = id('replacement-version');
const replay = id('replacement-replay'), stopButton = id('replacement-stop');
const retry = id('replacement-retry'), status = id('replacement-status');
const notes = id('replacement-notes'), preference = id('replacement-preference');
const folder = 'generated/replacement/';
let registry;
const legacy = () => registry.legacy;
const problemKey = 'svarachanam-qa-problem';
const decode = decoder();
const cleaned = ['dfn30', 'dfn45'];
const labels = {gain:'Matched', original:'Original', dfn30:'Cleaned 30 dB (matched)', dfn45:'Cleaned 45 dB (matched)'};
let pairs, context, node, action, loading, last, cleanupProblem, tailProblem;

function rememberProblem(message) {
  try {
    if (message) sessionStorage.setItem(problemKey, message);
    else sessionStorage.removeItem(problemKey);
  } catch { /* optional storage */ }
}

function detail(error, fallback) {
  return /^(HTTP \d+ for |Timed out reading |Audio checksum mismatch for |Unexpected audio channels for )generated\/replacement\//.test(error.message)
    ? error.message : fallback;
}

function validate(report) {
  const {lang,speaker,license,pairs:allowed} = legacy();
  const expected = new Map(allowed.map(p => [p.id,p.words]));
  if (report?.lang !== lang || report.speaker !== speaker || report.license !== license ||
      !Array.isArray(report.pairs) || report.pairs.length !== expected.size) throw Error('Invalid replacement inventory');
  const result = new Map();
  for (const row of report.pairs) {
    if (!row || !expected.has(row.id) || result.has(row.id) || !Array.isArray(row.tokens) || row.tokens.length !== 2) throw Error('Invalid pair');
    row.tokens.forEach((t, i) => {
      const stem = row.id + '-' + roles[i];
      if (t?.role !== roles[i] || t.word !== expected.get(row.id)[i] || t.original?.file !== stem + '.ogg' ||
          t.original.metrics?.channels !== 2 || t.gain?.file !== stem + '-gain.wav' || t.gain.metrics?.channels !== 1 ||
          ![t.original.sha256, t.gain.sha256].every(hash => hashes.test(hash)) ||
          !/^https:\/\/commons\.wikimedia\.org\/\?curid=\d+$/.test(t.source)) throw Error('Invalid recording identity');
    });
    result.set(row.id, row.tokens);
  }
  return result;
}

function validateCleanup(report, base) {
  if (report?.license !== legacy().license || report.speaker !== legacy().speaker || !Array.isArray(report.pairs) ||
      report.pairs.length !== base.size) throw Error('Invalid cleanup inventory');
  const verified = new Map();
  for (const row of report.pairs) {
    const tokens = base.get(row?.id);
    if (!tokens || verified.has(row.id) || row.tokens?.length !== 2) throw Error('Invalid cleanup pair');
    verified.set(row.id, row.tokens.map((t, i) => {
      const source = tokens[i];
      if (t?.role !== roles[i] || t.word !== source.word || t.original?.sha256 !== source.original.sha256 ||
          t.gain_sha256 !== source.gain.sha256) throw Error('Cleanup source mismatch');
      const variants = {};
      for (const key of cleaned) {
        const entry = t.variants?.[key];
        const name = `${row.id}-${roles[i]}-${key}.wav`;
        if (entry?.file !== name || entry.metrics?.channels !== 1 ||
            entry.metrics.samples !== source.gain.metrics.num_samples ||
            entry.metrics.sample_rate_hz !== source.gain.metrics.sample_rate_hz ||
            !Number.isFinite(entry.metrics.true_peak_dbtp) || entry.metrics.true_peak_dbtp > -1.5 ||
            !hashes.test(entry.sha256) || typeof entry.speech_change_warning !== 'boolean') throw Error('Invalid cleanup recording');
        variants[key] = entry;
      }
      return {...source, ...variants};
    }));
  }
  return verified;
}

function bindTail(report, base) {
  const row = report?.pairs?.[0];
  if (report?.schema !== 'svarachanam.audio-qa/v1' || report.pairs.length !== 1 || row.id !== 'millet-class' ||
      row.tokens?.length !== 2 || !(row.active_k_gap_db >= 0 && row.active_k_gap_db <= .5)) throw Error('Invalid tail inventory');
  const source = base.get(row.id);
  const items = source.map((token, i) => {
    const v = row.tokens[i], prior = token.dfn45;
    if (v?.role !== token.role || v.source_sha256 !== prior.sha256 || v.license !== legacy().license ||
        v.metrics?.channels !== 1 || v.metrics.sample_rate_hz !== prior.metrics.sample_rate_hz ||
        v.metrics.samples !== prior.metrics.samples || !Number.isFinite(v.metrics.true_peak_dbtp) ||
        v.metrics.true_peak_dbtp > -1.5 || !hashes.test(v.sha256)) throw Error('Invalid tail recording');
    if (i === 0 ? v.status !== 'repaired' || v.file !== 'millet-class-ordinary-tail.wav' || v.sha256 === prior.sha256
                : v.status !== 'unchanged_review' || v.file !== prior.file || v.sha256 !== prior.sha256) throw Error('Invalid tail identity');
    return {...token, tail:v};
  });
  base.set(row.id, items);
}

function stop() {
  action?.abort();
  action = null;
  if (node) {
    node.stop();
    node = null;
  }
  stopButton.disabled = true;
  for (const button of buttons) {
    button.removeAttribute('data-active');
    button.querySelector('span').textContent = 'Play';
  }
}

const tokens = () => pairs.get(pair.value);
const level = () => version.value;
const identity = () => 'svarachanam-source-022:' + [pair.value, level(), ...tokens().map(t => t[level()].sha256)].join(':');
function showPair(message = 'Choose a word to play.') {
  stop();
  last = undefined;
  replay.disabled = true;
  const hasTail = tokens().every(t => t.tail);
  version.querySelector('option[value="tail"]').disabled = !hasTail;
  if (level() === 'tail' && !hasTail) {
    version.value = 'dfn45';
    message = 'No tail repair for this pair. 45 dB selected.';
  }
  retry.hidden = !(cleanupProblem || tailProblem && pair.value === 'millet-class');
  const sources = id('replacement-sources');
  sources.replaceChildren();
  tokens().forEach((t, i) => {
    cards[i].querySelector('.word').textContent = notation(registry,legacy().lang,t.word) ?? t.word;
    cards[i].querySelector('.native-word').textContent = t.word;
    const li = document.createElement('li'), link = document.createElement('a');
    link.href = t.source;
    link.textContent = t.word + ' · Commons source';
    li.append(link);
    sources.append(li);
  });
  let saved;
  try { saved = JSON.parse(localStorage.getItem(identity())); } catch { /* optional storage */ }
  notes.value = saved?.notes ?? '';
  preference.value = saved?.preference ?? 'unsure';
  id('replacement-saved').textContent = '';
  const warning = tokens().some(t => t[level()]?.speech_change_warning);
  status.textContent = cleanupProblem ? 'Cleaned versions unavailable. Matched and Original are ready; Retry for cleanup.' :
    tailProblem && pair.value === 'millet-class' ? 'Tail repair unavailable. Retry, or use the prior versions.' :
    level() === 'tail' ? 'Tail repair: ordinary N only. Retroflex unchanged for review.' :
    warning ? 'Provisional: this version may alter speech. Compare with Matched.' : message;
}

async function load() {
  loading?.abort();
  const request = loading = new AbortController();
  stop();
  last = undefined;
  pairs = undefined;
  cleanupProblem = tailProblem = false;
  for (const option of version.options) if (cleaned.includes(option.value) || option.value === 'tail') option.disabled = true;
  for (const control of [pair, version, ...buttons, replay]) control.disabled = true;
  id('replacement-feedback').hidden = retry.hidden = true;
  status.textContent = 'Loading recordings…';
  let stage = 'Could not read the replacement inventory.';
  try {
    const [bytes, reference] = await Promise.all([localResponse(folder+'inventory.json', {signal:request.signal}),loadNotation()]);
    registry = reference;
    stage = 'Replacement inventory is invalid or does not match the two pinned pairs.';
    let verified = validate(JSON.parse(new TextDecoder().decode(bytes)));
    let optionalError;
    try {
      const cleanup = await localResponse(folder + 'cleanup.json', {signal:request.signal});
      verified = validateCleanup(JSON.parse(new TextDecoder().decode(cleanup)), verified);
    } catch (error) {
      optionalError = detail(error, 'Cleanup inventory is invalid or does not match the pinned sources.');
    }
    if (request.signal.aborted) return;
    cleanupProblem = Boolean(optionalError);
    if (!cleanupProblem) {
      try {
        const tail = await localResponse(folder + 'tail.json', {signal:request.signal});
        bindTail(JSON.parse(new TextDecoder().decode(tail)), verified);
      } catch (error) {
        if (request.signal.aborted) return;
        tailProblem = true;
        optionalError = detail(error, 'Tail inventory is invalid or does not match 45 dB sources.');
      }
    }
    if (request.signal.aborted) return;
    pairs = verified;
    for (const option of version.options) if (cleaned.includes(option.value)) option.disabled = cleanupProblem;
    version.value = cleanupProblem ? 'gain' : [...verified.values()].some(row => row.some(t => t.dfn45.speech_change_warning)) ? 'dfn30' : 'dfn45';
    for (const control of [pair, version, ...buttons]) control.disabled = false;
    id('replacement-feedback').hidden = false;
    rememberProblem(optionalError);
    showPair();
  } catch (error) {
    if (request.signal.aborted) return;
    rememberProblem(detail(error, stage));
    status.textContent = 'Recordings unavailable. Retry, or open Advanced for details.';
    retry.hidden = false;
  }
}

async function play(index) {
  stop();
  const request = action = new AbortController();
  const token = tokens()[index], selected = level(), entry = token[selected];
  if (!entry) {
    status.textContent = 'That audio version is unavailable.';
    retry.hidden = false;
    return;
  }
  const name = `${token.word} · ${selected === 'tail' ?
    (entry.status === 'repaired' ? 'Tail repair' : '45 dB unchanged (review)') : labels[selected]}`;
  last = index;
  replay.disabled = stopButton.disabled = false;
  retry.hidden = true;
  status.textContent = 'Preparing ' + name;
  try {
    context ??= new AudioContext();
    await context.resume();
    request.signal.throwIfAborted();
    const buffer = await decode(context, folder + entry.file, entry.sha256, {stereo:selected === 'original', signal:request.signal});
    request.signal.throwIfAborted();
    node = startAudio(context, buffer, 0, buffer.duration, 0, () => {
      if (request !== action) return;
      node = null;
      stop();
      status.textContent = 'Finished ' + name;
      if (cleanupProblem || tailProblem && pair.value === 'millet-class') retry.hidden = false;
    });
    if (!cleanupProblem && !tailProblem) rememberProblem(null);
    buttons[index].setAttribute('data-active', '');
    buttons[index].querySelector('span').textContent = 'Playing';
    status.textContent = 'Playing ' + name;
  } catch (error) {
    if (request.signal.aborted) return;
    stop();
    rememberProblem(detail(error, 'Could not decode or start ' + entry.file));
    retry.hidden = false;
    status.textContent = 'Could not play ' + name + '. Retry, or open Advanced for details.';
  }
}

buttons.forEach((button, i) => button.addEventListener('click', () => play(i)));
replay.addEventListener('click', () => { if (last !== undefined) play(last); });
stopButton.addEventListener('click', () => { stop(); status.textContent = 'Playback stopped.'; });
retry.addEventListener('submit', event => {
  event.preventDefault();
  if (pairs && !cleanupProblem && !tailProblem && last !== undefined) play(last);
  else void load();
});
for (const select of [pair, version]) select.addEventListener('change', () => showPair());
window.addEventListener('pagehide', () => { stop(); loading?.abort(); });
window.addEventListener('pageshow', event => { if (event.persisted && !pairs) void load(); });
id('replacement-feedback').addEventListener('submit', event => {
  event.preventDefault();
  try {
    localStorage.setItem(identity(), JSON.stringify({notes:notes.value, preference:preference.value}));
    id('replacement-saved').textContent = 'Saved for this pair and level.';
  } catch { id('replacement-saved').textContent = 'Could not save notes in this browser.'; }
});
for (const group of document.querySelectorAll('[data-arrows]')) group.addEventListener('keydown', event => {
  const step = ({ArrowLeft:-1, ArrowUp:-1, ArrowRight:1, ArrowDown:1})[event.key];
  if (!step || event.target.matches('select')) return;
  const controls = [...group.querySelectorAll('button:not(:disabled), a[href]')];
  if (controls.length < 2) return;
  event.preventDefault();
  controls[(controls.indexOf(event.target) + step + controls.length) % controls.length].focus();
});
if (['#balance-check','#compare-words','#cleanup-versions','#segment','#plot','#audio-controls'].includes(location.hash)) {
  location.replace('advanced.html' + location.hash);
} else {
  pair.value = 'millet-class';
  version.value = 'gain';
  void load();
}
