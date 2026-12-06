<!--
  THE search field for Wikidata items (wish Olaf 6-12-2026: one piece of code for every Wikidata
  search in the app, with one look). A text field with a search icon; while you type
  (wikidata.js: a short pause, at least two letters, older answers ignored) the hits come in a
  list right below it: the label as a blue link, the Q-id in brackets and the description, small.
  Clicking a label emits "select" with the hit ({q, label, beschrijving}).
  - images: a small image (P18) of each item before it, with the larger view on hover (zoom/unzoom).
  - fill: after a choice the field shows the chosen label (a value being edited); without it the
    field empties itself (adding an item).
  - start: a text to search for at once when the field appears (another item for a row).
  - v-model:text: the text in the field, when the parent needs it.
  Used for an own kind of image, depicts in the cut-out window and the Commons concept, another
  item for a row, adding an item for the original, and an item value in the structured data.
-->
<template>
  <div class="cc-wikidata-zoeken">
    <cdx-text-input
      clearable
      :id="id || undefined"
      :model-value="text"
      :maxlength="LIMITS.short"
      :start-icon="cdxIconSearch"
      :placeholder="placeholder"
      :aria-label="label"
      :disabled="disabled"
      @update:model-value="typed"
      @keydown.enter.prevent
    />
    <!-- Waiting or nothing found only while there is no list, so the list does not jump. -->
    <p v-if="!hits.length && state === 'busy'" class="cc-klein cc-wikidata-staat">{{ t("describe.search_busy") }}</p>
    <p v-else-if="!hits.length && state === 'none'" class="cc-klein cc-wikidata-staat">{{ t("describe.search_none", { term: text.trim() }) }}</p>
    <ul v-if="hits.length" class="cc-origineel-treffers cc-wikidata-treffers">
      <li v-for="hit in hits" :key="hit.q">
        <img v-if="images" class="cc-item-beeld cc-item-beeld-klein" :src="itemImage(hit.q, 60)" alt="" loading="lazy" @mouseenter="emit('zoom', $event, hit.q)" @mouseleave="emit('unzoom')" @error="hideImage" />
        <button type="button" class="cc-link" :disabled="disabled" @click="choose(hit)">{{ hit.label }}</button>
        <span class="cc-klein">{{ " (" }}<qid-link :q="hit.q" />{{ hit.beschrijving ? `) ${hit.beschrijving}` : ")" }}</span>
      </li>
    </ul>
  </div>
</template>

<script setup>
import { inject, onBeforeUnmount, onMounted, ref } from "vue";
import { CdxTextInput } from "@wikimedia/codex";
import { cdxIconSearch } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";
import { LIMITS } from "../limits.js";
import { hideImage, itemImage, wikidataSearcher } from "../wikidata.js";
import QidLink from "./QidLink.vue";

const props = defineProps({
  label: { type: String, required: true },
  placeholder: { type: String, default: "" },
  disabled: { type: Boolean, default: false },
  images: { type: Boolean, default: false },
  fill: { type: Boolean, default: false },
  start: { type: String, default: "" },
  id: { type: String, default: "" },
});
const text = defineModel("text", { type: String, default: "" });
const emit = defineEmits(["select", "zoom", "unzoom"]);
const t = useT();
const language = inject("language", "nl");
const hits = ref([]);
const state = ref(""); // "busy" while waiting for an answer, "none" when it had no hits
const searcher = wikidataSearcher(language);
onBeforeUnmount(() => searcher.stop());

function search(value) {
  searcher.search(value, (found, done) => {
    if (found) hits.value = found.map((item) => item.hit);
    else if ((value || "").trim().length < 2) hits.value = [];
    state.value = !done ? ((value || "").trim().length >= 2 ? "busy" : "") : hits.value.length ? "" : "none";
  });
}
function typed(value) {
  text.value = value || "";
  search(text.value);
}
onMounted(() => {
  if (props.start) typed(props.start);
});
function choose(hit) {
  searcher.stop();
  hits.value = [];
  state.value = "";
  text.value = props.fill ? hit.label : "";
  emit("select", hit); // after the text: a parent that forgets its value on typing keeps the choice
}
</script>
