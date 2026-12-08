<!--
  A text with the places where a search text occurs highlighted (highlight.js; wish Olaf 8-12-2026:
  the search in the list of kinds shows the found words). Without a search text: the text as is.
-->
<template>
  <template v-for="(part, i) in parts" :key="i"><mark v-if="part.hit" class="cc-treffer">{{ part.text }}</mark><template v-else>{{ part.text }}</template></template>
</template>

<script setup>
import { computed } from "vue";
import { matchParts } from "../highlight.js";

const props = defineProps({
  text: { type: String, default: "" },
  search: { type: String, default: "" },
});
const parts = computed(() => matchParts(props.text, props.search));
</script>
