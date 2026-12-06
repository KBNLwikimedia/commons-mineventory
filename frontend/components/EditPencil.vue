<!-- The small pencil after a text: edit that text in place (as in the magnifier). Its tooltip is the Codex
     tooltip, like the hand after a text changed by hand (wish Olaf 6-12-2026), not the browser's title. -->
<template>
  <cdx-button
    class="cc-veld-potlood"
    weight="quiet"
    action="progressive"
    size="small"
    :disabled="disabled"
    :aria-label="`${t('lightbox.edit')}: ${label}`"
    v-tooltip="`${t('lightbox.edit')}: ${label}`"
    @click="emit('click')"
  >
    <cdx-icon :icon="cdxIconEdit" size="small" />
  </cdx-button>
</template>

<script setup>
import { CdxButton, CdxIcon } from "@wikimedia/codex";
import { cdxIconEdit } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";

defineProps({
  label: { type: String, required: true },
  disabled: { type: Boolean, default: false },
});
const emit = defineEmits(["click"]);
const t = useT();
</script>
