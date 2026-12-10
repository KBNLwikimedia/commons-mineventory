<!--
  Ticking a set of tick boxes at once (objects, terms, proposals, the legend), everywhere the same
  (wish Olaf 10-12-2026): one box for all, half filled (a minus) when some are ticked, then Invert and,
  with `showChecked`, how many are ticked. Clicking the box ticks all, or none when all are ticked.
  The parent does the ticking: it gets "all", "none" or "invert", and tells how many boxes there are
  (`count`) and how many are ticked (`checked`). The root element (`tag`) carries the class of each
  place, for its CSS. For one tick box it is not there: it would do nothing the box does not do
  itself (wish Olaf 8-12-2026).
-->
<template>
  <component :is="tag" v-if="count === null || count > 1" class="cc-vinkregel">
    <cdx-checkbox
      :model-value="allTicked"
      :indeterminate="someTicked"
      :disabled="disabled"
      :class="boxClass"
      inline
      v-tooltip="allTicked ? titles.none || t('tick.none_help') : titles.all || t('tick.all_help')"
      @update:model-value="(on) => emit(on ? 'all' : 'none')"
    >{{ count === null ? t("tick.all") : t("tick.all_n", { n: count }) }}</cdx-checkbox>
    <button type="button" class="cc-link" :disabled="disabled" v-tooltip="titles.invert || t('tick.invert_help')" @click="emit('invert')">{{ t("tick.invert") }}</button>
    <span v-if="showChecked && checked !== null" class="cc-vinkregel-telling">{{ t("tick.checked_n", { n: checked }) }}</span>
  </component>
</template>

<script setup>
import { computed } from "vue";
import { CdxCheckbox } from "@wikimedia/codex";
import { useT } from "../i18n.js";

const props = defineProps({
  tag: { type: String, default: "div" },
  // How many tick boxes (null: not given; then always shown) and how many of them are ticked.
  count: { type: Number, default: null },
  checked: { type: Number, default: null },
  // Tooltips ({all, none, invert}) when the place says more than the general ones.
  titles: { type: Object, default: () => ({}) },
  // Off while busy.
  disabled: { type: Boolean, default: false },
  // "3 ticked" on the right.
  showChecked: { type: Boolean, default: false },
  // A class on the box, e.g. the small boxes of the legend (cc-soort-vinkje).
  boxClass: { type: String, default: "" },
});
const emit = defineEmits(["all", "none", "invert"]);
const t = useT();
const allTicked = computed(() => props.checked !== null && props.count !== null && props.count > 0 && props.checked >= props.count);
const someTicked = computed(() => props.checked !== null && props.checked > 0 && !allTicked.value);
</script>
