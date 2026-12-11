const id = name => document.getElementById(name);
const pairIds = ["tam-001", "tam-002"];
const sounds = {
  "tam-001": { category: "Ordinary N", ipa: "/n/" },
  "tam-002": { category: "Retroflex N", ipa: "/ɳ/" },
};
const versions = {
  baseline: "Current normalized recording",
  candidate: "Edge-only cleanup (#016)",
  original: "Original reference",
  leading: "Removed start from edge-only cleanup (#016)",
  trailing: "Removed end from edge-only cleanup (#016)",
};
const denoiseVersions = {
  fft_moderate: "FFT moderate",
  fft_strong: "FFT strong",
  deepfilter: "DeepFilterNet 3 — 18 dB limit (previous)",
  deepfilter_30: "DeepFilterNet 3 — 30 dB limit",
  deepfilter_45: "DeepFilterNet 3 — 45 dB limit",
};
const hashes = /^[a-f0-9]{64}$/;
const feedbackKey = "svarachanam-qa-017-feedback";
const volume = .8;
const decoded = new Map();
const word = id("token");
const plotWord = id("plot-token");
const feedback = id("feedback");
const pairVersion = id("pair-version");
const segmentVersion = id("segment-version");
const pairButtons = [...document.querySelectorAll("[data-token]")];
const cleanupButtons = [...document.querySelectorAll("[data-version]")];
let records;
let context;
let node;
let last;
let lastBalance;
let playbackRequest = 0;
let plotRequest = 0;

function audioPath(token, version) {
  const path = records.get(token)?.[version]?.path;
  const expected = {
    original: "../assets/audio/tam-in-pilot/" + token + "-original.wav",
    baseline: "../assets/audio/tam-in-pilot/" + token + "-normalized.wav",
    candidate: "generated/" + token + "-candidate.wav",
    leading: "generated/" + token + "-leading.wav",
    trailing: "generated/" + token + "-trailing.wav",
  };
  if (!pairIds.includes(token)) return null;
  for (const key of Object.keys(denoiseVersions)) {
    expected[key] = "generated/" + token + "-" + key + ".wav";
    expected[key + "_residue"] = "generated/" + token + "-" + key + "-residue.wav";
  }
  return path === expected[version] && hashes.test(records.get(token)?.[version]?.sha256) ? path : null;
}

function status(message, inSegment = false, inBalance = false) {
  id("audio").textContent = message;
  id("segment-status").textContent = inSegment ? message : "";
  id("balance-status").textContent = inBalance ? message : "";
}

function stop() {
  playbackRequest++;
  if (node) {
    node.stop();
    node = null;
  }
  id("stop").disabled = true;
  id("stop-segment").disabled = true;
  id("stop-balance").disabled = true;
  id("replacement-stop").disabled = true;
}

function decode(path, sha256, stereoOriginal = false) {
  const key = path + ":" + sha256 + ":" + stereoOriginal;
  if (!decoded.has(key)) {
    decoded.set(key, fetch(path, { cache: "no-cache" }).then(reply => {
      if (!reply.ok) throw new Error("Unavailable recording");
      return reply.arrayBuffer();
    }).then(async bytes => {
      const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
      const actual = Array.from(digest, byte => byte.toString(16).padStart(2, "0")).join("");
      if (actual !== sha256) throw new Error("Audio checksum mismatch");
      const buffer = await context.decodeAudioData(bytes);
      if (stereoOriginal && buffer.numberOfChannels === 2) {
        const mono = context.createBuffer(1, buffer.length, buffer.sampleRate);
        const output = mono.getChannelData(0);
        const left = buffer.getChannelData(0), right = buffer.getChannelData(1);
        for (let i = 0; i < output.length; i++) output[i] = (left[i] + right[i]) * .5;
        return mono;
      }
      if (buffer.numberOfChannels !== 1 || stereoOriginal) throw new Error("Unexpected audio channels");
      return buffer;
    }).catch(error => {
      decoded.delete(key);
      throw error;
    }));
  }
  return decoded.get(key);
}

function centeredTone() {
  const rate = context.sampleRate;
  const buffer = context.createBuffer(1, Math.round(.65*rate), rate);
  const samples = buffer.getChannelData(0);
  for (let i = 0; i < samples.length; i++) {
    const envelope = Math.min(1, i/(.03*rate), (samples.length-i-1)/(.03*rate));
    samples[i] = .07*Math.sin(2*Math.PI*440*i/rate)*(.5-.5*Math.cos(Math.PI*envelope));
  }
  return buffer;
}

function dualMono(buffer) {
  const dual = context.createBuffer(2, buffer.length, buffer.sampleRate);
  for (const channel of [0, 1]) dual.copyToChannel(buffer.getChannelData(0), channel);
  return dual;
}

async function play(selection) {
  stop();
  const { token, version, times, tone, route, replacement } = selection;
  const path = tone ? null : replacement?.path ?? audioPath(token, version);
  if (!tone && !path) {
    status("This recording version is unavailable.", Boolean(times), Boolean(route));
    return;
  }
  const request = playbackRequest;
  const record = records?.get(token);
  const label = replacement?.label ?? (tone ? "Centered tone" : sounds[token].category + " — " + record.word + " · " + versions[version]);
  const name = label + (times ? " · " + times.join("–") + " ms" : "")
    + (route ? " · " + (route === "dual" ? "dual mono" : "normal route") : "");
  last = selection;
  id("replay").disabled = false;
  id("stop").disabled = false;
  id("replay-segment").disabled = !times;
  id("stop-segment").disabled = !times;
  id("replay-balance").disabled = !route;
  id("stop-balance").disabled = !route;
  if (replacement) id("replacement-replay").disabled = id("replacement-stop").disabled = false;
  else id("replacement-status").textContent = "";
  const tell = message => {
    status(message, Boolean(times), Boolean(route));
    if (replacement) id("replacement-status").textContent = message;
  };
  tell("Loading " + name + "…");
  try {
    context ??= new AudioContext();
    await context.resume();
    const mono = tone ? centeredTone() : await decode(path, replacement?.sha256 ?? record[version].sha256, replacement?.stereo);
    if (request !== playbackRequest) return;
    const buffer = route === "dual" ? dualMono(mono) : mono;
    const source = context.createBufferSource();
    const level = context.createGain();
    const when = context.currentTime;
    const offset = times ? Math.round(times[0] * record.sample_rate / 1000) / record.sample_rate : 0;
    const end = times ? Math.min(buffer.duration, Math.round(times[1] * record.sample_rate / 1000) / record.sample_rate)
      : buffer.duration;
    level.gain.value = volume;
    if (times) {
      // Smooth the two audition boundaries without changing the recording file.
      const fade = Math.min(.002, (end - offset) / 2);
      level.gain.setValueAtTime(0, when);
      level.gain.linearRampToValueAtTime(volume, when + fade);
      level.gain.setValueAtTime(volume, when + end - offset - fade);
      level.gain.linearRampToValueAtTime(0, when + end - offset);
    }
    source.buffer = buffer;
    source.connect(level);
    level.connect(context.destination);
    source.onended = () => {
      if (request === playbackRequest) {
        node = null;
        tell("Finished " + name + ".");
        stop();
      }
      source.disconnect();
      level.disconnect();
    };
    source.start(when, offset, end - offset);
    node = source;
    if (route) {
      lastBalance = tone ? {reference:"440hz-019", route} : {token, version, route, sha256:record[version].sha256};
      id("save-balance").disabled = false;
      id("balance-saved").textContent = "";
    }
    tell("Playing " + name + ".");
  } catch (error) {
    if (request !== playbackRequest) return;
    const hint = error.message === "Unexpected audio channels" ? " Unexpected channel count." : "";
    tell("Could not play " + name + "." + hint);
    stop();
  }
}

function stopFromButton() {
  stop();
  status("Playback stopped.", Boolean(last?.times), Boolean(last?.route));
  if (last?.replacement) id("replacement-status").textContent = "Playback stopped.";
}

for (const button of pairButtons) button.addEventListener("click", () => {
  play({ token: button.dataset.token, version: pairVersion.value });
});
id("cleanup-versions").closest("section").addEventListener("click", event => {
  const button = event.target.closest("button[data-version]");
  if (button) play({ token: word.value, version: button.dataset.version });
});
for (const control of ["replay", "replay-segment", "replay-balance"]) id(control).addEventListener("click", () => play(last));
for (const control of ["stop", "stop-segment", "stop-balance"]) id(control).addEventListener("click", stopFromButton);
window.addEventListener("pagehide", stop);
for (const button of document.querySelectorAll("[data-balance]")) {
  button.addEventListener("click", () => play({
    tone:button.dataset.balance === "tone", route:button.dataset.route,
    token:id("balance-word").value, version:id("balance-version").value,
  }));
}
id("jump-balance").addEventListener("click", () => { id("balance-check").open = true; });
id("balance-word").addEventListener("change", () => populateVersions(id("balance-version"), id("balance-word").value));
id("balance-feedback").addEventListener("submit", event => {
  event.preventDefault();
  if (!lastBalance) return;
  try {
    const data = savedFeedback();
    data.balance ??= [];
    data.balance.push({...lastBalance, result:id("balance-result").value});
    saveFeedback(data);
    id("balance-saved").textContent = "Saved feedback for the last played check.";
  } catch {
    id("balance-saved").textContent = "This browser could not store feedback.";
  }
});

for (const group of document.querySelectorAll("[data-navigation]")) {
  group.addEventListener("keydown", event => {
    const direction = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[event.key];
    if (!direction || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const buttons = [...group.querySelectorAll("button:not(:disabled)")];
    const next = buttons[buttons.indexOf(event.target) + direction];
    if (next) {
      event.preventDefault();
      next.focus();
    }
  });
}

function populateVersions(select, token) {
  const preferred = ["deepfilter", "fft_moderate", "candidate"].find(key => audioPath(token, key));
  const selected = select.value || preferred;
  select.replaceChildren();
  for (const version of ["candidate", "baseline", "original", ...Object.keys(denoiseVersions).filter(key => versions[key])]) {
    const option = new Option(versions[version], version);
    option.disabled = !audioPath(token, version);
    select.add(option);
  }
  select.value = selected;
  if (!select.value || select.selectedOptions[0].disabled) select.selectedIndex = [...select.options].findIndex(option => !option.disabled);
}

function updatePair() {
  stop();
  status("Select a recording to play.");
  const version = pairVersion.value;
  const missing = pairIds.filter(token => !audioPath(token, version));
  for (const button of pairButtons) button.disabled = missing.length > 0;
  id("pair-availability").textContent = missing.length
    ? versions[version] + " is unavailable for " + missing.map(token => sounds[token].category).join(" and ")
      + ". Choose a version available for both."
    : version.startsWith("deepfilter") ? versions[version] + " · experimental for both words."
      : version !== "baseline" ? "Experimental version for both words." : "";
}

function savedFeedback() {
  return JSON.parse(localStorage.getItem(feedbackKey) ?? '{"versions":{},"segments":[]}');
}

function saveFeedback(data) {
  localStorage.setItem(feedbackKey, JSON.stringify(data));
}

function loadRating() {
  let checks = {};
  try {
    const version = id("feedback-version").value;
    const rating = savedFeedback().versions[word.value]?.[version];
    const sha = records.get(word.value)[version]?.sha256;
    checks = rating?.revisions?.[sha] ?? (sha && rating?.sha256 === sha ? rating.checks : {});
  } catch { /* An unavailable store does not block playback. */ }
  for (const input of feedback.querySelectorAll("[type=checkbox]")) input.checked = checks[input.name] ?? false;
  id("saved").textContent = "";
}

feedback.addEventListener("submit", event => {
  event.preventDefault();
  try {
    const data = savedFeedback();
    const token = word.value;
    const version = id("feedback-version").value;
    const checks = Object.fromEntries([...feedback.querySelectorAll("[type=checkbox]")]
      .map(input => [input.name, input.checked]));
    data.versions[token] ??= {};
    const sha256 = records.get(token)[version].sha256;
    const prior = data.versions[token][version];
    const revisions = { ...prior?.revisions, ...(prior?.sha256 ? { [prior.sha256]: prior.checks } : {}) };
    revisions[sha256] = checks;
    data.versions[token][version] = { sha256, checks, revisions };
    saveFeedback(data);
    id("saved").textContent = "Saved feedback for " + records.get(token).word + " · " + versions[version] + ".";
  } catch {
    id("saved").textContent = "This browser could not store feedback.";
  }
});

function segmentSelection() {
  const token = "tam-002";
  const version = segmentVersion.value;
  const times = [id("start").valueAsNumber, id("end").valueAsNumber];
  const max = Number(id("end").max);
  if (!times.every(Number.isInteger) || times[0] < 0 || times[1] <= times[0] || times[1] > max) {
    id("segment-status").textContent = "Choose a start before the end, within 0–" + max + " ms.";
    return null;
  }
  return { token, version, times };
}

id("segment").addEventListener("submit", event => {
  event.preventDefault();
  const selection = segmentSelection();
  if (selection) play(selection);
});
id("region").addEventListener("change", () => {
  if (id("region").value) [id("start").value, id("end").value] = id("region").value.split(",");
});
for (const field of ["start", "end"]) id(field).addEventListener("input", () => { id("region").value = ""; });
id("mark").addEventListener("click", () => {
  const selection = segmentSelection();
  if (!selection) return;
  const { token, version, times } = selection;
  const summary = "பணி /ɳ/ (" + token + ") · " + versions[version] + " · " + times.join("–") + " ms";
  id("segment-summary").textContent = summary;
  id("segment-summary").hidden = false;
  try {
    const data = savedFeedback();
    data.segments.push({ token, version, startMs: times[0], endMs: times[1],
      sha256: records.get(token)[version].sha256 });
    saveFeedback(data);
    id("segment-status").textContent = "Suspected sound marked in this browser.";
  } catch {
    id("segment-status").textContent = "Browser storage unavailable. Copy the marked range below.";
  }
});

async function response(path) {
  const reply = await fetch(path, { cache: "no-cache" });
  if (!reply.ok) throw new Error("Unavailable QA data");
  return reply.json();
}

function draw(data) {
  const canvas = id("plot");
  const ctx = canvas.getContext("2d");
  const width = canvas.width - 40;
  const left = 22;
  const line = (x1, y1, x2, y2) => {
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();
  };
  ctx.fillStyle = "#111417";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.strokeStyle = "#a9dfcb";
  data.waveform.forEach(([low, high], i) => {
    const x = left + width * i / data.waveform.length;
    line(x, 43 - high * 38, x, 43 - low * 38);
  });
  ctx.strokeStyle = "#edcf91";
  data.energy_dbfs.forEach((db, i) => {
    const x = left + width * i * 20 / data.duration_ms;
    line(x, 137, x, 137 - Math.max(0, 90 + (db ?? -90)) * .6);
  });
  data.spectra.forEach(({ bins_db: frames, hop_ms: hop }, index) => {
    frames.forEach((frame, x) => frame.forEach((db, y) => {
      const level = (db + 100) / 80;
      ctx.fillStyle = "rgb(" + [22 + level*220, 29 + level*153, 38 + level*90].join(" ") + ")";
      ctx.fillRect(left + x*hop*width/data.duration_ms, 240 + index*100 - (y+1)*88/frame.length,
        Math.ceil(hop*width/data.duration_ms), Math.ceil(88/frame.length));
    }));
  });
  ctx.fillStyle = "#e4e9e5";
  ctx.font = "18px system-ui";
  for (let ms = 0; ms < data.duration_ms; ms += 100) {
    ctx.fillText(ms, left + width * ms / data.duration_ms, 360);
  }
  ctx.strokeStyle = "#a9dfcb";
  ctx.setLineDash([4, 4]);
  for (const ms of data.protected_ms ?? []) {
    const x = left + width * ms / data.duration_ms;
    line(x, 10, x, 341);
  }
  ctx.setLineDash([]);
}

async function showPlot() {
  const request = ++plotRequest;
  const record = records.get(plotWord.value);
  try {
    if (!/^generated\/tam-00[1-6]-diagnostic\.json$/.test(record.diagnostic)) throw new Error("Invalid diagnostic path");
    const data = await response(record.diagnostic);
    if (request !== plotRequest) return;
    draw(data);
    const bounds = data.protected_ms?.map(ms => Math.round(ms)).join("–");
    id("timing").textContent = Math.round(data.duration_ms) + " ms total. " +
      (bounds ? "Protected " + bounds + " ms. " : "") + record.estimate;
  } catch {
    if (request === plotRequest) id("timing").textContent = "Diagnostics unavailable.";
  }
}

function mergeDenoiseRows(rows, allowed, strengths = false) {
  for (const row of rows) {
    if (!pairIds.includes(row?.id)) continue;
    const record = records.get(row.id);
    if (row.baseline_sha256 !== record.baseline.sha256 || row.original_sha256 !== record.original.sha256) continue;
    if (strengths && (!record.deepfilter || row.dfn18_sha256 !== record.deepfilter.sha256)) continue;
    for (const version of allowed) {
      const trial = row.variants?.[version];
      if (strengths && trial?.evidence?.attenuation_limit_db !== Number(version.split("_")[1])) continue;
      if (trial?.measurements?.samples !== record.edge.samples
          || trial?.measurements?.sample_rate_hz !== record.sample_rate
          || trial?.path !== "generated/" + row.id + "-" + version + ".wav"
          || trial?.residue_path !== "generated/" + row.id + "-" + version + "-residue.wav"
          || !hashes.test(trial.sha256) || !hashes.test(trial.residue_sha256)
          || !(trial.residue_gain > 0 && trial.residue_gain <= 1)) continue;
      record[version] = trial;
      record[version + "_residue"] = { path: trial.residue_path, sha256: trial.residue_sha256 };
    }
  }
}

async function addDenoiseVersions() {
  let report;
  try {
    report = await response("generated/denoise_review.json");
  } catch {
    id("denoise-availability").textContent = "FFT trials are unavailable. Run the local denoise generator.";
    return;
  }
  if (!Array.isArray(report.records) || report.records.length !== pairIds.length
      || new Set(report.records.map(row => row?.id)).size !== pairIds.length) {
    id("denoise-availability").textContent = "The denoise manifest is invalid.";
    return;
  }
  mergeDenoiseRows(report.records, ["fft_moderate", "fft_strong", "deepfilter"]);
  let stronger;
  try {
    if (pairIds.some(token => audioPath(token, "deepfilter"))) {
      stronger = await response("generated/deepfilter_strengths.json");
    }
  } catch { /* The previous versions remain available. */ }
  if (Array.isArray(stronger?.records) && stronger.records.length === pairIds.length
      && new Set(stronger.records.map(row => row?.id)).size === pairIds.length) {
    mergeDenoiseRows(stronger.records, ["deepfilter_30", "deepfilter_45"], true);
  }
  for (const [version, label] of Object.entries(denoiseVersions)) {
    const available = pairIds.some(token => audioPath(token, version));
    if (!available && version.startsWith("deepfilter") && !pairIds.some(token => audioPath(token, "deepfilter"))) continue;
    versions[version] = label;
    versions[version + "_residue"] = label + " residue";
    pairVersion.add(new Option(label, version));
    for (const key of [version, version + "_residue"]) {
      const button = id("play-candidate").cloneNode(true);
      button.removeAttribute("id");
      button.dataset.version = key;
      button.querySelector("span").textContent = versions[key];
      cleanupButtons.push(button);
      id(key === version ? "denoise-versions" : "denoise-residues").append(button);
    }
  }
  const preferred = ["deepfilter", "fft_moderate"].find(key => pairIds.every(token => audioPath(token, key)));
  if (preferred) pairVersion.value = preferred;
}

function showWord() {
  stop();
  status("Select a recording to play.");
  const record = records.get(word.value);
  const detail = id("word-detail");
  const tamil = document.createElement("strong");
  tamil.lang = "ta";
  tamil.textContent = record.word;
  detail.replaceChildren(tamil, " · " + sounds[word.value].category + " " + sounds[word.value].ipa
    + " · " + record.id);
  const unavailable = cleanupButtons.filter(button => {
    button.disabled = !audioPath(word.value, button.dataset.version);
    return button.disabled;
  });
  id("cleanup-availability").textContent = unavailable.length
    ? "Unavailable: " + unavailable.map(button => versions[button.dataset.version]).join(", ") + "."
    : "";
  id("credit").textContent = record.attribution.credit + " · " + record.attribution.license
    + " · Lingua Libre / Wikimedia Commons.";
  const attenuated = Object.keys(denoiseVersions).filter(key => record[key]?.residue_gain < 1);
  id("residue-note").textContent = attenuated.length
    ? "Residue attenuated for playback: " + attenuated.map(key => versions[key]).join(", ") + "."
    : "";
  populateVersions(id("feedback-version"), word.value);
  loadRating();
  plotWord.value = word.value;
  if (plotWord.closest("details").open) showPlot();
}

async function setupReplacements() {
  const roles = ["ordinary", "retroflex"];
  const pairSelect = id("replacement-pair"), versionSelect = id("replacement-version");
  const folder = "generated/replacement/";
  const ratingKey = "svarachanam-source-022:";
  try {
    const report = await response(folder + "inventory.json");
    const allowed = {"millet-class": ["தினை", "திணை"], "fruit-calculate": ["கனி", "கணி"]};
    if (report.lang !== "ta" || report.speaker !== "Booradleyp" ||
        report.license !== "https://creativecommons.org/licenses/by-sa/3.0/" ||
        !Array.isArray(report.pairs) || report.pairs.length !== Object.keys(allowed).length) throw Error("Unexpected inventory");
    const pairs = new Map();
    for (const pair of report.pairs) {
      if (!Object.hasOwn(allowed, pair.id) || pairs.has(pair.id) || pair.tokens?.length !== 2) throw Error("Unexpected pair");
      pair.tokens.forEach((token, i) => {
        const stem = pair.id + "-" + roles[i];
        if (token.role !== roles[i] || token.word !== allowed[pair.id][i] ||
            !/^https:\/\/commons\.wikimedia\.org\/\?curid=\d+$/.test(token.source) ||
            typeof token.ipa !== "string" || typeof token.meaning !== "string" ||
            token.original?.file !== stem + ".ogg" || token.original.metrics?.channels !== 2 ||
            token.gain?.file !== stem + "-gain.wav" || token.gain.metrics?.channels !== 1 ||
            ![token.original.sha256, token.gain.sha256].every(hash => hashes.test(hash))) throw Error("Unexpected recording");
      });
      pairs.set(pair.id, pair);
      pairSelect.add(new Option(pair.tokens.map(token => token.word).join(" / "), pair.id));
    }
    const current = () => pairs.get(pairSelect.value);
    const version = () => versionSelect.value === "original" ? "original" : "gain";
    const selection = i => {
      const token = current().tokens[i];
      return {replacement: {path: folder + token[version()].file, sha256: token[version()].sha256,
        stereo: version() === "original", label: token.word + " · " + versionSelect.selectedOptions[0].textContent}};
    };
    const identity = () => [current().id, version(), ...current().tokens.map(token => token[version()].sha256)].join(":");
    let lastReplacement;
    function refresh() {
      if (last?.replacement) {
        stop();
        last = null;
        id("replay").disabled = true;
      }
      lastReplacement = null;
      id("replacement-replay").disabled = true;
      id("replacement-status").textContent = "Select either word to play.";
      id("replacement-saved").textContent = "";
      for (const [i, role] of roles.entries()) {
        const card = id("replacement-" + role), token = current().tokens[i];
        card.querySelector(".word").textContent = token.word;
        card.querySelector(".detail").textContent = token.ipa + " · " + token.meaning;
        card.querySelector("a").href = token.source;
      }
      let saved;
      try { saved = JSON.parse(localStorage.getItem(ratingKey + identity())); } catch { /* optional local storage */ }
      id("replacement-notes").value = saved?.notes ?? "";
      id("replacement-preference").value = saved?.preference ?? "unsure";
    }
    for (const [i, role] of roles.entries()) id("replacement-" + role).querySelector("button").addEventListener("click", () => {
      lastReplacement = selection(i);
      play(lastReplacement);
    });
    for (const select of [pairSelect, versionSelect]) select.addEventListener("change", refresh);
    id("replacement-replay").addEventListener("click", () => { if (lastReplacement) play(lastReplacement); });
    id("replacement-stop").addEventListener("click", stopFromButton);
    id("replacement-feedback").addEventListener("submit", event => {
      event.preventDefault();
      try {
        localStorage.setItem(ratingKey + identity(), JSON.stringify({notes: id("replacement-notes").value,
          preference: id("replacement-preference").value}));
        id("replacement-saved").textContent = "Saved for these two recordings and this version.";
      } catch {
        id("replacement-saved").textContent = "Could not save notes in this browser.";
      }
    });
    refresh();
    id("replacement-controls").hidden = false;
    id("replacement-load").textContent = "";
  } catch {
    id("replacement-load").textContent = "Replacement recordings are unavailable. Generate the pinned local audio with scripts/generate_replacement_qa.py.";
  }
}

void setupReplacements();

try {
  const report = await response("generated/review.json");
  records = new Map(report.records.map(record => [record.id, record]));
  if (records.get("tam-001")?.word !== "பனி" || records.get("tam-002")?.word !== "பணி") {
    throw new Error("The N-pair identities do not match the pilot pack.");
  }
  for (const record of records.values()) plotWord.add(new Option(record.word, record.id));
  for (const token of [...pairIds].reverse()) word.add(new Option(records.get(token).word, token));
  await addDenoiseVersions();
  for (const token of [...pairIds].reverse()) id("balance-word").add(new Option(records.get(token).word, token));
  populateVersions(id("balance-version"), id("balance-word").value);
  id("balance-version").value = pairVersion.value;
  populateVersions(segmentVersion, "tam-002");
  const retroflex = records.get("tam-002");
  const duration = Math.floor(retroflex.edge.samples / retroflex.sample_rate * 1000);
  id("start").max = duration - 1;
  id("end").max = duration;
  pairVersion.addEventListener("change", updatePair);
  word.addEventListener("change", showWord);
  id("feedback-version").addEventListener("change", loadRating);
  plotWord.addEventListener("change", showPlot);
  plotWord.closest("details").addEventListener("toggle", () => {
    if (plotWord.closest("details").open) showPlot();
  });
  updatePair();
  showWord();
  id("lab").hidden = false;
  id("load").textContent = "";
} catch {
  id("load").textContent = "Review audio is unavailable. Generate the local trials with scripts/generate_edge_qa.py.";
}
