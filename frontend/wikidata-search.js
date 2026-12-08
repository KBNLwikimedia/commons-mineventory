// THE search while you type, for every search field with a menu of hits (wish Olaf 6/8-12-2026: one
// piece of code): Wikidata items (WikidataLookup.vue, KindPicker.vue) and categories on Commons
// (CategoryLookup.vue). A short pause, at least two letters, an answer that comes after a newer
// question is ignored, and 10 hits at a time: more() adds the next 10 while `next` says there are
// more. moreItem is the item for the bottom of a Codex menu (WikidataMenuItem.vue): "load more", and
// once there are no more, a link to the search page of the site for the same text.
// hits: what the server gives; state: "busy" while waiting, "none" when there were no hits.

import { computed, nextTick, onBeforeUnmount, ref } from "vue";
import { DELAY_MS, MIN_LETTERS, categoryPage, categorySearchUrl, searchPage, wikidataSearchUrl } from "./wikidata.js";

// The value of the "load more" item at the bottom of a menu; no item can have it.
export const MORE = "wikidata:meer";
// The value of the link to the search page at the bottom of a menu.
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

/* The search state for one field. `page(term, from)` gives {resultaten, verder}; `key(hit)` tells hits
   apart (no double when the next page repeats one); `searchUrl(term)` is the search page of the site;
   `words` the translation keys of the bottom item ({more, loading, search}). */
export function useSearch({ page, key, searchUrl, words }, t = null) {
  const hits = ref([]);
  const state = ref("");
  const next = ref(null); // where the next page starts; null: no more
  const loading = ref(false);
  const term = ref("");
  let asked = 0;
  let timer = null;
  const stop = () => {
    clearTimeout(timer);
    asked += 1;
  };
  onBeforeUnmount(stop);
  function search(value) {
    stop();
    const mine = asked;
    term.value = (value || "").trim();
    loading.value = false;
    next.value = null;
    if (term.value.length < MIN_LETTERS) {
      hits.value = [];
      state.value = "";
      return;
    }
    state.value = "busy";
    timer = setTimeout(async () => {
      let found = [];
      let following = null;
      try {
        ({ resultaten: found, verder: following } = await page(term.value, 0));
      } catch {
        found = [];
      }
      if (mine !== asked) return; // an older answer after a newer question: ignored
      hits.value = found;
      next.value = following;
      state.value = found.length ? "" : "none";
    }, DELAY_MS);
  }
  // The next 10 for the same term; an answer after a new search is ignored.
  async function more() {
    if (next.value === null || loading.value) return;
    const mine = asked;
    loading.value = true;
    try {
      const answer = await page(term.value, next.value);
      if (mine !== asked) return;
      const known = new Set(hits.value.map(key));
      hits.value = [...hits.value, ...answer.resultaten.filter((hit) => !known.has(key(hit)))];
      next.value = answer.verder;
    } catch {
      if (mine === asked) next.value = null; // not reachable: no button that does nothing
    } finally {
      if (mine === asked) loading.value = false;
    }
  }
  function clear() {
    stop();
    hits.value = [];
    state.value = "";
    next.value = null;
    loading.value = false;
  }
  // The item at the bottom of the menu (Codex' footer: stays in view while the menu scrolls): "load
  // more" while there are more; then the link to the search page; null before any hits.
  const moreItem = computed(() => {
    if (!t) return null;
    if (next.value !== null) return { value: MORE, label: loading.value ? t(words.loading) : t(words.more), more: true, disabled: loading.value };
    if (!hits.value.length || state.value || term.value.length < MIN_LETTERS) return null;
    return { value: SEARCH, label: t(words.search, { term: term.value }), search: true, url: searchUrl(term.value) };
  });
  return { hits, state, search, clear, next, loading, more, moreItem };
}

/* Wikidata items ({q, label, beschrijving}) in the interface language. */
export const useWikidataSearch = (language, t = null) =>
  useSearch(
    {
      page: (term, from) => searchPage(term, language, from),
      key: (hit) => hit.q,
      searchUrl: wikidataSearchUrl,
      words: { more: "wikidata.load_more", loading: "wikidata.loading_more", search: "wikidata.search_page" },
    },
    t,
  );

/* Categories on Commons ({naam}) that start with the text (wish Olaf 8-12-2026). */
export const useCategorySearch = (t = null) =>
  useSearch(
    {
      page: categoryPage,
      key: (hit) => hit.naam,
      searchUrl: categorySearchUrl,
      words: { more: "category.load_more", loading: "wikidata.loading_more", search: "category.search_page" },
    },
    t,
  );
