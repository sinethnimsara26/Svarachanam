import {decoder, hashes, localResponse, startAudio} from './audio.js?v=023';
import {loadNotation, notation} from '../js/notation.js?v=026';

const id = name => document.getElementById('batch-' + name);
const roles = ['dental','retroflex'];
const folder = 'generated/nasal-026/';
const cards = roles.map(id), plays = cards.map(card => card.querySelector('button'));
const pickup = id('pair'), version = id('version'), status = id('status');
const retry = id('retry'), decode = decoder();
const language = new Intl.DisplayNames(['en'], {type:'language'});
const licenseLinks = {'CC0-1.0':'https://creativecommons.org/publicdomain/zero/1.0/',
  'CC-BY-SA-4.0':'https://creativecommons.org/licenses/by-sa/4.0/',
  'CC-BY-SA-3.0':'https://creativecommons.org/licenses/by-sa/3.0/',
  'CC-BY-4.0':'https://creativecommons.org/licenses/by/4.0/'};
let pairs = [], policy, context, source, loading, request, last;

function validate(report, registry) {
  if (report?.schema !== 'svarachanam.nasal-batch/v1' || !/^pilot-\d+$/.test(report.policy) ||
      !Array.isArray(report.pairs) || !report.pairs.length || report.pairs.length > 12) throw Error('Invalid batch inventory');
  const ids = new Set();
  const allowed = registry.contrasts.find(c => c.id === 'nasal-dental-retroflex');
  for (const p of report.pairs) {
    if (!p || p.contrast !== allowed?.id || !/^[a-z][a-z0-9-]{1,50}$/.test(p.id) || ids.has(p.id) ||
        !/^[a-z]{2}$/.test(p.lang) || !Object.hasOwn(licenseLinks,p.license) || typeof p.speaker !== 'string' || !p.speaker ||
        !Array.isArray(p.tokens) || p.tokens.length !== 2) throw Error('Invalid pair');
    ids.add(p.id);
    p.tokens.forEach((t, i) => {
      if (!t || t.role !== allowed.roles[i] || t.role !== roles[i] || typeof t.native !== 'string' ||
          typeof t.deva !== 'string' || !notation(registry,p.lang,t.native) ||
          notation(registry,p.lang,t.native).normalize('NFC') !== t.deva.normalize('NFC') ||
          !hashes.test(t.sha256) || !/^https:\/\/commons\.wikimedia\.org\/\?curid=\d+$/.test(t.source) ||
          typeof t.ipa !== 'string' || typeof t.meaning !== 'string' || t.qualification?.status === 'REJECT') throw Error('Invalid word');
      for (const v of ['preferred','source']) {
        const a = t.assets?.[v];
        if (a?.file !== `${p.id}-${roles[i]}-${v}.wav` || !hashes.test(a.sha256)) throw Error('Invalid audio identity');
      }
    });
  }
  return report;
}

const current = () => pairs[Number(pickup.value)];
const identity = (pair) => ['svarachanam-batch-026',policy,pair.id,'preferred',...pair.tokens.map(t=>t.assets.preferred.sha256)].join(':');
function saved(pair) {
  try { return JSON.parse(localStorage.getItem(identity(pair))); } catch { return null; }
}
function progress() {
  const records = pairs.map(saved);
  const flagged = records.filter(r => r?.state === 'flag').length;
  const reviewed = records.filter(r => r?.state === 'accept' || r?.state === 'flag').length;
  id('count').textContent = `${reviewed}/${pairs.length} reviewed · ${flagged} flagged`;
  const state = saved(current())?.state;
  id('feedback-status').textContent = state === 'accept' ? 'Accepted for your listening only.' :
    state === 'flag' ? 'Issue flagged for review.' : state === 'skip' ? 'Skipped / unsure.' : '';
  id('undo').disabled = !state;
  for (const key of ['accept','flag','skip']) id(key).setAttribute('aria-pressed', String(state === key));
}
function record(state, extra = {}) {
  if (version.value !== 'preferred') return;
  try {
    const pair = current();
    localStorage.setItem(identity(pair), JSON.stringify({id:pair.id,version:'preferred',
      hashes:pair.tokens.map(t => t.assets.preferred.sha256),state,...extra}));
    id('flag-form').hidden = true;
    progress();
  } catch { id('feedback-status').textContent = 'Notes could not be saved in this browser.'; }
}
function stop() {
  request?.abort(); request = undefined;
  if (source) { source.stop(); source = undefined; }
  id('stop').disabled = true;
  for (const b of plays) { b.removeAttribute('data-active'); b.querySelector('span').textContent = 'Play'; }
}
function clearPlay() {
  stop(); last = undefined;
  id('replay').disabled = retry.hidden = true;
}
function display() {
  clearPlay(); version.value = 'preferred';
  const pair = current(), i = Number(pickup.value);
  id('prev').disabled = i === 0; id('next').disabled = i === pairs.length-1;
  id('flag-form').hidden = true; id('feedback').hidden = false;
  pair.tokens.forEach((t, j) => {
    const word = cards[j].querySelector('.word'), native = cards[j].querySelector('.native-word');
    word.textContent = t.deva; word.lang = pair.lang+'-Deva';
    native.replaceChildren();
    const spelling = document.createElement('span'); spelling.lang = pair.lang; spelling.textContent = t.native;
    native.append(spelling, ' · ' + t.ipa);
  });
  const rights = document.createElement('a'); rights.href=licenseLinks[pair.license]; rights.textContent=pair.license;
  id('provenance').replaceChildren(language.of(pair.lang) + ' · ' + pair.speaker + ' · ', rights,
    '. Session, dialect and spoken labels unverified. Preferred is gain-only.');
  id('links').replaceChildren(...pair.tokens.map(t => {
    const li = document.createElement('li'), a = document.createElement('a');
    a.href=t.source; a.textContent=t.native+' — '+t.meaning; a.lang=pair.lang; li.append(a); return li;
  }));
  status.textContent = 'Preferred: matched gain. Choose a word to play.';
  progress();
}
async function load() {
  clearPlay(); loading?.abort(); const task = loading = new AbortController();
  pairs = []; pickup.disabled = true; pickup.replaceChildren();
  for (const button of [...plays,id('prev'),id('next')]) button.disabled = true;
  id('sources').hidden = id('feedback').hidden = id('flag-form').hidden = true;
  status.textContent = 'Loading new batch…';
  try {
    const [bytes, registry] = await Promise.all([localResponse(folder+'inventory.json',{signal:task.signal}),loadNotation()]);
    const data = validate(JSON.parse(new TextDecoder().decode(bytes)),registry);
    if (task.signal.aborted) return;
    pairs = data.pairs; policy = data.policy;
    pickup.replaceChildren(...pairs.map((p,i)=>new Option(`${i+1}/${pairs.length} · ${language.of(p.lang)} · ${p.tokens.map(t=>t.deva).join(' / ')}`,i)));
    for (const control of [pickup,...plays]) control.disabled = false;
    id('sources').hidden = false;
    display();
  } catch (error) {
    if (task.signal.aborted) return;
    status.textContent = 'New batch unavailable (' + error.message + '). Retry, or choose Tamil review above.';
    retry.hidden = false;
  }
}
async function play(i) {
  stop(); const task = request = new AbortController();
  const t = current().tokens[i], v = version.value, entry = t.assets[v];
  const name = t.deva + (v === 'preferred' ? ' · Preferred' : ' · Original level');
  last = i; retry.hidden = true; id('replay').disabled = id('stop').disabled = false;
  status.textContent = 'Preparing ' + name;
  try {
    context ??= new AudioContext(); await context.resume(); task.signal.throwIfAborted();
    const buffer = await decode(context,folder+'media/'+entry.file,entry.sha256,{signal:task.signal});
    task.signal.throwIfAborted();
    source = startAudio(context,buffer,0,buffer.duration,0,()=>{
      if (task!==request) return;
      source=undefined; stop(); status.textContent='Finished '+name;
    });
    plays[i].setAttribute('data-active',''); plays[i].querySelector('span').textContent='Playing';
    status.textContent='Playing '+name;
  } catch {
    if (task.signal.aborted) return;
    stop(); retry.hidden=false; status.textContent='Could not play '+name+'. Retry.';
  }
}
plays.forEach((button,i)=>button.addEventListener('click',()=>play(i)));
pickup.addEventListener('change',display);
for (const [key,step] of [['prev',-1],['next',1]]) id(key).addEventListener('click',()=>{
  pickup.selectedIndex+=step; display();
  if (id(key).disabled) pickup.focus();
});
version.addEventListener('change',()=>{
  clearPlay(); id('flag-form').hidden=true; id('feedback').hidden=version.value!=='preferred';
  status.textContent = version.value==='preferred' ? 'Preferred: matched gain.' : 'Original level. Switch to Preferred to review.';
});
id('sources').addEventListener('toggle',()=>{
  if (!id('sources').open && version.value!=='preferred') {
    clearPlay(); version.value='preferred'; id('feedback').hidden=false; status.textContent='Preferred: matched gain.';
  }
});
id('replay').addEventListener('click',()=>play(last));
id('stop').addEventListener('click',()=>{stop(); status.textContent='Playback stopped.';});
retry.addEventListener('submit',event=>{event.preventDefault(); if (last===undefined || !pairs.length) void load(); else play(last);});
id('accept').addEventListener('click',()=>record('accept'));
id('skip').addEventListener('click',()=>record('skip'));
id('flag').addEventListener('click',()=>{
  const row=saved(current());
  id('note').value=row?.note??''; id('affected').value=row?.token??'both'; id('reason').value=row?.reason??'noise';
  id('flag-form').hidden=false; id('affected').focus();
});
id('flag-form').addEventListener('submit',e=>{e.preventDefault(); record('flag',{token:id('affected').value,reason:id('reason').value,note:id('note').value.trim()}); id('flag').focus();});
id('undo').addEventListener('click',()=>{
  try { localStorage.removeItem(identity(current())); progress(); } catch { id('feedback-status').textContent='Undo unavailable.'; }
});
id('export').addEventListener('click',()=>{
  const payload={schema:'svarachanam.listening-review/v1',policy,reviews:pairs.map(saved).filter(Boolean)};
  const a=document.createElement('a'), url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)+'\n'],{type:'application/json'}));
  a.href=url; a.download='svarachanam-listening-026.json'; a.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
});
for (const group of document.querySelectorAll('[data-arrows]')) group.addEventListener('keydown',event=>{
  const delta=({ArrowLeft:-1,ArrowUp:-1,ArrowRight:1,ArrowDown:1})[event.key];
  if (!delta || event.target.matches('select')) return;
  const buttons=[...group.querySelectorAll('button:not(:disabled),a[href],select:not(:disabled)')];
  if (buttons.length<2) return;
  event.preventDefault(); buttons[(buttons.indexOf(event.target)+delta+buttons.length)%buttons.length].focus();
});
window.addEventListener('pagehide',()=>{clearPlay();loading?.abort();});
window.addEventListener('pageshow',event=>{if(event.persisted&&!pairs.length)void load();});
if (['#balance-check','#compare-words','#cleanup-versions','#segment','#plot','#audio-controls'].includes(location.hash)) {
  location.replace('advanced.html'+location.hash);
} else void load();