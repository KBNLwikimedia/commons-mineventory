<!--
  The level of detail for the AI search terms (functional design 7.6): how many kinds
  of objects the AI image description suggests, from the one main subject to many small
  details. A slider with four stops; the chosen stop is shown in words under it.
-->
<template>
  <div class="cc-schuif" :class="{ 'cc-schuif-compact': compact }" v-tooltip="compact ? plainText(t(`${prefix}.help`)) : undefined">
    <!-- A name between *asterisks* in the label is italic, e.g. *Beeldt af (P180)* (wish Olaf 2-12-2026). -->
    <label class="cc-schuif-kop" :for="id"><em-text :text="t(`${prefix}.label`)" /></label>
    <input
      :id="id"
      type="range"
      min="0"
      :max="levels.length - 1"
      step="1"
      :value="index"
      :disabled="disabled"
      :aria-valuetext="t(`${prefix}.${modelValue}`)"
      @input="emit('update:modelValue', levels[Number($event.target.value)])"
    />
    <!-- Right behind the slider, e.g. the Commons-caption switch of the page description. -->
    <slot name="after" />
    <!-- The chosen stop beside the slider (wish Olaf 6-12-2026), as wide as the longest stop: all stops
         in one grid cell, only the chosen one visible, so nothing moves when the slider does. -->
    <span class="cc-schuif-waarde">
      <span v-for="level in levels" :key="level" :class="{ 'cc-schuif-waarde-verborgen': level !== modelValue }" :aria-hidden="level !== modelValue ? 'true' : undefined">{{ t(`${prefix}.${level}`) }}</span>
    </span>
    <!-- Compact (above the search terms): the explanation is the tooltip instead. -->
    <p v-if="!compact" class="cc-uitleg"><em-text :text="t(`${prefix}.help`)" /></p>
  </div>
</template>

<script setup>
import { plainText } from "../emphasis.js";
import EmText from "./EmText.vue";
import { computed } from "vue";
import { useT } from "../i18n.js";

// The same levels, in the same order, as DETAIL_LEVELS in cutter/beschrijving.py.
const DETAIL_LEVELS = ["hoofdonderwerp", "hoofdzaken", "normaal", "details"];

const props = defineProps({
  modelValue: { type: String, default: "normaal" },
  disabled: { type: Boolean, default: false },
  compact: { type: Boolean, default: false },
  // Other levels and texts: e.g. the length of the description (prefix "descdetail").
  // (A literal list: defineProps cannot use a variable of the component.)
  levels: { type: Array, default: () => ["hoofdonderwerp", "hoofdzaken", "normaal", "details"] },
  prefix: { type: String, default: "detail" },
});
const emit = defineEmits(["update:modelValue"]);
const t = useT();
const id = `cc-detail-${Math.random().toString(36).slice(2, 8)}`;
const index = computed(() => Math.max(0, props.levels.indexOf(props.modelValue)));
</script>
