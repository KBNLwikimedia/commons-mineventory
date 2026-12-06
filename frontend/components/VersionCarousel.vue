<!--
  Earlier versions (of a description) one at a time, as a carousel: Previous / Next,
  "2 of 5", and a row of small round dots below to jump to a version. The content of a
  version comes from the slot, so the same carousel serves every list of versions; its
  actions are the same everywhere: Use (emits "use") and the bin (emits "delete"), both
  with the version shown. ← and → step through the versions while it has focus.
  With a `title` it sits folded under that title (wish Olaf 6-12-2026: earlier versions take room and
  attention; open them when you want them); v-model:open opens it, e.g. right after a change.
-->
<template>
  <component :is="title ? CdxAccordion : 'div'" v-if="items.length" v-bind="title ? { modelValue: open, 'onUpdate:modelValue': (value) => (open = value) } : {}" :class="title ? 'cc-versies-uitklap' : 'cc-versies-los'">
  <template v-if="title" #title>{{ title }}</template>
  <div class="cc-versies" role="group" :aria-label="label" tabindex="0" @keydown.left.stop.prevent="go(index - 1)" @keydown.right.stop.prevent="go(index + 1)">
    <div class="cc-versies-balk">
      <cdx-button weight="quiet" size="small" :disabled="index === 0" :aria-label="t('version.previous')" v-tooltip="t('version.previous')" @click="go(index - 1)">
        <cdx-icon :icon="cdxIconPrevious" />
      </cdx-button>
      <span class="cc-versies-positie" aria-live="polite">{{ t("version.position", { i: index + 1, n: items.length }) }}</span>
      <cdx-button weight="quiet" size="small" :disabled="index >= items.length - 1" :aria-label="t('version.next')" v-tooltip="t('version.next')" @click="go(index + 1)">
        <cdx-icon :icon="cdxIconNext" />
      </cdx-button>
      <span class="cc-versies-acties">
        <cdx-button action="progressive" size="small" :disabled="disabled" @click="emit('use', current)">{{ t("describe.history_use") }}</cdx-button>
        <!-- This one version: the bin with its words, beside Use (wish Olaf 2-12-2026); for a version that always
             stays (the text of the AI, wish Olaf 6-12-2026) it is disabled, not hidden, and says why. -->
        <cdx-button action="destructive" weight="quiet" size="small" :disabled="disabled || Boolean(keptText)" v-tooltip="keptText || t('describe.history_delete')" @click="emit('delete', current)">
          <cdx-icon :icon="cdxIconTrash" size="small" /> {{ t("version.delete_one") }}
        </cdx-button>
      </span>
    </div>
    <div class="cc-versies-inhoud">
      <!-- The version of the AI, clearly so (wish Olaf 6-12-2026): a chip with the AI mark on top. -->
      <p v-if="keptText" class="cc-versie-ai">
        <cdx-info-chip :icon="cdxIconRobot">{{ t("version.ai_default") }}</cdx-info-chip>
        <span class="cc-klein cc-uitleg">{{ keptText }}</span>
      </p>
      <slot :item="current" :index="index" />
    </div>
    <div v-if="items.length > 1" class="cc-versies-stippen" role="tablist" :aria-label="label">
      <button
        v-for="(item, i) in shown"
        :key="keyOf(item, i)"
        type="button"
        role="tab"
        class="cc-versies-stip"
        :class="{ actief: i === index }"
        :aria-selected="i === index ? 'true' : 'false'"
        :aria-label="t('version.dot', { i: i + 1 })"
        v-tooltip="t('version.dot', { i: i + 1 })"
        @click="go(i)"
      ></button>
    </div>
    <!-- The whole list, apart from the version shown: under a line, below the dots (wish Olaf
         2-12-2026); only with many versions. The page asks first. -->
    <div v-if="deleteAllFrom && deletable >= deleteAllFrom" class="cc-versies-voet">
      <cdx-button action="destructive" weight="quiet" size="small" :disabled="disabled" v-tooltip="items.length > deletable ? t('version.kept_stay', { n: items.length - deletable }) : ''" @click="emit('delete-all')">
        <cdx-icon :icon="cdxIconTrash" size="small" /> {{ deleteAllLabel(t, deletable, items.length - deletable) }}
      </cdx-button>
    </div>
  </div>
  </component>
</template>

<script setup>
import { computed, ref, watch } from "vue";
import { CdxAccordion, CdxButton, CdxIcon, CdxInfoChip } from "@wikimedia/codex";
import { cdxIconNext, cdxIconPrevious, cdxIconRobot, cdxIconTrash } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";
import { deleteAllLabel } from "../confirm.js";

const props = defineProps({
  items: { type: Array, required: true },
  // The field that identifies a version (for the dots), e.g. "versie".
  itemKey: { type: String, default: "versie" },
  label: { type: String, default: "" },
  // Use and the bin disabled (e.g. while busy).
  disabled: { type: Boolean, default: false },
  // From this many versions on, a button "Delete all n" (emits "delete-all"); 0: never (wish Olaf 2-12-2026: from five).
  deleteAllFrom: { type: Number, default: 0 },
  // With a title: folded under it (closed unless v-model:open says otherwise).
  title: { type: String, default: "" },
  // A version that always stays (item → why, or ""): no bin, and "Delete all" leaves it (wish Olaf 6-12-2026).
  kept: { type: Function, default: null },
});
const open = defineModel("open", { type: Boolean, default: false });
const emit = defineEmits(["use", "delete", "delete-all"]);
const t = useT();
const index = ref(0);
// Versions that always stay (the AI's) first: the default to go back to (wish Olaf 6-12-2026).
const shown = computed(() => (props.kept ? [...props.items.filter((item) => props.kept(item)), ...props.items.filter((item) => !props.kept(item))] : props.items));
const current = computed(() => shown.value[index.value]);
const keyOf = (item, i) => (item && item[props.itemKey]) || i;
const keptText = computed(() => (current.value && props.kept?.(current.value)) || "");
const deletable = computed(() => props.items.filter((item) => !props.kept?.(item)).length);

function go(i) {
  index.value = Math.max(0, Math.min(props.items.length - 1, i));
}
// A version removed (or added): stay at the same place, within the list.
watch(
  () => props.items.length,
  () => go(index.value)
);
</script>
