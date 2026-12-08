<!--
  THE search field for Wikidata items (wish Olaf 6-12-2026: one piece of code for every Wikidata
  search in the app, with one look, conform Codex): a CdxLookup. While you type (useWikidataSearch:
  a short pause, at least two letters, older answers ignored) the hits come in its menu: the label,
  the Q-id in brackets and the description, small, cut off with "…", as in KindPicker.vue.
  Choosing a hit emits "select" with the hit ({q, label, beschrijving}).
  No thumbnails in the menu (Olaf 6-12-2026: not needed); the Q-id on the right opens the item.
  - fill: after a choice the field shows the chosen label (a value being edited); without it the
    field empties itself (adding an item).
  - start: a text to search for at once when the field appears (another item for a row).
  - v-model:text: the text in the field, when the parent needs it.
  - known: a function (Q-id → text or ""): a hit it knows gets that text and cannot be chosen
    (an own kind that is already in the list of kinds).
  Used for an own kind of image, depicts in the cut-out window and the Commons concept, another
  item for a row, adding an item for the original, and an item value in the structured data.
  - source="categorie": the same field and menu for categories on Commons (wish Olaf 8-12-2026):
    hits {naam}, on the right a link to the category; "select" gives the hit.
-->
<template>
  <cdx-lookup
    ref="lookup"
    class="cc-wikidata-zoeken cc-wikidata-menu"
    :selected="selected"
    :input-value="text"
    :menu-items="menuItems"
    :menu-config="{ visibleItemLimit: 10, hideDescriptionOverflow: true, footer: moreItem }"
    :id="id || undefined"
    :start-icon="cdxIconSearch"
    :placeholder="placeholder"
    :aria-label="label"
    :disabled="disabled"
    :maxlength="limit"
    clearable
    @update:input-value="typed"
    @update:selected="picked"
    @keydown.enter.prevent
  >
    <!-- Each row with the Q-id on the right as a link to Wikidata (WikidataMenuItem.vue). -->
    <template #menu-item="{ menuItem }"><wikidata-menu-item :item="menuItem" @more="loadMore" /></template>
    <!-- While waiting: "searching", not "nothing found" (the answer is not there yet). -->
    <template #no-results>
      {{ state === "none" ? t(categories ? "category.search_none" : "describe.search_none", { term: (text || "").trim() }) : t(categories ? "category.search_busy" : "describe.search_busy") }}
      <!-- Nothing found here: the search page of Wikidata may still find it (wish Olaf 8-12-2026). -->
      <a v-if="state === 'none'" class="cc-wikidata-zoekpagina" :href="(categories ? categorySearchUrl : wikidataSearchUrl)(text)" target="_blank" rel="noopener" @mousedown.prevent>{{ t(categories ? "category.search_page" : "wikidata.search_page", { term: (text || "").trim() }) }}</a>
    </template>
  </cdx-lookup>
  <char-count :text="text" :max="limit" />
</template>

<script setup>
import { computed, inject, nextTick, onMounted, ref } from "vue";
import { CdxLookup } from "@wikimedia/codex";
import { cdxIconSearch } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";
import { MORE, SEARCH, loadMoreInto, useCategorySearch, useWikidataSearch } from "../wikidata-search.js";
import { categorySearchUrl, wikidataSearchUrl } from "../wikidata.js";
import { commonsFileUrl } from "../state.js";
import WikidataMenuItem from "./WikidataMenuItem.vue";
import CharCount from "./CharCount.vue";
import { LIMITS } from "../limits.js";

const props = defineProps({
  label: { type: String, required: true },
  placeholder: { type: String, default: "" },
  disabled: { type: Boolean, default: false },
  fill: { type: Boolean, default: false },
  start: { type: String, default: "" },
  id: { type: String, default: "" },
  known: { type: Function, default: null },
  // "wikidata" (items) or "categorie" (categories on Commons).
  source: { type: String, default: "wikidata" },
});
const text = defineModel("text", { type: String, default: "" });
const emit = defineEmits(["select"]);
const t = useT();
const language = inject("language", "nl");
const categories = props.source === "categorie";
const { hits, state, search, clear, more, moreItem } = categories ? useCategorySearch(t) : useWikidataSearch(language, t);
// A category is a page title on Commons: at most 255 bytes there (wish Olaf 8-12-2026).
const limit = categories ? LIMITS.category : LIMITS.short;
const valueOf = (hit) => (categories ? hit.naam : hit.q);
const selected = ref(null);

const menuItems = computed(() =>
  hits.value.map((hit) => {
    if (categories) return { value: hit.naam, label: hit.naam, link: commonsFileUrl(`Category:${hit.naam}`), linkText: t("category.open") };
    const mark = props.known?.(hit.q) || "";
    return {
      value: hit.q,
      label: hit.label,
      q: hit.q,
      supportingText: mark || undefined,
      description: hit.beschrijving || undefined,
      disabled: Boolean(mark),
      known: Boolean(mark),
    };
  }),
);

function typed(value) {
  text.value = String(value ?? "");
  search(text.value);
}
async function picked(q) {
  if (!q) return;
  if (q === MORE) return loadMore(true);
  if (q === SEARCH) return window.open(moreItem.value?.url, "_blank", "noopener");
  const hit = hits.value.find((one) => valueOf(one) === q);
  if (!hit) return;
  selected.value = q;
  clear();
  text.value = props.fill ? hit.label : "";
  emit("select", hit); // after the text: a parent that forgets its value on typing keeps the choice
  // Codex puts the label of the chosen item in the field: then free the choice and, when adding
  // an item, empty the field again.
  await nextTick();
  selected.value = null;
  await nextTick();
  text.value = props.fill ? hit.label : "";
  clear(); // no new search for the label Codex put in the field
}

// The next 10 hits (the button at the bottom of the menu). Chosen with Enter, Codex closes the menu:
// then it opens again, with the new hits.
const loadMore = (reopen = false) => loadMoreInto(lookup.value, more, reopen);

// A start text: search at once, with the focus in the field so the menu opens with the hits.
const lookup = ref(null);
onMounted(async () => {
  if (!props.start) return;
  typed(props.start);
  await nextTick();
  lookup.value?.$el?.querySelector("input")?.focus();
});
</script>
