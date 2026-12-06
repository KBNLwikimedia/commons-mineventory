<!--
  A small hand right after a text that was changed (or chosen) by hand, as its status (wish Olaf
  6-12-2026): hovering or focusing it says what, e.g. "Met de hand aangepast: onderwerp" (Codex
  tooltip). Going back to the text of the AI is in the earlier versions under the text, where the AI
  text always stays. Used for the kind, subject and description of a cut-out (Magnifier.vue) and the
  texts of the whole image (PageDescription.vue).
-->
<template>
  <span v-tooltip="label" class="cc-hand-aangepast" tabindex="0" role="img" :aria-label="label">
    <cdx-icon :icon="cdxIconHand" size="small" />
  </span>
</template>

<script setup>
import { computed } from "vue";
import { CdxIcon } from "@wikimedia/codex";
import { cdxIconHand } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";

const props = defineProps({
  // Which text, in running text ("onderwerp", "beschrijving (Nederlands)").
  what: { type: String, required: true },
  // The words before it: "describe.edited_what" (changed by hand) or "describe.chosen_what" (chosen).
  words: { type: String, default: "describe.edited_what" },
});
const t = useT();
const label = computed(() => t(props.words, { what: props.what }));
</script>
