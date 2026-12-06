// Proposals for "depicts" (P180), shared by the cut-out window (Magnifier.vue) and the whole image
// (OriginalData.vue) (wish Olaf 6-12-2026: one piece of code, not two copies that drift apart).
// A row is {key, q, label, beschrijving, bronnen, terms, search?, ai, ...}: a search term from the
// AI or the title is looked up on Wikidata (free, cached), rows with the same item become one, and
// label and description come in the language of the interface.

import { bestHit, itemInfo, pickLanguage, searchItems } from "./wikidata.js";

// How many terms are looked up at the same time.
const AT_ONCE = 3;

/* Look up the rows that have a search term: the best hit becomes their item. Rows without an
   answer stay without an item. `stillWanted()` false (another object meanwhile): stop, and
   return false. */
export async function resolveTerms(rows, stillWanted = () => true) {
  const open = rows.filter((row) => row.search);
  for (let i = 0; i < open.length; i += AT_ONCE) {
    await Promise.all(
      open.slice(i, i + AT_ONCE).map(async (row) => {
        const hit = bestHit(await searchItems(row.search, "en").catch(() => []), row.search);
        if (hit) Object.assign(row, { q: hit.q, label: hit.label, beschrijving: hit.beschrijving || "" });
      }),
    );
    if (!stillWanted()) return false;
  }
  return true;
}

// The same entry in a list: an object by its id, anything else by itself.
const sameEntry = (a, b) => (a && typeof a === "object" ? a.id === b?.id : a === b);

/* One row per item: the rows with the same Q-id together, their lists (`lists`, e.g. bronnen,
   terms, objecten) joined without doubles; AI only when all of them are. With `members` each
   merged row keeps the rows it was made of. Rows without an item are left out. */
export function mergeByItem(rows, { lists = ["bronnen", "terms"], members = false } = {}) {
  const byQ = new Map();
  for (const row of rows.filter((r) => r.q)) {
    const one = byQ.get(row.q);
    if (!one) {
      const copy = { ...row, ai: Boolean(row.ai) };
      for (const name of lists) copy[name] = [...(row[name] || [])];
      if (members) copy.members = [row];
      byQ.set(row.q, copy);
      continue;
    }
    if (members) one.members.push(row);
    for (const name of lists) for (const entry of row[name] || []) if (!one[name].some((x) => sameEntry(x, entry))) one[name].push(entry);
    one.ai = one.ai && Boolean(row.ai);
  }
  return [...byQ.values()];
}

/* Label and description of the rows' items from Wikidata (free, cached), in the language of the
   interface, with the language they are in (for LanguageMark). Without an answer the rows keep
   what they have. */
export async function describeRows(rows, language) {
  try {
    const info = await itemInfo(rows.map((row) => row.q));
    for (const row of rows) {
      const one = info[row.q];
      if (!one) continue;
      const name = pickLanguage(one.label, language);
      const description = pickLanguage(one.beschrijving, language);
      Object.assign(row, { beschrijving: description.text, beschrijvingTaal: description.lang });
      if (name.text) Object.assign(row, { label: name.text, labelTaal: name.lang });
    }
  } catch {
    // Wikidata not reachable: the rows keep their texts.
  }
}
