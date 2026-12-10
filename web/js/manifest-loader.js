let engine;

async function textAt(path) {
  const response = await fetch(new URL(path, document.baseURI));
  if (!response.ok) throw new Error(`Could not load ${path} (HTTP ${response.status}).`);
  return response.text();
}

function checked(payload, label) {
  const value = JSON.parse(payload);
  if (value.errors) {
    const problem = value.errors[0];
    const field = problem.path ? ` (${problem.path})` : "";
    throw new Error(`${label} did not pass Rust validation${field}. ${problem.message}`);
  }
  return value;
}

export async function loadPackIndex() {
  try {
    engine = await import("../wasm/svarachanam_wasm.js");
    await engine.default();
  } catch {
    throw new Error("The Rust practice engine could not start. Use the Windows launcher and re-extract the ZIP if the problem continues.");
  }
  const raw = await textAt("./data/pack-index.json");
  return { raw, ...checked(engine.read_pack_index(raw), "The language index").index };
}

export async function loadLanguagePack(index, position) {
  const raw = await textAt(index.packs[position].manifestPath);
  return {
    raw,
    ...checked(engine.read_indexed_pack(raw, index.raw, position), "The language pack"),
  };
}

export function startListening(raw, contrast) {
  return new engine.Listening(raw, contrast);
}
