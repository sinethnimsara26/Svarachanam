let pending;
export function loadNotation() {
  pending ??= fetch(new URL('../data/learner-notation.json?v=026', import.meta.url), {cache:'no-store', signal:AbortSignal.timeout(6000), redirect:'error'})
    .then(async reply => {
      if (!reply.ok) throw Error('Notation unavailable');
      const registry = await reply.json();
      if (registry.schema !== 'svarachanam.learner-notation/v1' || !Array.isArray(registry.words)) throw Error('Notation schema');
      const words = new Map();
      for (const row of registry.words) {
        const key = notationKey(row.lang, row.native);
        if (words.has(key) || !/^[\u0900-\u097f ]+$/.test(row.deva)) throw Error('Notation identity');
        words.set(key, row.deva);
      }
      return {...registry, words};
    }).catch(error => { pending = undefined; throw error; });
  return pending;
}
export const notationKey = (lang, word) => lang.split('-')[0] + ':' + word.normalize('NFC');
export const notation = (registry, lang, word) => registry?.words.get(notationKey(lang, word));