// Wikidata through the server (reads): searching items, their labels, links and images. The search
// while you type (a short pause, at least two letters, older answers ignored, 10 at a time) is
// useSearch in wikidata-search.js, for Wikidata and for categories on Commons alike.

import { API, get, query } from "./api.js";

export const DELAY_MS = 300;
export const MIN_LETTERS = 2;

/* Whether a value is a Q-id of a Wikidata item (Q144), as cutter/ids.py checks it. */
export const isQid = (value) => /^Q[1-9]\d*$/.test(String(value || ""));

/* The page of a Wikidata item (Q144) or property (P180, as Property:P180). One place for every
   link to Wikidata (wish Olaf 6-12-2026). */
export const wikidataUrl = (id) => `https://www.wikidata.org/wiki/${/^P\d+$/.test(id || "") ? "Property:" : ""}${id}`;

/* The search page of Wikidata for a text (full text, items and lexemes), for when the menu has no
   more hits and the item was not among them (wish Olaf 8-12-2026). */
export const wikidataSearchUrl = (text) =>
  `https://www.wikidata.org/w/index.php?${new URLSearchParams({ search: (text || "").trim(), title: "Special:Search", fulltext: "1", ns0: "1", ns120: "1" })}`;

/* One page of categories on Commons that start with `term` ({resultaten: [{naam}], verder}), for the
   category field of the Commons concept (wish Olaf 8-12-2026). */
export async function categoryPage(term, from = 0) {
  const answer = await get(`${API}/commons/categorieen${query({ categorie: term, ...(from ? { vanaf: from } : {}) })}`);
  return { resultaten: answer.resultaten || [], verder: answer.verder ?? null };
}

/* The search page of Commons for categories (full text), for when the menu has no more hits. */
export const categorySearchUrl = (text) =>
  `https://commons.wikimedia.org/w/index.php?${new URLSearchParams({ search: (text || "").trim(), title: "Special:Search", fulltext: "1", ns14: "1" })}`;

/* The image (P18) of a Wikidata item, through our own server. */
export const itemImage = (q, width = 120) => `${API}/wikidata/${q}/afbeelding?w=${width}`;
/* For @error on the image of an item: an item without an image shows nothing, not a broken icon. */
export const hideImage = (event) => (event.target.style.visibility = "hidden");
/* The logo (P154) of a Wikidata item (a collection, a place), through our own server. */
export const itemLogo = (q, width = 64) => `${API}/wikidata/${q}/logo?w=${width}`;

// A Wikidata label or description ({nl, en, mul?, andere?: {taal, waarde}}) in the language of the
// interface; without one the other of nl/en, then the multilingual label, then another language
// (wish Olaf 17-11-2026: never empty when Wikidata has something). "" when there is nothing.
export function inLanguage(texts, language) {
  return pickLanguage(texts, language).text;
}

// The same, with the language it is in ({text, lang}), so a fallback can carry a mark
// (LanguageMark.vue, wish Olaf 19-11-2026). lang is "" when there is no text.
export function pickLanguage(texts, language) {
  if (!texts) return { text: "", lang: "" };
  const other = language === "en" ? "nl" : "en";
  for (const lang of [language, other, "mul"]) if (texts[lang]) return { text: texts[lang], lang };
  if (texts.andere?.waarde) return { text: texts.andere.waarde, lang: texts.andere.taal || "" };
  return { text: "", lang: "" };
}

// The name of a depicts statement of the SDC (label per language from the server), else the
// one-language fields of before 0.44.0, else the Q-id (without a language, so no mark).
export function statementName(statement, language) {
  const picked = pickLanguage(statement?.labels || { nl: statement?.label_taal ? "" : statement?.label, en: statement?.label_en }, language);
  if (picked.text) return picked;
  return { text: statement?.label || statement?.waarde || statement?.q || "", lang: statement?.label_taal || "" };
}

// The best Wikidata hit for a search term: the label exactly as the term first ("lemon" the
// fruit, not "LemON" the band), then the same letters in another case, then a label containing
// it, else the first hit. Shared by the window for the whole image and that of a cut-out.
export function bestHit(hits, term) {
  const exact = String(term || "").trim();
  const lower = exact.toLowerCase();
  return (
    hits.find((h) => h.label === exact) ||
    hits.find((h) => (h.label || "").toLowerCase() === lower) ||
    hits.find((h) => (h.label || "").toLowerCase().includes(lower)) ||
    hits[0] ||
    null
  );
}

// Label and description per Q-id ({Q: {label: {nl, en}, beschrijving: {nl, en}}}), free and cached.
export async function itemInfo(ids) {
  const list = [...new Set(ids.filter(Boolean))];
  const result = {};
  for (let i = 0; i < list.length; i += 50) {
    const data = await get(`${API}/wikidata/items${query({ ids: list.slice(i, i + 50).join("|") })}`);
    Object.assign(result, data.items || {});
  }
  return result;
}

export async function searchItems(term, language) {
  return (await searchPage(term, language)).resultaten;
}

/* One page of hits (10) from hit `from` on: {resultaten, verder}, verder being where the next page
   starts, or null when Wikidata has no more ("Meer laden", wish Olaf 8-12-2026). */
export async function searchPage(term, language, from = 0) {
  const answer = await get(`${API}/wikidata/zoek${query({ q: term, taal: language, ...(from ? { vanaf: from } : {}) })}`);
  return { resultaten: answer.resultaten || [], verder: answer.verder ?? null };
}
