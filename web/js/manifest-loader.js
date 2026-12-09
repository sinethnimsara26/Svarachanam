/**
 * Minimal, data-driven language pack loader for Svarachanam.
 * New languages and sound categories are added via JSON manifests under data/
 * without modifying core application logic.
 */

export async function loadPackIndex(indexUrl = "./data/pack-index.json") {
  const response = await fetch(indexUrl, { cache: "no-cache" });
  if (!response.ok) {
    throw new Error(`Failed to load pack index (${response.status}): ${indexUrl}`);
  }
  const indexData = await response.json();
  if (!indexData || !Array.isArray(indexData.packs) || indexData.packs.length === 0) {
    throw new Error("Pack index is empty or malformed.");
  }
  return indexData;
}

export async function loadLanguagePack(manifestPath) {
  const response = await fetch(manifestPath, { cache: "no-cache" });
  if (!response.ok) {
    throw new Error(`Failed to load language pack (${response.status}): ${manifestPath}`);
  }
  const manifest = await response.json();
  validateManifest(manifest);
  return manifest;
}

export function validateManifest(manifest) {
  if (!manifest || typeof manifest !== "object") {
    throw new Error("Language pack manifest must be a JSON object.");
  }
  if (!manifest.id || !manifest.language || !manifest.language.name) {
    throw new Error("Manifest missing required 'id' or 'language.name'.");
  }
  if (!Array.isArray(manifest.categories) || manifest.categories.length === 0) {
    throw new Error("Manifest must define at least one sound category.");
  }
  for (const cat of manifest.categories) {
    if (!cat.id || !cat.label || !Array.isArray(cat.items) || cat.items.length === 0) {
      throw new Error(`Category '${cat?.id || "unknown"}' must contain at least one item.`);
    }
    for (const item of cat.items) {
      if (!item.id || !item.orthography || !item.audio || !item.audio.normalizedPath) {
        throw new Error(`Item '${item?.id || "unknown"}' missing required audio or orthography fields.`);
      }
    }
  }
  return true;
}
