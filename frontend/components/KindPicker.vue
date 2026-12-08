<!--
  Choosing the kind of a cut-out (wish Olaf 6-12-2026: one field to search the list and to add to
  it), with Codex parts only: a CdxField whose description says you can add a Wikidata item, and a
  CdxLookup whose menu has two groups:
  - the kinds of the list (kinds.js): while the field is empty all of them, the chosen one first;
    typing keeps those that fit in name, Q-id or description;
  - from two letters on, the hits on Wikidata that are not a kind yet.
  Each item: name, (Q-id) as supporting text, the Wikidata description cut off with "…".
  Choosing a kind emits "choose" (its value); choosing a Wikidata hit emits "add" (the hit): the
  parent adds it as an own kind, for everyone, and chooses it.
-->
<template>
  <cdx-field class="cc-soort-kiezer" :disabled="disabled">
    <template #label>{{ t("kinds.picker_label") }}</template>
    <template #description>{{ full ? t("kinds.picker_full", { max: store.max_eigen }) : t("kinds.picker_help", { n: store.eigen.length, max: store.max_eigen }) }}</template>
    <cdx-lookup
      ref="lookup"
      class="cc-wikidata-menu"
      :selected="null"
      :input-value="text"
      :menu-items="menuItems"
      :menu-config="{ visibleItemLimit: 12, hideDescriptionOverflow: true, footer: typedLong && !full ? moreItem : null }"
      :placeholder="t('kinds.picker_placeholder')"
      :disabled="disabled"
      :maxlength="LIMITS.short"
      @update:input-value="typed"
      @update:selected="picked"
    >
      <template #menu-item="{ menuItem }"><wikidata-menu-item :item="menuItem" @more="loadMore" /></template>
      <template #no-results>{{ t("kinds.picker_none", { term: text.trim() }) }}</template>
    </cdx-lookup>
    <char-count :text="text" :max="LIMITS.short" />
  </cdx-field>
</template>

<script setup>
import { computed, inject, nextTick, onMounted, ref } from "vue";
import { CdxField, CdxLookup } from "@wikimedia/codex";
import { useT } from "../i18n.js";
import { MIN_LETTERS } from "../wikidata.js";
import { MORE, SEARCH, loadMoreInto, useWikidataSearch } from "../wikidata-search.js";
import WikidataMenuItem from "./WikidataMenuItem.vue";
import CharCount from "./CharCount.vue";
import { LIMITS } from "../limits.js";
import { isKind, kindDescription, matchKinds, refreshKinds, sortedKinds, useKinds } from "../kinds.js";

const props = defineProps({
  // The kind chosen now (first in the list while the field is empty).
  selected: { type: String, default: "" },
  disabled: { type: Boolean, default: false },
});
const emit = defineEmits(["choose", "add"]);
const t = useT();
const language = inject("language", "nl");
const store = useKinds(inject("config", null));
const text = ref("");
const { hits, state, search, more, moreItem } = useWikidataSearch(language, t);
const typedLong = computed(() => text.value.trim().length >= MIN_LETTERS);
const full = computed(() => store.eigen.length >= store.max_eigen);

const describe = (q) => (q ? kindDescription(q, language).text : "");
const rows = computed(() => sortedKinds(t, language));
// A value for a Wikidata hit that no kind can have.
const NEW = "wikidata:";

const menuItems = computed(() => {
  const typedText = text.value.trim();
  let found = matchKinds(rows.value, typedText, describe);
  if (!typedText) found = [...found.filter((kind) => kind.soort === props.selected), ...found.filter((kind) => kind.soort !== props.selected)];
  const listed = found.map((kind) => ({
    value: kind.soort,
    label: kind.soort === props.selected ? t("kinds.picker_current", { name: kind.name }) : kind.own ? `${kind.name} · ${t("kinds.own_mark")}` : kind.name,
    q: kind.q || undefined,
    description: describe(kind.q) || undefined,
  }));
  const groups = [];
  if (listed.length) groups.push({ label: t("kinds.picker_list", { n: listed.length }), items: listed });
  if (typedText.length >= MIN_LETTERS && !full.value) {
    const fresh = hits.value.filter((hit) => !isKind(hit.q));
    const items = fresh.length
      ? fresh.map((hit) => ({ value: NEW + hit.q, label: hit.label, q: hit.q, description: hit.beschrijving || undefined, hit }))
      : [{ value: "wikidata-state", label: state.value === "busy" ? t("describe.search_busy") : t("kinds.picker_wikidata_none", { term: typedText }), disabled: true }];
    groups.push({ label: t("kinds.picker_wikidata_title"), description: t("kinds.picker_wikidata_help"), items });
  }
  return groups;
});

function typed(value) {
  text.value = String(value ?? "");
  if (!full.value) search(text.value);
}
function picked(value) {
  if (!value) return;
  if (value === MORE) return loadMore(true);
  if (value === SEARCH) return window.open(moreItem.value?.url, "_blank", "noopener");
  if (String(value).startsWith(NEW)) {
    const hit = hits.value.find((one) => NEW + one.q === value);
    if (hit) emit("add", hit);
    return;
  }
  emit("choose", value);
}

// The next 10 Wikidata hits (the button at the bottom of the menu), as in WikidataLookup.vue.
const loadMore = (reopen = false) => loadMoreInto(lookup.value, more, reopen);

// Open with the list at once: the field gets the focus, and Codex shows the menu.
const lookup = ref(null);
onMounted(async () => {
  refreshKinds();
  await nextTick();
  lookup.value?.$el?.querySelector("input")?.focus();
});
</script>
