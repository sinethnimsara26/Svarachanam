let pending;
export function loadNotation() {
  pending ??= fetch(new URL('../data/learner-notation.json?v=027', import.meta.url), {cache:'no-store', signal:AbortSignal.timeout(6000), redirect:'error'})
    .then(async reply => {
      if (!reply.ok) throw Error('Notation unavailable');
      const registry = await reply.json();
      if (registry.schema !== 'svarachanam.learner-notation/v2' || !Array.isArray(registry.words)) throw Error('Notation schema');
      const words = new Map(), records = new Map();
      for (const row of registry.words) {
        const key = notationKey(row.lang, row.native);
        if (records.has(key) || (row.learner_deva!==null && !/^[\u0900-\u097f ]+$/.test(row.learner_deva)) ||
            !['expected','partial-observation','verified'].includes(row.notation_status) || typeof row.evidence!=='string' || !row.evidence ||
            (row.notation_status==='verified' && (!row.observed_ipa || !row.source_sha256))) throw Error('Notation identity');
        words.set(key, row.learner_deva); records.set(key,row);
      }
      return {...registry, words, records};
    }).catch(error => { pending = undefined; throw error; });
  return pending;
}
export const notationKey = (lang, word) => lang.split('-')[0] + ':' + word.normalize('NFC');
export const notation = (registry, lang, word) => registry?.words.get(notationKey(lang, word));
export const notationRecord = (registry, lang, word) => registry?.records.get(notationKey(lang, word));