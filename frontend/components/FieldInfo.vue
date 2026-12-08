<!--
  The (i) after the name of a setting of AI steering, with a longer explanation in a window (wish Olaf
  8-12-2026): one component for every such setting, for the cut-out (Magnifier.vue) and the whole
  image (PageDescribeDialog.vue). `topic` is the start of its translation keys: <topic>.title,
  <topic>.label and the paragraphs <topic>.p1, <topic>.p2, … (as many as there are); a paragraph
  of lines starting with "- " is a list (InfoDialog.vue). `values` fill {placeholders}.
-->
<template>
  <info-dialog :title="t(`${topic}.title`)" :label="t(`${topic}.label`)" :paragraphs="paragraphs" />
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
</script>
