import { loadPackIndex, loadLanguagePack } from "./manifest-loader.js";

const state = {
  index: null,
  pack: null,
  category: null,
  renderVersion: 0,
  packVersion: 0,
  item: null,
  useOriginal: false,
  decodedBufferDuration: null,
  audioContext: null,
};

const els = {
  manifestStatus: document.getElementById("manifest-status"),
  packSelect: document.getElementById("pack-select"),
  categorySelect: document.getElementById("category-select"),
  recordingField: document.getElementById("recording-field"),
  recordingSelect: document.getElementById("recording-select"),
  decodeBadge: document.getElementById("audio-decode-badge"),
  orthography: document.getElementById("item-orthography"),
  transliteration: document.getElementById("item-transliteration"),
  ipa: document.getElementById("item-ipa"),
  gloss: document.getElementById("item-gloss"),
  phonemes: document.getElementById("item-phonemes"),
  playBtn: document.getElementById("play-btn"),
  playBtnLabel: document.getElementById("play-btn-label"),
  versionToggleBtn: document.getElementById("version-toggle-btn"),
  playbackStatus: document.getElementById("playback-status"),
  audioEl: document.getElementById("audio-element"),
  metadataList: document.getElementById("item-metadata"),
  footerAttribution: document.getElementById("footer-attribution"),
};

function setStatus(element, text, kind = "") {
  element.textContent = text;
  element.className = element.className.replace(/\b(ok|error)\b/g, "").trim();
  if (kind) element.classList.add(kind);
}

function getActiveAudioPath(item) {
  return state.useOriginal && item.audio.originalPath
    ? item.audio.originalPath
    : item.audio.normalizedPath;
}

async function verifyAudioDecode(audioUrl) {
  setStatus(els.decodeBadge, "Audio: Decoding…");
  const resp = await fetch(audioUrl, { cache: "no-cache" });
  if (!resp.ok) {
    throw new Error(`HTTP ${resp.status} loading audio ${audioUrl}`);
  }
  const arrayBuffer = await resp.arrayBuffer();
  const AudioCtx = window.AudioContext || window.webkitAudioContext;
  if (!AudioCtx) {
    throw new Error("Web Audio API not supported in this browser.");
  }
  if (!state.audioContext) {
    state.audioContext = new AudioCtx();
  }
  return state.audioContext.decodeAudioData(arrayBuffer);
}

function showDecodedAudio(decoded) {
  state.decodedBufferDuration = decoded.duration;
  setStatus(
    els.decodeBadge,
    `Decoded (${decoded.duration.toFixed(2)}s, ${decoded.sampleRate} Hz)`,
    "ok"
  );
}

function renderMetadata(item) {
  els.metadataList.innerHTML = "";
  const rows = [
    ["Word", `${item.orthography} (${item.transliteration})`],
    ...(item.ipa ? [["IPA", item.ipa]] : []),
    ...(item.phoneticLabelStatus === "expected-from-transcription"
      ? [["Phonetic labels", "Expected from transcription. Auditory review pending."]]
      : []),
    ["Format", `${item.audio.format} (${item.audio.codec}, ${item.audio.sampleRateHz} Hz, ${item.audio.channels} ch)`],
    ["Normalized Levels", `Peak ${item.audio.normalizedPeakDbfs} dBFS / RMS ${item.audio.normalizedRmsDbfs} dBFS`],
    ["Original Levels", `Peak ${item.audio.originalPeakDbfs} dBFS / RMS ${item.audio.originalRmsDbfs} dBFS`],
    ["Contributor", item.attribution.contributor],
    ["License", item.attribution.license, item.attribution.licenseUrl],
    ["Source", item.attribution.fileTitle, item.attribution.sourceUrl],
    ...(item.attribution.changes ? [["Processing", item.attribution.changes]] : []),
  ];

  for (const [label, value, href] of rows) {
    const dt = document.createElement("dt");
    dt.textContent = label;
    const dd = document.createElement("dd");
    if (href) {
      const a = document.createElement("a");
      a.href = href;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = value;
      dd.appendChild(a);
    } else {
      dd.textContent = value;
    }
    els.metadataList.append(dt, dd);
  }

  els.footerAttribution.innerHTML = "";
  const text1 = document.createTextNode(
    `Audio: "${item.orthography}" by ${item.attribution.contributor} via ${item.attribution.sourceProject} (`
  );
  const licLink = document.createElement("a");
  licLink.href = item.attribution.licenseUrl;
  licLink.target = "_blank";
  licLink.rel = "noopener noreferrer";
  licLink.textContent = item.attribution.license;
  const text2 = document.createTextNode(").");
  els.footerAttribution.append(text1, licLink, text2);
}

async function renderItem(item) {
  const renderVersion = ++state.renderVersion;
  els.playBtn.disabled = true;
  els.playBtnLabel.textContent = "Play Pronunciation";
  state.item = item;
  els.orthography.textContent = item.orthography;
  els.orthography.setAttribute("lang", state.pack.language.bcp47 || "und");
  els.transliteration.textContent = item.transliteration || "";
  els.ipa.textContent = item.ipa || "";
  els.gloss.textContent = item.gloss || "";

  els.phonemes.innerHTML = "";
  for (const seg of item.phoneticFocus || []) {
    const span = document.createElement("span");
    span.className = "chip";
    span.textContent = `/${seg}/`;
    els.phonemes.appendChild(span);
  }

  renderMetadata(item);

  const audioUrl = getActiveAudioPath(item);
  els.audioEl.src = audioUrl;
  els.audioEl.load();

  els.versionToggleBtn.disabled = !item.audio.originalPath;
  els.versionToggleBtn.setAttribute("aria-pressed", String(state.useOriginal));
  els.versionToggleBtn.textContent = state.useOriginal
    ? `Source: Original (${item.audio.originalPeakDbfs} dBFS)`
    : `Source: Normalized (${item.audio.normalizedPeakDbfs} dBFS)`;

  try {
    const decoded = await verifyAudioDecode(audioUrl);
    if (renderVersion !== state.renderVersion) return;
    showDecodedAudio(decoded);
    els.playBtn.disabled = false;
    els.playbackStatus.textContent = "Audio verified and ready to play.";
    window.__SVARACHANAM_STATE__ = {
      ready: true,
      packId: state.pack.id,
      categoryId: state.category.id,
      itemId: item.id,
      audioUrl,
      decodedDurationSec: state.decodedBufferDuration,
      playCount: window.__SVARACHANAM_STATE__?.playCount || 0,
    };
  } catch (err) {
    if (renderVersion !== state.renderVersion) return;
    els.playBtn.disabled = true;
    setStatus(els.decodeBadge, `Audio error: ${err.message}`, "error");
    els.playbackStatus.textContent = "Unable to decode audio file.";
    throw err;
  }
}

async function selectCategory(categoryId) {
  const cat = state.pack.categories.find((c) => c.id === categoryId) || state.pack.categories[0];
  state.category = cat;
  els.recordingSelect.replaceChildren(...cat.items.map((item) =>
    new Option(`${item.orthography} (${item.transliteration})`, item.id)
  ));
  els.recordingField.hidden = cat.items.length < 2;
  await renderItem(cat.items[0]);
}

async function selectPack(packId) {
  const entry = state.index.packs.find((p) => p.id === packId) || state.index.packs[0];
  setStatus(els.manifestStatus, `Loading ${entry.name}…`);
  const packVersion = ++state.packVersion;
  const pack = await loadLanguagePack(entry.manifestPath);
  if (packVersion !== state.packVersion) return;
  state.pack = pack;

  els.categorySelect.innerHTML = "";
  for (const cat of state.pack.categories) {
    const opt = document.createElement("option");
    opt.value = cat.id;
    opt.textContent = cat.label;
    els.categorySelect.appendChild(opt);
  }

  setStatus(
    els.manifestStatus,
    `Loaded: ${state.pack.language.name} (${state.pack.language.nativeName})`,
    "ok"
  );
  await selectCategory(state.pack.categories[0].id);
}

async function handlePlay() {
  if (!state.item) return;
  try {
    els.audioEl.currentTime = 0;
    els.playBtnLabel.textContent = "Playing…";
    els.playbackStatus.textContent = `Playing "${state.item.orthography}" (${state.item.transliteration})…`;
    await els.audioEl.play();
    if (window.__SVARACHANAM_STATE__) {
      window.__SVARACHANAM_STATE__.playCount += 1;
      window.__SVARACHANAM_STATE__.lastPlaySucceeded = true;
    }
  } catch (err) {
    els.playBtnLabel.textContent = "Play Pronunciation";
    els.playbackStatus.textContent = `Playback error: ${err.message}`;
    if (window.__SVARACHANAM_STATE__) {
      window.__SVARACHANAM_STATE__.lastPlayError = err.message;
    }
  }
}

els.audioEl.addEventListener("ended", () => {
  els.playBtnLabel.textContent = "Play Pronunciation";
  els.playbackStatus.textContent = `Finished playing "${state.item?.orthography || ""}".`;
});

els.playBtn.addEventListener("click", handlePlay);

els.versionToggleBtn.addEventListener("click", async () => {
  state.useOriginal = !state.useOriginal;
  if (state.item) {
    await renderItem(state.item);
  }
});

els.packSelect.addEventListener("change", (e) => {
  selectPack(e.target.value).catch((err) => {
    setStatus(els.manifestStatus, `Error: ${err.message}`, "error");
  });
});

els.categorySelect.addEventListener("change", (e) => {
  selectCategory(e.target.value).catch((err) => {
    setStatus(els.decodeBadge, `Error: ${err.message}`, "error");
  });
});

els.recordingSelect.addEventListener("change", (e) => {
  const item = state.category.items.find((recording) => recording.id === e.target.value);
  if (item) renderItem(item).catch(() => {}); // renderItem displays decode failures.
});

async function init() {
  try {
    state.index = await loadPackIndex();
    els.packSelect.innerHTML = "";
    for (const pack of state.index.packs) {
      const opt = document.createElement("option");
      opt.value = pack.id;
      opt.textContent = `${pack.name} — ${pack.nativeName}`;
      els.packSelect.appendChild(opt);
    }
    await selectPack(state.index.packs[0].id);
  } catch (err) {
    setStatus(els.manifestStatus, `Load failed: ${err.message}`, "error");
    els.playbackStatus.textContent = err.message;
    console.error("Svarachanam init error:", err);
  }
}

init();
