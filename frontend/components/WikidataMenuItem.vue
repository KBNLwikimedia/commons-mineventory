<!--
  One row in a Codex menu of Wikidata items (the "menu-item" slot of CdxLookup), the same in every
  Wikidata search of the app (WikidataLookup.vue, KindPicker.vue), without a thumbnail (Olaf
  6-12-2026: not needed): the label, a short mark (supportingText), the description cut off with "…", and on the right the
  Q-id as a link to the item on Wikidata, in a new tab (wish Olaf 6-12-2026). A click on the Q-id
  only opens Wikidata; a click elsewhere on the row chooses the item, as before. The Codex classes of
  a menu item are kept, so it looks like one.
  The item with `more` is the button at the bottom of the menu that loads the next 10 hits (wish
  Olaf 8-12-2026): a click emits "more" and keeps the menu open (it does not choose); Enter on it
  chooses its value, which the field also takes as "load more" (MORE in wikidata-search.js).
-->
<template>
  <span v-if="item.more" class="cdx-menu-item__content cc-wikidata-meer" @mousedown.stop.prevent @click.stop="item.disabled || emit('more')">
    <cdx-icon :icon="cdxIconDownTriangle" size="x-small" />{{ item.label }}
  </span>
  <!-- All hits loaded: the search page of Wikidata, in a new tab (wish Olaf 8-12-2026). -->
  <a v-else-if="item.search" class="cdx-menu-item__content cc-wikidata-meer" :href="item.url" target="_blank" rel="noopener" @mousedown.stop.prevent @click.stop>
    <cdx-icon :icon="cdxIconSearch" size="x-small" />{{ item.label }}
  </a>
  <span v-else class="cdx-menu-item__content cc-wikidata-regel">
    <span class="cdx-menu-item__text">
      <span class="cdx-menu-item__text__label"><bdi>{{ item.label }}</bdi></span>
      <!-- Already there (an item that is already a kind): a warning sign with why it cannot be chosen
           (wish Olaf 8-12-2026); Codex greys the row and does not let you choose it. -->
      <span v-if="item.supportingText" class="cdx-menu-item__text__supporting-text" :class="{ 'cc-wikidata-al-daar': item.known }"><cdx-icon v-if="item.known" :icon="cdxIconAlert" size="x-small" /><bdi>{{ item.supportingText }}</bdi></span>
      <span v-if="item.description" class="cdx-menu-item__text__description"><bdi>{{ item.description }}</bdi></span>
    </span>
    <!-- mousedown.prevent keeps the focus in the field (the menu stays), .stop keeps the row from choosing. -->
    <!-- A category on Commons (WikidataLookup source="categorie"): the link opens it on Commons. -->
    <a v-if="item.link" class="cc-wikidata-regel-q" :href="item.link" target="_blank" rel="noopener" v-tooltip="item.linkText" @mousedown.stop.prevent @click.stop>{{ item.linkText }}</a>
    <a v-else-if="item.q" class="cc-wikidata-regel-q" :href="wikidataUrl(item.q)" target="_blank" rel="noopener" v-tooltip="t('wikidata.open_item', { q: item.q })" @mousedown.stop.prevent @click.stop>{{ item.q }}</a>
  </span>
</template>

<script setup>
import { CdxIcon } from "@wikimedia/codex";
import { cdxIconAlert, cdxIconDownTriangle, cdxIconSearch } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";
import { wikidataUrl } from "../wikidata.js";

defineProps({
  // The menu item: {label, q, supportingText, description, known}, {label, more, disabled} or {label, search, url}.
  item: { type: Object, required: true },
});
const emit = defineEmits(["more"]);
const t = useT();
</script>
