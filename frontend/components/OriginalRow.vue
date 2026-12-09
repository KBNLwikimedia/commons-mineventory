<!--
  One row of "Gegevens van deze afbeelding" (OriginalData.vue): a proposal or a search term
  without objects, as a table row with fixed columns (as step 1). Tick box, the item's image,
  its Wikidata link, the pencil for another item (opens and closes its search, free), Q-id, description
  and the bin. Slot "source" holds where the row comes from; the default slot the column
  "with location". The parent keeps which row
  searches and the larger view of an image (zoom/unzoom); the search is WikidataLookup.vue.
-->
<template>
  <!-- A table row with fixed columns, as step 1 (wish Olaf 13-11-2026): tick box, image, item
       (with where it comes from), Q-id, description, the default slot ("with location") and the bin. -->
  <li class="cc-sdc-item cc-origineel-rij">
    <div class="cc-sdc-rij cc-sdc-rij-nieuw">
      <input v-model="row.checked" type="checkbox" :aria-label="t('original.include', { item: row.label })" />
      <!-- The item's own image (P18) on Wikidata, where it has one: helps to see whether it is the right item. -->
      <span :key="row.q" class="cc-item-beeld-kader"><img class="cc-item-beeld" :src="itemImage(row.q)" :alt="t('original.item_image', { item: row.label })" v-tooltip="t('original.item_image', { item: row.label })" loading="lazy" @mouseenter="emit('zoom', $event, row.q)" @mouseleave="emit('unzoom')" @error="noImage" /><span class="cc-geen-beeld">{{ t("original.no_image") }}</span></span>
      <div class="cc-origineel-item">
        <div class="cc-sdc-itemkop">
          <a class="cc-sdc-label" :href="wikidataUrl(row.q)" target="_blank" rel="noopener">{{ row.label }}</a><language-mark :lang="row.labelTaal" />
          <!-- The pencil opens the search and, clicked again, closes it without choosing (wish Olaf
               7-12-2026), so no separate Annuleren under the field. -->
          <cdx-button v-if="changeable" action="progressive" weight="quiet" size="small" :aria-label="pencilText" :aria-expanded="searching" v-tooltip="pencilText" @click="emit(searching ? 'cancel' : 'other')">
            <cdx-icon :icon="cdxIconEdit" size="small" />
          </cdx-button>
        </div>
        <slot name="source" />
      </div>
      <span class="cc-klein cc-sdc-q"><qid-link :q="row.q" /></span>
      <!-- The language mark outside the text that is cut off with "…", so a long description in another
           language still shows it (Olaf 6-12-2026). -->
      <span class="cc-klein cc-sdc-beschrijving"><span class="cc-sdc-beschrijving-tekst">{{ row.beschrijving }}</span><language-mark :lang="row.beschrijvingTaal" /></span>
      <span v-if="$slots.default" class="cc-klein cc-sdc-locatie"><slot /></span>
      <!-- Slot "origin": where the row comes from as a column of its own, on the right (wish Olaf 10-12-2026). -->
      <span v-if="$slots.origin" class="cc-klein cc-sdc-herkomst"><slot name="origin" /></span>
      <cdx-button action="destructive" weight="quiet" size="small" :aria-label="t('original.hide_row', { item: row.label })" v-tooltip="t('original.hide_row', { item: row.label })" @click="emit('hide')">
        <cdx-icon :icon="cdxIconTrash" size="small" />
      </cdx-button>
    </div>
    <!-- Another item for this row: search Wikidata (free) and pick. -->
    <div v-if="searching" class="cc-origineel-zoek cc-sdc-objecten">
      <wikidata-lookup
        :start="row.terms?.[0] || row.label"
        :label="t('original.search_placeholder')"
        :placeholder="t('original.search_placeholder')"
        @select="(hit) => emit('choose', hit)"
      />
    </div>
  </li>
</template>

<script setup>
import { CdxButton, CdxIcon } from "@wikimedia/codex";
import { cdxIconEdit, cdxIconTrash } from "@wikimedia/codex-icons";
import { computed } from "vue";
import { useT } from "../i18n.js";
import { itemImage, wikidataUrl } from "../wikidata.js";
import LanguageMark from "./LanguageMark.vue";
import QidLink from "./QidLink.vue";
import WikidataLookup from "./WikidataLookup.vue";

const props = defineProps({
  // A merged row of OriginalData (its tick box speaks for all its members).
  row: { type: Object, required: true },
  // From the AI (a search term or suggestion). No mark per row: one AI mark in the heading of the
  // list explains them all (wish Olaf 17-11-2026); the source line says which rows.
  ai: { type: Boolean, default: false },
  // Whether the pencil (another item) is there.
  changeable: { type: Boolean, default: false },
  // The search for another item (WikidataLookup.vue) is open for this row.
  searching: { type: Boolean, default: false },
});
const emit = defineEmits(["other", "choose", "cancel", "hide", "zoom", "unzoom"]);
const t = useT();
const pencilText = computed(() => t(props.searching ? "original.other_item_close" : "original.other_item"));
// Without an image: a grey square that says so, so the rows stay aligned (wish Olaf).
const noImage = (event) => event.target.parentElement?.classList.add("cc-zonder-beeld");
</script>
