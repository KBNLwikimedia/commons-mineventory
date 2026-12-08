<!-- The small pencil after a text: edit that text in place (as in the magnifier). Its tooltip is the Codex
     tooltip, like the hand after a text changed by hand (wish Olaf 6-12-2026), not the browser's title.
     With `open` the pencil also closes what it opened (wish Olaf 7-12-2026: no separate Annuleren):
     then it says so and tells assistive technology whether the field is open. -->
<template>
  <cdx-button
    class="cc-veld-potlood"
    weight="quiet"
    action="progressive"
    size="small"
    :disabled="disabled"
    :aria-label="text"
    :aria-expanded="open === null ? undefined : open"
    v-tooltip="text"
    @click="emit('click')"
  >
    <cdx-icon :icon="cdxIconEdit" size="small" />
  </cdx-button>
</template>

<script setup>
import { computed } from "vue";
import { CdxButton, CdxIcon } from "@wikimedia/codex";
import { cdxIconEdit } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";

const props = defineProps({
  label: { type: String, required: true },
  disabled: { type: Boolean, default: false },
  // Whether what the pencil opened is open (null: the pencil only opens).
  open: { type: Boolean, default: null },
});
const emit = defineEmits(["click"]);
const t = useT();
const text = computed(() => `${t(props.open ? "edit.close" : "lightbox.edit")}: ${props.label}`);
</script>
