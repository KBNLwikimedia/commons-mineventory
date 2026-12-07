<!--
  One row in a Codex menu of Wikidata items (the "menu-item" slot of CdxLookup), the same in every
  Wikidata search of the app (WikidataLookup.vue, KindPicker.vue), without a thumbnail (Olaf
  6-12-2026: not needed): the label, a short mark (supportingText), the description cut off with "…", and on the right the
  Q-id as a link to the item on Wikidata, in a new tab (wish Olaf 6-12-2026). A click on the Q-id
  only opens Wikidata; a click elsewhere on the row chooses the item, as before. The Codex classes of
  a menu item are kept, so it looks like one.
-->
<template>
  <span class="cdx-menu-item__content cc-wikidata-regel">
    <span class="cdx-menu-item__text">
      <span class="cdx-menu-item__text__label"><bdi>{{ item.label }}</bdi></span>
      <span v-if="item.supportingText" class="cdx-menu-item__text__supporting-text"><bdi>{{ item.supportingText }}</bdi></span>
      <span v-if="item.description" class="cdx-menu-item__text__description"><bdi>{{ item.description }}</bdi></span>
    </span>
    <!-- mousedown.prevent keeps the focus in the field (the menu stays), .stop keeps the row from choosing. -->
    <a v-if="item.q" class="cc-wikidata-regel-q" :href="wikidataUrl(item.q)" target="_blank" rel="noopener" v-tooltip="t('wikidata.open_item', { q: item.q })" @mousedown.stop.prevent @click.stop>{{ item.q }}</a>
  </span>
</template>

<script setup>
import { useT } from "../i18n.js";
import { wikidataUrl } from "../wikidata.js";

defineProps({
  // The menu item: {label, q, supportingText, description}.
  item: { type: Object, required: true },
});
const t = useT();
</script>
