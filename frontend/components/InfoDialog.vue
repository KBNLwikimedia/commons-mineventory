<!--
  A small (i) button that opens a popup with an explanation: a title and a few
  paragraphs. It may sit in an accordion title, so the click does not toggle
  the accordion (as with the AI mark).
-->
<template>
  <cdx-button
    action="progressive"
    weight="quiet"
    size="small"
    class="cc-info-knop"
    :aria-label="shownLabel"
    v-tooltip="shownLabel"
    @click.stop.prevent="open = true"
  >
    <cdx-icon v-if="!(text && noIcon)" :icon="cdxIconInfo" size="small" /><template v-if="text"> {{ text }}</template>
  </cdx-button>
  <cdx-dialog
    v-model:open="open"
    :class="['cc-info-uitleg', { 'cc-info-breed': wide }]"
    :title="title"
    :use-close-button="true"
    :close-button-label="t('actions.close')"
    :default-action="{ label: t('actions.close') }"
    @default="open = false"
  >
    <!-- **text** in a paragraph is shown bold, *text* italic (EmText.vue, no HTML from the texts); lines starting
         with "- " become a bulleted list, lines with "  - " a list under the item before. -->
    <template v-for="(block, i) in blocks" :key="i">
      <p v-if="block.text">
        <em-text :text="block.text" />
      </p>
      <ul v-if="block.items.length" class="cc-info-lijst">
        <li v-for="(item, k) in block.items" :key="k">
          <em-text :text="item.text" />
          <ul v-if="item.sub.length">
            <li v-for="(sub, m) in item.sub" :key="m">
              <em-text :text="sub" />
            </li>
          </ul>
        </li>
      </ul>
    </template>
    <!-- More than text, e.g. a list with links (KindsInfo.vue), after the paragraphs. A link that jumps
         into the page closes the window first with `close` (DetectionPanel.vue). -->
    <slot :close="() => (open = false)" />
  </cdx-dialog>
</template>

<script setup>
import EmText from "./EmText.vue";
import { computed, ref, watch } from "vue";
import { CdxButton, CdxDialog, CdxIcon } from "@wikimedia/codex";
import { cdxIconInfo } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";
import { plainText } from "../emphasis.js";

const props = defineProps({
  title: { type: String, required: true },
  // The name of the (i) for screen readers and the tooltip; without one "Uitleg over <title>".
  label: { type: String, default: "" },
  paragraphs: { type: Array, default: () => [] },
  // Optional visible text beside the (i), where the symbol alone does not say what it is about.
  text: { type: String, default: "" },
  // A wider window, for a list in columns (KindsInfo.vue).
  wide: { type: Boolean, default: false },
  // Only the text, without the (i): a link in a sentence (KindsInfo.vue, wish Olaf 6-12-2026).
  noIcon: { type: Boolean, default: false },
});
const emit = defineEmits(["opened"]);
const t = useT();
const open = ref(false);
const shownLabel = computed(() => props.label || t("panel.info_label", { section: plainText(props.title) }));
// Lets the content fetch what it needs only when someone opens the window (KindsInfo.vue).
watch(open, (value) => value && emit("opened"));
// Opened from elsewhere too, e.g. a link in a question (show(), wish Olaf 6-12-2026).
defineExpose({ show: () => (open.value = true) });

// Each paragraph: its text, and the "- " lines as list items.
const blocks = computed(() =>
  (props.paragraphs || []).map((paragraph) => {
    const lines = String(paragraph).split("\n");
    const items = [];
    for (const line of lines) {
      if (line.startsWith("- ")) items.push({ text: line.slice(2), sub: [] });
      else if (line.startsWith("  - ") && items.length) items[items.length - 1].sub.push(line.slice(4)); // a sub-bullet (wish Olaf)
    }
    return { text: lines.filter((line) => !line.trimStart().startsWith("- ")).join(" ").trim(), items };
  })
);
</script>
