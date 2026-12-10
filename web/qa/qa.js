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
  return path === expected[version] ? path : null;
}

function status(message, inSegment = false) {
  id("audio").textContent = message;
  id("segment-status").textContent = inSegment ? message : "";
}

function stop() {
  playbackRequest++;
  if (node) {
    node.stop();
    node = null;
  }
  id("stop").disabled = true;
  id("stop-segment").disabled = true;
}

function decode(path) {
  if (!decoded.has(path)) {
    decoded.set(path, fetch(path).then(reply => {
      if (!reply.ok) throw new Error("Unavailable recording");
      return reply.arrayBuffer();
    }).then(bytes => context.decodeAudioData(bytes)).catch(error => {
      decoded.delete(path);
      throw error;
    }));
  }
  return decoded.get(path);
}

async function play(selection) {
  stop();
  const { token, version, times } = selection;
  const path = audioPath(token, version);
  if (!path) {
    status("This recording version is unavailable.", Boolean(times));
    return;
  }
  const request = playbackRequest;
  const record = records.get(token);
  const name = sounds[token].category + " — " + record.word + " · " + versions[version]
    + (times ? " · " + times.join("–") + " ms" : "");
  last = selection;
  id("replay").disabled = false;
  id("stop").disabled = false;
  id("replay-segment").disabled = !times;
  id("stop-segment").disabled = !times;
  status("Loading " + name + "…", Boolean(times));
  try {
    context ??= new AudioContext();
    await context.resume();
    const buffer = await decode(path);
    if (request !== playbackRequest) return;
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
        status("Finished " + name + ".", Boolean(times));
        stop();
      }
      source.disconnect();
      level.disconnect();
    };
    source.start(when, offset, end - offset);
    node = source;
    status("Playing " + name + ".", Boolean(times));
  } catch {
    if (request !== playbackRequest) return;
    status("Could not play " + name + ".", Boolean(times));
    stop();
  }
}

function stopFromButton() {
  stop();
  status("Playback stopped.", Boolean(last?.times));
}

for (const button of pairButtons) button.addEventListener("click", () => {
  play({ token: button.dataset.token, version: pairVersion.value });
});
for (const button of cleanupButtons) button.addEventListener("click", () => {
  play({ token: word.value, version: button.dataset.version });
});
for (const control of ["replay", "replay-segment"]) id(control).addEventListener("click", () => play(last));
for (const control of ["stop", "stop-segment"]) id(control).addEventListener("click", stopFromButton);
window.addEventListener("pagehide", stop);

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
  const selected = select.value || "candidate";
  select.replaceChildren();
  for (const version of ["candidate", "baseline", "original"]) {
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
    : version === "candidate" ? "Experimental version for both words." : "";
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
    checks = savedFeedback().versions[word.value]?.[id("feedback-version").value]?.checks ?? {};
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
    data.versions[token][version] = { sha256: records.get(token)[version].sha256, checks };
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
  const reply = await fetch(path);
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
  populateVersions(id("feedback-version"), word.value);
  loadRating();
  plotWord.value = word.value;
  if (plotWord.closest("details").open) showPlot();
}

try {
  const report = await response("generated/review.json");
  records = new Map(report.records.map(record => [record.id, record]));
  if (records.get("tam-001")?.word !== "பனி" || records.get("tam-002")?.word !== "பணி") {
    throw new Error("The N-pair identities do not match the pilot pack.");
  }
  for (const record of records.values()) plotWord.add(new Option(record.word, record.id));
  for (const token of [...pairIds].reverse()) word.add(new Option(records.get(token).word, token));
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
