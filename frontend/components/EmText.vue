<!--
  A translated text with *italic* and **bold** pieces (emphasis.js), e.g. "Zoektermen voor
  *Beeldt af (P180)*". Renders inline, without a wrapper; no HTML from the text.
-->
<template>
  <template v-for="(part, i) in parts" :key="i"><strong v-if="part.bold && part.em"><em>{{ part.text }}</em></strong><strong v-else-if="part.bold">{{ part.text }}</strong><em v-else-if="part.em">{{ part.text }}</em><template v-else>{{ part.text }}</template></template>
</template>

<script setup>
import { computed } from "vue";
import { richParts } from "../emphasis.js";

const props = defineProps({ text: { type: String, default: "" } });
const parts = computed(() => richParts(props.text));
</script>
