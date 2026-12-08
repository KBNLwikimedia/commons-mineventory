// Searching Wikidata items (through the server, a read), shared by every search
// field: a short pause after typing, at least two letters, and an answer that
// arrives after a newer question is ignored. stop() ends a pending search when
// the component closes.

import { API, get, query } from "./api.js";

export const DELAY_MS = 300;
export const MIN_LETTERS = 2;

/* A hit as an item for a Codex menu: label, "Q… · description", and the hit itself. */
export function menuItem(hit) {
  return { value: hit.q, label: hit.label, description: [hit.q, hit.beschrijving].filter(Boolean).join(" · "), hit };
}

/* Whether a value is a Q-id of a Wikidata item (Q144), as cutter/ids.py checks it. */
export const isQid = (value) => /^Q[1-9]\d*$/.test(String(value || ""));

/* The page of a Wikidata item (Q144) or property (P180, as Property:P180). One place for every
   link to Wikidata (wish Olaf 6-12-2026). */
export const wikidataUrl = (id) => `https://www.wikidata.org/wiki/${/^P\d+$/.test(id || "") ? "Property:" : ""}${id}`;

/* The search page of Wikidata for a text (full text, items and lexemes), for when the menu has no
   more hits and the item was not among them (wish Olaf 8-12-2026). */
export const wikidataSearchUrl = (text) =>
  `https://www.wikidata.org/w/index.php?${new URLSearchParams({ search: (text || "").trim(), title: "Special:Search", fulltext: "1", ns0: "1", ns120: "1" })}`;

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

/* A searcher for one field. search(text, apply) calls apply(items, done, next): items
   are menu items; done is false while waiting and true once an answer is in; next is where
   the next page starts (null: no more). */
export function wikidataSearcher(language) {
  let timer = null;
  let asked = 0;
  return {
    search(text, apply) {
      clearTimeout(timer);
      const mine = ++asked;
      const term = (text || "").trim();
      if (term.length < MIN_LETTERS) {
        apply([], false);
        return;
      }
      apply(null, false);
      timer = setTimeout(async () => {
        let items = [];
        let next = null;
        try {
          const page = await searchPage(term, language);
          items = page.resultaten.map(menuItem);
          next = page.verder;
        } catch {
          items = [];
        }
        if (mine === asked) apply(items, true, next); // an older answer after a newer question: ignored
      }, DELAY_MS);
    },
    stop() {
      clearTimeout(timer);
      asked += 1;
    },
  };
}
