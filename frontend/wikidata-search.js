// The state of a Wikidata search while you type, shared by every place that shows Wikidata hits
// (WikidataLookup.vue, KindPicker.vue; wish Olaf 6-12-2026: one piece of code). Uses
// wikidataSearcher (wikidata.js): a short pause, at least two letters, older answers ignored.
// hits: [{q, label, beschrijving}]; state: "busy" while waiting, "none" when there were no hits.
// 10 hits at a time: more() adds the next 10 while `next` says there are more (wish Olaf 8-12-2026);
// moreItem is the item for the bottom of a Codex menu that asks for them (WikidataMenuItem.vue); once
// there are no more, it is a link to the search page of Wikidata for the same text (wish Olaf 8-12-2026).

import { computed, nextTick, onBeforeUnmount, ref } from "vue";
import { MIN_LETTERS, searchPage, wikidataSearchUrl, wikidataSearcher } from "./wikidata.js";

// The value of the "load more" item at the bottom of a menu; no item can have it.
export const MORE = "wikidata:meer";
// The value of the link to the search page of Wikidata at the bottom of a menu.
export const SEARCH = "wikidata:zoekpagina";

// The items of the menu of a CdxLookup (its component), without the "load more" button.
function menuRows(lookup) {
  const root = lookup?.$el;
  return root ? [...root.querySelectorAll(".cdx-menu-item")].filter((row) => !row.querySelector(".cc-wikidata-meer")) : [];
}

/* Load the next 10 hits into the menu of `lookup` and scroll the menu so the first new hit is at
   the top (wish Olaf 8-12-2026: the menu moves along to what was loaded, not only its scroll bar).
   `reopen`: Codex closed the menu (the button chosen with Enter); open it again. */
export async function loadMoreInto(lookup, more, reopen = false) {
  const before = menuRows(lookup).length;
  await more();
  await nextTick();
  if (reopen && lookup) {
    lookup.expanded = true;
    await nextTick();
  }
  const first = menuRows(lookup)[before];
  const box = first?.closest(".cdx-menu__listbox");
  if (first && box) box.scrollTop += first.getBoundingClientRect().top - box.getBoundingClientRect().top;
}

export function useWikidataSearch(language, t = null) {
  const hits = ref([]);
  const state = ref("");
  const next = ref(null); // where the next page starts; null: no more
  const loading = ref(false);
  const term = ref("");
  let asked = 0;
  const searcher = wikidataSearcher(language);
  onBeforeUnmount(() => searcher.stop());
  function search(value) {
    const long = (value || "").trim().length >= MIN_LETTERS;
    term.value = (value || "").trim();
    asked += 1;
    loading.value = false;
    searcher.search(value, (found, done, following = null) => {
      if (found) hits.value = found.map((item) => item.hit);
      else if (!long) hits.value = [];
      next.value = done && found ? following : null;
      state.value = !done ? (long ? "busy" : "") : hits.value.length ? "" : "none";
    });
  }
  // The next 10 for the same term; an answer after a new search is ignored.
  async function more() {
    if (next.value === null || loading.value) return;
    const mine = asked;
    loading.value = true;
    try {
      const page = await searchPage(term.value, language, next.value);
      if (mine !== asked) return;
      const known = new Set(hits.value.map((hit) => hit.q));
      hits.value = [...hits.value, ...page.resultaten.filter((hit) => !known.has(hit.q))];
      next.value = page.verder;
    } catch {
      if (mine === asked) next.value = null; // Wikidata not reachable: no button that does nothing
    } finally {
      if (mine === asked) loading.value = false;
    }
  }
  function clear() {
    searcher.stop();
    asked += 1;
    hits.value = [];
    state.value = "";
    next.value = null;
    loading.value = false;
  }
  // The item at the bottom of the menu (Codex' footer: stays in view while the menu scrolls): "load
  // more" while there are more; then the link to Wikidata's search page; null before any hits.
  const moreItem = computed(() => {
    if (!t) return null;
    if (next.value !== null) return { value: MORE, label: loading.value ? t("wikidata.loading_more") : t("wikidata.load_more"), more: true, disabled: loading.value };
    if (!hits.value.length || state.value || term.value.length < MIN_LETTERS) return null;
    return { value: SEARCH, label: t("wikidata.search_page", { term: term.value }), search: true, url: wikidataSearchUrl(term.value) };
  });
  return { hits, state, search, clear, next, loading, more, moreItem };
}
