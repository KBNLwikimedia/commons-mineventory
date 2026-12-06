// The kinds of image the AI chooses from for a cut-out (wish Olaf 5-12-2026): the fixed list with
// its Wikidata items and the kinds users added themselves as Wikidata items (cutter/soorten.py).
// One reactive list for the whole page, filled from the page's config and kept up to date by
// every change, so the (i) window and the choice of a kind always show the same.

import { reactive } from "vue";
import { API, del, get, post } from "./api.js";
import { isQid, itemInfo, pickLanguage } from "./wikidata.js";

const kinds = reactive({ vast: [], eigen: [], max_eigen: 25, filled: false });

export function useKinds(config) {
  if (!kinds.filled && config?.soorten) Object.assign(kinds, config.soorten, { filled: true });
  return kinds;
}

const take = (listing) => Object.assign(kinds, listing, { filled: true });
export const addKind = async (q) => take(await post(`${API}/soorten`, { q }));
export const removeKind = async (q) => take(await del(`${API}/soorten/${encodeURIComponent(q)}`));
export const restoreKinds = async () => take(await post(`${API}/soorten`, { terugzetten: true }));

/* The list fresh from the server (free), then the descriptions of new items: when the window with
   all kinds or the choice of a kind opens, so both show what was added meanwhile, also in another
   tab or by another user (wish Olaf 6-12-2026). Without an answer the list stays as it is. */
export async function refreshKinds() {
  try {
    take(await get(`${API}/soorten`));
  } catch {
    // Not reachable: keep the list we have.
  }
  await loadKindDescriptions();
}

// The Wikidata descriptions of the kinds' items ({Q: {nl, en, mul}}), fetched once when the window
// with all kinds opens (free, cached on the server). A failed fetch leaves them out.
const descriptions = reactive({});
export async function loadKindDescriptions() {
  const missing = [...kinds.vast, ...kinds.eigen].map((entry) => entry.q).filter((q) => q && !(q in descriptions));
  if (!missing.length) return;
  for (const q of missing) descriptions[q] = null;
  try {
    const info = await itemInfo(missing);
    for (const q of missing) descriptions[q] = info[q]?.beschrijving || null;
  } catch {
    for (const q of missing) delete descriptions[q];
  }
}

// The short description of a kind's item as {text, lang} (wish Olaf 6-12-2026): in the interface
// language, else the other of nl/en, else the multilingual one, else none (no other languages).
export function kindDescription(q, language) {
  const texts = descriptions[q];
  return texts ? pickLanguage({ ...texts, andere: null }, language) : { text: "", lang: "" };
}

// The own kind with this Q-id, if any.
export const ownKind = (kind) => kinds.eigen.find((entry) => entry.q === kind) || null;

// The name of a kind in the interface language: a fixed kind (also one of an older list, such as
// "gebouw") through the translations, an own kind by its Wikidata name; an unknown Q-id as is.
// Returns {text, lang}: lang is set when an own kind has no name in the interface language.
export function kindName(kind, t, language = "nl") {
  if (!kind) return { text: "", lang: "" };
  const own = ownKind(kind);
  if (own) {
    const picked = pickLanguage({ nl: own.nl, en: own.en }, language);
    return { text: picked.text || kind, lang: picked.lang === language ? "" : picked.lang };
  }
  if (isQid(kind)) return { text: kind, lang: "" };
  return { text: t(`kind.${kind}`), lang: "" };
}

// The Wikidata item of a kind (fixed or own), or "".
export function kindItem(kind) {
  return (kinds.vast.find((entry) => entry.soort === kind) || ownKind(kind) || {}).q || "";
}

// All kinds as {soort, q, name, own}, alphabetical in the interface language, "anders" last.
export function sortedKinds(t, language) {
  const all = [...kinds.vast, ...kinds.eigen].map((entry) => ({ ...entry, name: kindName(entry.soort, t, language).text, own: !kinds.vast.includes(entry) }));
  const other = all.filter((entry) => entry.soort === "anders");
  return [...all.filter((entry) => entry.soort !== "anders").sort((a, b) => a.name.localeCompare(b.name)), ...other];
}

// Whether a Q-id is already a kind (fixed or own).
export const isKind = (q) => [...kinds.vast, ...kinds.eigen].some((entry) => entry.q === q);

// Text for comparing: lower case, without accents.
const plain = (value) => String(value || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();

/* The kinds that fit a typed text (wish Olaf 6-12-2026: first see whether it is already in the list):
   every word must occur in the name, or start a word of the Q-id, the key or the Wikidata
   description (so "ets" does not find "schets"). Rows as
   sortedKinds gives them; `description(q)` gives the description text. Names that start with the
   text first. An empty text: all rows. */
export function matchKinds(rows, text, description = () => "") {
  const words = plain(text).split(/\s+/).filter(Boolean);
  if (!words.length) return rows;
  const found = rows.filter((row) => {
    const name = plain(row.name);
    const starts = plain([row.q, row.soort, description(row.q)].join(" ")).split(/[^\p{L}\p{N}]+/u);
    return words.every((word) => name.includes(word) || starts.some((one) => one.startsWith(word)));
  });
  const start = plain(text).trim();
  return [...found.filter((row) => plain(row.name).startsWith(start)), ...found.filter((row) => !plain(row.name).startsWith(start))];
}
