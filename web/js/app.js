import { loadPackIndex, loadLanguagePack, startListening } from "./manifest-loader.js";
import { loadNotation, notation } from "./notation.js?v=026";

const byId = (id) => document.getElementById(id);
const modes = [...document.querySelectorAll("[data-mode]")];
const packSelect = byId("pack");
const activity = byId("activity");
const selectors = byId("selectors");
const notice = byId("load-status");
const audioStatus = byId("audio-status");

let index;
let registry;
const learnerWord = (manifest, word) => notation(registry, manifest.language.bcp47, word) ?? word;
function learnerDisplay(manifest, word) {
  const value = learnerWord(manifest, word);
  return element('p', value, {class:'word', lang:value === word ? manifest.language.bcp47 : manifest.language.bcp47.split('-')[0]+'-Deva'});
}
let view;
let mode = "library";
let categoryIndex = 0;
let recordingIndex = 0;
let contrastIndex = 0;
let pairIndex = 0;
let revision = 0;
let audio;
let listening;
let loadVersion = 0;

function element(tag, text, attrs = {}) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
  return node;
}

function controlIcon(name) {
  const namespace = "http://www.w3.org/2000/svg";
  const icon = document.createElementNS(namespace, "svg");
  icon.setAttribute("class", "icon");
  icon.setAttribute("aria-hidden", "true");
  icon.setAttribute("focusable", "false");
  const glyph = document.createElementNS(namespace, "use");
  glyph.setAttribute("href", "./assets/icons/ui.svg#" + name);
  icon.append(glyph);
  return icon;
}

function button(label, action, { primary = false, icon, id } = {}) {
  const node = element("button", "", { type: "button" });
  if (primary) node.className = "primary";
  if (id) node.id = id;
  if (icon) node.append(controlIcon(icon));
  if (label) node.append(element("span", label));
  node.addEventListener("click", action);
  return node;
}

function stop(message = "") {
  revision += 1;
  if (audio) {
    audio.pause();
    audio.removeAttribute("src");
    audio.load();
    audio = undefined;
  }
  audioStatus.textContent = message;
}

async function play(path, heard) {
  stop();
  const version = revision;
  const player = new Audio();
  audio = player;
  player.preload = "auto";
  player.volume = 0.8;
  const failed = () => {
    if (revision === version) stop("Audio could not play. Re-extract the ZIP if a recording is missing.");
  };
  player.addEventListener("error", failed, { once: true });
  player.addEventListener("ended", () => {
    if (revision !== version) return;
    audio = undefined;
    audioStatus.textContent = "Recording finished.";
    heard?.();
  }, { once: true });
  audioStatus.textContent = "Loading recording…";
  try {
    player.src = new URL(path, document.baseURI).href;
    await player.play();
    if (revision === version) audioStatus.textContent = "Playing recording…";
  } catch {
    failed();
  }
}

function controls(...children) {
  const row = element("div", "", { class: "controls" });
  row.append(...children);
  return row;
}

function selection(id, label, names, current, change) {
  const input = element("select", "", { id });
  input.replaceChildren(...names.map((name, i) => new Option(name, String(i))));
  input.selectedIndex = current;
  input.addEventListener("change", () => {
    change(input.selectedIndex);
    render();
    byId(id)?.focus({ preventScroll: true });
  });
  const field = element("div", "", { class: "field" });
  const caption=element('label','',{for:id});
  caption.append(controlIcon(id==='recording' ? 'listen' : 'compare'), element('span',label));
  field.append(caption,input);
  selectors.append(field);
}

function heading(title, description) {
  activity.append(element("h2", title, { id: "mode-heading" }));
  if (description) activity.append(element("p", description, { class: "subtitle" }));
}

function mediaLink(url, name) {
  try {
    const target = new URL(url);
    if (["https:", "http:"].includes(target.protocol)) {
      return element("a", name, { href: target.href, target: "_blank", rel: "noopener noreferrer" });
    }
  } catch { /* Leave invalid attribution URLs as text. */ }
  return document.createTextNode(name);
}

const labelStatus = {
  "expected-from-transcription": "Expected from transcription. Native Tamil auditory review pending.",
  "auditorily-verified": "Auditorily verified",
  ambiguous: "Ambiguous label",
};

function sinhalaGuide(letter) {
  const guide = element("p", "Sinhala guide: ", { class: "guide" });
  guide.append(element("strong", letter, { class: "sinhala", lang: "si" }));
  return guide;
}

function showDetails(item) {
  const list = element("dl");
  const credit = item.attribution;
  const state = labelStatus[item.phoneticLabelStatus] ?? "Auditory verification undocumented.";
  for (const [key, value] of [
    ["Verification", state],
    ["Contributor", credit.credit ?? credit.contributor],
    ["Source", mediaLink(credit.sourceUrl, credit.fileTitle ?? credit.sourceProject)],
    ["License", mediaLink(credit.licenseUrl, credit.license)],
    ["Changes", credit.changes ?? "Normalized listening copy provided."],
    ["Duration", item.audio.durationSec.toFixed(2) + " seconds"],
  ]) {
    const valueNode = element("dd");
    valueNode.append(value);
    list.append(element("dt", key), valueNode);
  }
  const panel = element("details");
  const summary = element("summary");
  summary.append(controlIcon("source"), element("span", "Source and recording details"));
  panel.append(summary, list);
  return panel;
}

function renderLibrary(manifest) {
  const category = manifest.categories[categoryIndex];
  const item = category.items[recordingIndex];
  if (manifest.categories.length > 1) {
    selection("category", "Sound category", manifest.categories.map((cat) => cat.label), categoryIndex,
      (i) => { categoryIndex = i; recordingIndex = 0; });
  }
  selection("recording", "Recording", category.items.map((entry) => learnerWord(manifest, entry.orthography)), recordingIndex,
    (i) => { recordingIndex = i; });
  heading("Sound library");
  const card = element("div", "", { class: "recording" });
  const paired = manifest.contrasts?.flatMap((contrast) =>
    contrast.pairs.flatMap((pair) => pair.map((id, side) => ({ id, sound: contrast.sounds[side] }))));
  const guide = paired?.find((entry) => entry.id === item.id)?.sound;
  const ipa = item.ipa ?? item.phoneticFocus?.map((focus) => "/" + focus + "/").join(" ");
  card.append(element("h3", category.label, { class: "secondary" }),
    learnerDisplay(manifest, item.orthography),
    element("p", item.orthography, { lang: manifest.language.bcp47, class: "native-word", id: "item-orthography" }),
    element("p", [item.transliteration, ipa].filter(Boolean).join("  ·  "), { class: "ipa" }));
  if (guide) card.append(sinhalaGuide(guide.sinhala));
  let previousPath = item.audio.normalizedPath;
  const row = controls(
    button("Play normalized", () => { previousPath = item.audio.normalizedPath; play(previousPath); },
      { primary: true, icon: "play", id: "play-normalized" }),
    button("Replay", () => play(previousPath), { icon: "replay" }),
    button("Stop", () => stop("Playback stopped."), { icon: "stop", id: "library-stop" }),
  );
  if (item.audio.originalPath) row.append(button("Play original", () => {
    previousPath = item.audio.originalPath;
    play(previousPath);
  }, { icon: "original" }));
  card.append(row, showDetails(item));
  activity.append(card);
}

function contrastSelection(contrasts) {
  selection("contrast", "Contrast", contrasts.map((contrast) =>
    contrast.sounds.map((sound) => "/" + sound.ipa + "/").join(" and ")), contrastIndex,
    (i) => { contrastIndex = i; pairIndex = 0; });
  return contrasts[contrastIndex];
}

function renderComparison(manifest, contrasts) {
  const contrast = contrastSelection(contrasts);
  const items = new Map(manifest.categories.flatMap((category) =>
    category.items.map((item) => [item.id, item])));
  if (contrast.pairs.length > 1) {
    selection("pair", "Example pair", contrast.pairs.map((pair) =>
      pair.map((id) => learnerWord(manifest, items.get(id).orthography)).join(" / ")), pairIndex, (i) => { pairIndex = i; });
  }
  heading("Sound comparison", "Play the two recordings and listen for the contrast.");
  const grid = element("div", "", { class: "pair-grid" });
  contrast.pairs[pairIndex].forEach((id, side) => {
    const item = items.get(id);
    const sound = contrast.sounds[side];
    const card = element("article", "", { class: "pair-card" });
    card.append(element("h3", sound.guide, { class: "sound" }),
      learnerDisplay(manifest, item.orthography),
      element("p", item.orthography, { class: "native-word", lang: manifest.language.bcp47 }),
      element("p", item.transliteration + "  ·  /" + sound.ipa + "/", { class: "ipa" }),
      sinhalaGuide(sound.sinhala),
      button("Play " + sound.guide, () => play(item.audio.normalizedPath),
        { primary: true, icon: "play", id: "compare-" + side }));
    grid.append(card);
  });
  activity.append(grid,
    controls(button("Stop", () => stop("Playback stopped."), { icon: "stop", id: "compare-stop" })),
    element("p", "Sound labels are expected from transcription. Sinhala letters are approximate guides.", { class: "guide" }));
}

function renderBlind(contrasts) {
  const contrast = contrastSelection(contrasts);
  heading("Blind listening", "Exploratory and unscored. Hear the full recording, then choose the sound you heard.");
  const session = startListening(view.raw, contrast.id);
  listening = session;
  const card = element("div", "", { class: "recording" });
  const answers = element("div", "", { class: "answers", role: "group", "aria-label": "Choose the sound you heard" });
  const reveal = element("p", "", { id: "reveal", role: "status", "aria-live": "polite" });
  const answerButtons = [];
  const playButton = button("Play or replay", () => {
    play(session.audio_path(), () => {
      session.mark_heard();
      if (next.hidden) for (const button of answerButtons) button.disabled = false;
    });
  }, { primary: true, icon: "play", id: "blind-play" });
  const next = button("Next recording", () => {
    nextQuestion();
    playButton.focus();
  }, { primary: true, icon: "next", id: "blind-next" });
  contrast.sounds.forEach((sound, choice) => {
    const option = button("", () => {
      try {
        const result = JSON.parse(session.answer(choice));
        stop();
        for (const button of answerButtons) button.disabled = true;
        const expected = contrast.sounds[result.expected];
        const selected = contrast.sounds[result.selected];
        reveal.textContent = "Expected label: " + expected.guide + " /" + expected.ipa + "/ — " +
          learnerWord(view.manifest, result.orthography) + " (" + result.orthography + "). You chose " + selected.guide +
          (result.matches_expected ? ", which matches the expected label." : ".");
        next.hidden = false;
        next.focus();
      } catch {
        audioStatus.textContent = "Listen to the full recording before choosing.";
      }
    }, { icon: "answer", id: "choice-" + choice });
    const title = element("strong");
    title.append(element("span", sound.label, { lang: view.manifest.language.bcp47 }), " /" + sound.ipa + "/");
    const label = element("span", sound.guide + " · ");
    label.append(element("span", sound.sinhala, { class: "sinhala", lang: "si" }));
    const copy = element("span", "", { class: "answer-copy" });
    copy.append(title, label);
    option.append(copy);
    answerButtons.push(option);
    answers.append(option);
  });
  function nextQuestion() {
    stop();
    session.next(crypto.getRandomValues(new Uint32Array(1))[0]);
    reveal.textContent = "";
    next.hidden = true;
    for (const button of answerButtons) button.disabled = true;
  }
  nextQuestion();
  card.append(controls(playButton, button("Stop", () => stop("Playback stopped."), { icon: "stop", id: "blind-stop" })),
    answers, reveal, controls(next));
  activity.append(card,
    element("p", "Results show the expected label. These recordings await native Tamil auditory review.", { class: "guide" }));
}

function render() {
  stop();
  listening?.free();
  listening = undefined;
  selectors.replaceChildren();
  activity.replaceChildren();
  const { manifest, pack } = view;
  const contrasts = manifest.contrasts ?? [];
  const canListen = pack.exploratory_listening.eligible > 0;
  for (const control of modes) {
    control.disabled = !canListen || (control.dataset.mode !== "library" && !contrasts.length);
    control.setAttribute("aria-pressed", String(control.dataset.mode === mode));
  }
  if (!canListen) {
    heading("Practice unavailable", "Rust validation found no eligible recordings for exploratory listening.");
    return;
  }
  if (mode === "library") renderLibrary(manifest);
  else if (mode === "compare") renderComparison(manifest, contrasts);
  else renderBlind(contrasts);
}

function showError(error) {
  notice.setAttribute("data-error", "");
  notice.setAttribute("role", "alert");
  notice.textContent = error instanceof Error ? error.message : String(error);
}

async function pickPack(position) {
  const version = ++loadVersion;
  stop();
  listening?.free();
  listening = undefined;
  activity.replaceChildren();
  selectors.replaceChildren();
  for (const control of modes) control.disabled = true;
  notice.removeAttribute("data-error");
  notice.setAttribute("role", "status");
  notice.textContent = "Validating the language pack…";
  try {
    const loaded = await loadLanguagePack(index, position);
    if (version !== loadVersion) return;
    view = loaded;
    mode = "library";
    categoryIndex = recordingIndex = contrastIndex = pairIndex = 0;
    byId("workspace").hidden = false;
    render();
    notice.textContent = "";
  } catch (error) {
    if (version === loadVersion) showError(error);
  }
}

packSelect.addEventListener("change", () => pickPack(packSelect.selectedIndex));
for (const control of modes) {
  control.addEventListener("click", () => {
    if (control.dataset.mode === mode) return;
    mode = control.dataset.mode;
    render();
  });
}

const directions = { ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowDown: [0, 1], ArrowUp: [0, -1] };
function center(node) {
  const box = node.getBoundingClientRect();
  return [box.x + box.width / 2, box.y + box.height / 2];
}
document.addEventListener("keydown", (event) => {
  const active = document.activeElement;
  if (event.key === "Escape") {
    stop("Playback stopped.");
    return;
  }
  const direction = directions[event.key];
  if (!direction || event.altKey || event.ctrlKey || active.matches("input, textarea")
      || (active.matches("select") && direction[1])) return;
  const [x, y] = center(active);
  let best;
  let shortest = Infinity;
  for (const target of document.querySelectorAll("button:not(:disabled), select, summary, main a")) {
    if (active === target || !target.getClientRects().length) continue;
    const [tx, ty] = center(target);
    const forward = (tx - x) * direction[0] + (ty - y) * direction[1];
    const offset = Math.abs((tx - x) * direction[1] - (ty - y) * direction[0]);
    if (forward <= 1) continue;
    const distance = forward + offset * 4;
    if (distance < shortest) { best = target; shortest = distance; }
  }
  if (best) {
    event.preventDefault();
    best.focus();
  }
});

try {
  [index, registry] = await Promise.all([loadPackIndex(), loadNotation().catch(() => undefined)]);
  packSelect.replaceChildren(...index.packs.map((pack, i) => new Option(pack.name, String(i))));
  byId("workspace").hidden = false;
  await pickPack(0);
} catch (error) {
  showError(error);
}
