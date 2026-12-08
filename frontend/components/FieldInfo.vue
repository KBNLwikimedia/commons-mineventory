<!--
  The (i) with a longer explanation in a window, from translation keys only: behind the label of a
  field (the AI steering) or at the end of the short explanation in view (rule for help texts, wish
  Olaf 8-12-2026, docs/hulpteksten.md). `topic` is the start of its translation keys: <topic>.title,
  optionally <topic>.label (else "Uitleg over <title>"), and the paragraphs <topic>.p1, <topic>.p2, …
  (as many as there are); a paragraph of lines starting with "- " is a list (InfoDialog.vue).
  `values` fill {placeholders}.
-->
<template>
  <info-dialog :title="t(`${topic}.title`, values)" :label="label" :paragraphs="paragraphs" />
</template>

<script setup>
import { computed } from "vue";
import { useT } from "../i18n.js";
import InfoDialog from "./InfoDialog.vue";

const props = defineProps({
  // "effort_info", "hint_info": which explanation.
  topic: { type: String, required: true },
  values: { type: Object, default: () => ({}) },
});
const t = useT();
const paragraphs = computed(() => {
  const found = [];
  for (let i = 1; i < 20; i += 1) {
    const key = `${props.topic}.p${i}`;
    const text = t(key, props.values);
    if (!text || text === key) break;
    found.push(text);
  }
  return found;
});
// Without its own <topic>.label, InfoDialog says "Uitleg over <title>".
const label = computed(() => {
  const text = t(`${props.topic}.label`, props.values);
  return text === `${props.topic}.label` ? "" : text;
});
</script>
