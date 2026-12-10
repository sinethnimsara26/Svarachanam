const id = name => document.getElementById(name);
const word = id("token");
const plotWord = id("plot-token");
const feedback = id("feedback");
const gain = .8;
const storeKey = "svarachanam-edge-feedback";
let mapping;
let player;
let last;
let played = new Set();
let plotRequest = 0;
let records;

function stop() {
  if (player) {
    const previous = player;
    player = null;
    previous.pause();
    previous.removeAttribute("src");
    previous.load();
  }
  id("stop").disabled = true;
}

function play(label) {
  stop();
  const key = mapping[label] ?? label;
  const path = records.get(word.value)[key].path;
  if (!/^(\.\.\/assets\/audio\/tam-in-pilot\/tam-00[12]-(original|normalized)|generated\/tam-00[12]-(candidate|leading|trailing))\.wav$/.test(path)) {
    id("audio").textContent = "Invalid review audio path.";
    return;
  }
  const audio = new Audio(path);
  player = audio;
  audio.volume = gain;
  audio.playbackRate = 1;
  last = label;
  id("replay").disabled = false;
  id("stop").disabled = false;
  id("audio").textContent = "Loading audio…";
  audio.addEventListener("ended", () => {
    if (player !== audio) return;
    if (label === "A" || label === "B") played.add(label);
    id("audio").textContent = "Playback finished.";
    stop();
  });
  audio.addEventListener("error", () => {
    if (player !== audio) return;
    id("audio").textContent = "Audio could not play.";
    stop();
  });
  audio.play().then(() => {
    if (player === audio) id("audio").textContent = "Playing.";
  }).catch(() => {
    if (player !== audio) return;
    id("audio").textContent = "Audio could not play.";
    stop();
  });
}

function resetTrial() {
  stop();
  mapping = crypto.getRandomValues(new Uint8Array(1))[0] & 1
    ? { A: "baseline", B: "candidate" } : { A: "candidate", B: "baseline" };
  played = new Set();
  id("reveal").disabled = true;
  id("mapping").hidden = true;
  id("mapping").textContent = "";
  id("replay").disabled = true;
  id("saved").textContent = "";
  id("audio").textContent = "";
  feedback.reset();
  id("save").disabled = false;
  const attribution = records.get(word.value).attribution;
  id("credit").textContent = attribution.credit + " · " + attribution.license +
    " · Lingua Libre / Wikimedia Commons. Candidate and residues are edited excerpts.";
}

feedback.addEventListener("submit", event => {
  event.preventDefault();
  if (played.size !== 2) {
    id("saved").textContent = "Listen to both versions in full before saving.";
    return;
  }
  try {
    const saved = JSON.parse(localStorage.getItem(storeKey) ?? "{}");
    saved[word.value] = { mapping, ratings: Object.fromEntries(new FormData(feedback)) };
    localStorage.setItem(storeKey, JSON.stringify(saved));
    id("saved").textContent = "Feedback saved in this browser.";
    id("reveal").disabled = false;
    id("save").disabled = true;
  } catch {
    id("saved").textContent = "This browser could not store feedback.";
  }
});

id("reveal").addEventListener("click", () => {
  const names = { baseline: "shipped normalized baseline", candidate: "experimental edge candidate" };
  id("mapping").textContent = "A is the " + names[mapping.A] + ". B is the " + names[mapping.B] + ".";
  id("mapping").hidden = false;
});

for (const button of document.querySelectorAll("[data-play]")) button.addEventListener("click", () => play(button.dataset.play));
id("replay").addEventListener("click", () => play(last));
id("stop").addEventListener("click", () => {
  stop();
  id("audio").textContent = "Playback stopped.";
});
window.addEventListener("pagehide", stop);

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

try {
  const report = await response("generated/review.json");
  records = new Map(report.records.map(record => [record.id, record]));
  for (const record of records.values()) {
    plotWord.add(new Option(record.word, record.id));
    if (record.candidate) word.add(new Option(record.word, record.id));
  }
  for (const select of feedback.querySelectorAll("select")) {
    for (const choice of ["Unsure", "A", "B", "Neither"]) select.add(new Option(choice));
  }
  word.addEventListener("change", () => {
    resetTrial();
    plotWord.value = word.value;
    showPlot();
  });
  plotWord.addEventListener("change", showPlot);
  resetTrial();
  showPlot();
  id("lab").hidden = false;
  id("load").textContent = "";
} catch {
  id("load").textContent = "Review audio is unavailable. Generate the local trials with scripts/generate_edge_qa.py.";
}
