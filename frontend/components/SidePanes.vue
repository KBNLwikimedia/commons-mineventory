<!--
  Two images side by side in the cut-out window, the right one to fold away (wish Olaf 2-12-2026),
  like the columns of the main screen: "Inschuiven ›" at its top right, and a narrow strip with its
  name to open it again; the left one then takes the room. Folded or not is remembered in this
  browser (`storageKey`). Under each other in a narrow window. Used for the cut-out beside the whole
  image, and for the AI-completed version beside the original cut-out.
  Slots: default (left), "side" (right); "main-badge" beside the left heading (e.g. an AI mark);
  "main-head" and "side-head" under each heading, for what belongs to that image only. The heading
  blocks share one row (CSS subgrid), so the two images always start on one line.
-->
<template>
  <div class="cc-uitsnede-twee" :class="{ 'cc-met-context': side && !closed, 'cc-context-dicht': side && closed }">
    <div class="cc-uitsnede-kolom">
      <div class="cc-uitsnede-kopblok">
        <h5 v-if="side" class="cc-uitsnede-kop">{{ mainTitle }} <slot name="main-badge" /></h5>
        <slot name="main-head" />
      </div>
      <slot />
    </div>
    <column-strip v-if="side && closed" :name="sideName" side="right" @open="setClosed(false)" />
    <div v-else-if="side" class="cc-uitsnede-kolom">
      <div class="cc-uitsnede-kopblok">
      <h5 class="cc-uitsnede-kop">
        {{ sideTitle }}
        <cdx-button action="progressive" weight="quiet" size="small" class="cc-context-dicht-knop" v-tooltip="t('layout.column_close', { name: sideName })" @click="setClosed(true)">
          {{ t("magnifier.context_close") }} <cdx-icon :icon="cdxIconNext" size="small" />
        </cdx-button>
      </h5>
      <slot name="side-head" />
      </div>
      <slot name="side" />
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { CdxButton, CdxIcon } from "@wikimedia/codex";
import { cdxIconNext } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";
import { readStored, writeStored } from "../storage.js";
import ColumnStrip from "./ColumnStrip.vue";

const props = defineProps({
  // Whether there is a right-hand image at all; without it, only the left one, without a heading.
  side: { type: Boolean, default: true },
  mainTitle: { type: String, default: "" },
  sideTitle: { type: String, default: "" },
  // The short name on the strip and in the button's tooltip.
  sideName: { type: String, required: true },
  storageKey: { type: String, required: true },
});
const t = useT();
const closed = ref(readStored(props.storageKey, "") === "1");
function setClosed(value) {
  closed.value = value;
  writeStored(props.storageKey, value ? "1" : "");
}
</script>
