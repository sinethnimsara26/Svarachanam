import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const bindings = new URL("../../../target/svarachanam-web/", import.meta.url);
const { initSync, inspect_language_pack } = await import(
  new URL("svarachanam_wasm.js", bindings)
);
initSync({ module: readFileSync(new URL("svarachanam_wasm_bg.wasm", bindings)) });

const packs = new URL("../../../web/data/packs/", import.meta.url);
const sample = readFileSync(new URL("tam-in-sample.json", packs), "utf8");
const pilot = readFileSync(new URL("tam-in-pilot.json", packs), "utf8");
for (const [manifest, count] of [[sample, 1], [pilot, 6]]) {
  const { pack } = JSON.parse(inspect_language_pack(manifest));
  assert.equal(pack.recording_count, count);
  assert.equal(pack.exploratory_listening.eligible, count);
  assert.equal(pack.scored_identification.eligible, 0);
  assert.equal(pack.matched_pair_discrimination.eligible, 0);
  assert.equal(pack.speaker_independent_evaluation.eligible, 0);
}
assert.equal(JSON.parse(inspect_language_pack("{")).errors[0].stage, "json");
const unsafe = JSON.parse(sample);
unsafe.categories[0].items[0].audio.normalizedPath = "../outside.wav";
assert.equal(JSON.parse(inspect_language_pack(JSON.stringify(unsafe))).errors[0].code, "unsafe_path");
console.log("WASM smoke passed (two valid packs, bad JSON, unsafe path).");
