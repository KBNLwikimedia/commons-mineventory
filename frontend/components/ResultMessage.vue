<!--
  The outcome of an action in the detection panel, under the button that asked for it (one
  component instead of six copies, 12-11-2026): what was found, where the other finds went
  (merged, in a group, in the trash, with "Restore from trash"), and after nothing was found
  the other ways to get the object.
-->
<template>
  <cdx-message :type="type" :allow-user-dismiss="true" :dismiss-button-label="t('actions.close')" class="cc-zoekresultaat" @user-dismissed="emit('dismiss')">
    {{ text }}
    <!-- Undo of a drawn rectangle: the new object goes to the trash (wish Olaf 13-11-2026). -->
    <span v-if="result.undo" class="cc-melding-acties"><undo-link :disabled="busy" @click="emit('undo')" /></span>
    <!-- Restore from the trash also when the message itself says the find is there (no "Also found"). -->
    <p v-if="also || result.trashIds?.length" class="cc-melding-alinea">
      {{ also }}<template v-if="result.trashIds?.length"> <undo-link :disabled="busy" @click="emit('restore-trash')">{{ t("panel.result_restore_trash") }}</undo-link></template>
    </p>
    <p v-if="result.restoreError" class="cc-melding-alinea">{{ result.restoreError }}</p>
    <ul v-if="merged.length" class="cc-melding-lijst" :aria-label="t('panel.result_merged_into')">
      <li v-for="name in merged" :key="name">{{ name }}</li>
    </ul>
    <!-- Nothing found: every other way to get the object, as links to their sections (wish Olaf 9-12-2026:
         after searching, locating, pointing and drawing alike); the way just tried is left out. -->
    <template v-if="otherWays">
      {{ t("panel.result_none_next") }}
      <ul class="cc-andere-weg">
        <li v-if="except !== 'search'"><button type="button" class="cc-link" @click="emit('try-search')">{{ t(result.prompt ? "panel.result_try_search" : "panel.result_try_search_word") }}</button></li>
        <li v-if="except !== 'point'"><button type="button" class="cc-link" @click="emit('try-point', 'point')">{{ t("panel.result_try_point") }}</button></li>
        <li v-if="except !== 'draw'"><button type="button" class="cc-link" @click="emit('try-point', 'draw')">{{ t("panel.result_try_draw") }}</button></li>
      </ul>
    </template>
  </cdx-message>
</template>

<script setup>
import UndoLink from "./UndoLink.vue";
import { CdxMessage } from "@wikimedia/codex";
import { useT } from "../i18n.js";

defineProps({
  result: { type: Object, required: true },
  type: { type: String, default: "success" },
  text: { type: String, default: "" },
  also: { type: String, default: "" },
  merged: { type: Array, default: () => [] },
  busy: { type: Boolean, default: false },
  // After nothing was found: the other ways, without the one that was just tried ("search", "point", "draw").
  otherWays: { type: Boolean, default: false },
  except: { type: String, default: "" },
});
const emit = defineEmits(["dismiss", "restore-trash", "try-search", "try-point", "undo"]);
const t = useT();
</script>
