<!--
  How many characters a field has of its maximum ("92/100"), small and grey, once you get near
  the end (backlog 18d); at the maximum it says so. Put it right after the field.
-->
<template>
  <span v-if="length >= max * COUNT_FROM" class="cc-klein cc-teller" :class="{ 'cc-teller-vol': length >= max }" aria-live="polite">
    {{ length >= max ? t("input.full", { max }) : t("input.count", { n: length, max }) }}
  </span>
</template>

<script setup>
import { computed } from "vue";
import { useT } from "../i18n.js";
import { COUNT_FROM } from "../limits.js";

const props = defineProps({
  text: { type: String, default: "" },
  max: { type: Number, required: true },
});
const t = useT();
const length = computed(() => (props.text || "").length);
</script>
