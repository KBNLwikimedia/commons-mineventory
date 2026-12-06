<!--
  "↶ Ongedaan maken" as a small link in a text (or "↶ " + its own words in the slot): the one look of
  every Undo that is not part of a message (wish Olaf 6-12-2026). Messages use UndoMessage.vue.
-->
<template>
  <button type="button" class="cc-link" :disabled="disabled" v-tooltip="title || undefined" @click="emit('click', $event)">↶ <slot>{{ t("magnifier.undo") }}</slot></button>
</template>

<script setup>
import { useT } from "../i18n.js";

defineProps({
  disabled: { type: Boolean, default: false },
  title: { type: String, default: "" },
});
const emit = defineEmits(["click"]);
const t = useT();
</script>
