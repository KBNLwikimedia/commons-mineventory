// The state of a Wikidata search while you type, shared by every place that shows Wikidata hits
// (WikidataLookup.vue, KindPicker.vue; wish Olaf 6-12-2026: one piece of code). Uses
// wikidataSearcher (wikidata.js): a short pause, at least two letters, older answers ignored.
// hits: [{q, label, beschrijving}]; state: "busy" while waiting, "none" when there were no hits.

import { onBeforeUnmount, ref } from "vue";
import { MIN_LETTERS, wikidataSearcher } from "./wikidata.js";

export function useWikidataSearch(language) {
  const hits = ref([]);
  const state = ref("");
  const searcher = wikidataSearcher(language);
  onBeforeUnmount(() => searcher.stop());
  function search(value) {
    const long = (value || "").trim().length >= MIN_LETTERS;
    searcher.search(value, (found, done) => {
      if (found) hits.value = found.map((item) => item.hit);
      else if (!long) hits.value = [];
      state.value = !done ? (long ? "busy" : "") : hits.value.length ? "" : "none";
    });
  }
  function clear() {
    searcher.stop();
    hits.value = [];
    state.value = "";
  }
  return { hits, state, search, clear };
}
