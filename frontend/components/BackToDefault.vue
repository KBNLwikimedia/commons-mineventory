<!--
  A link that puts something back to its starting point: the proposal of the app, the prompt of the
  app, the AI text, the default settings (wish Olaf 8-12-2026: one clear sign for "back to the
  basis" everywhere). The Codex icon "history" before the words; a quiet link, as before. The same in
  every place, so one component. Tooltips (v-tooltip) and disabled go on the button itself.
-->
<template>
  <button type="button" class="cc-link cc-terug-naar-basis"><cdx-icon :icon="cdxIconHistory" size="small" /><slot /></button>
</template>

<script setup>
import { CdxIcon } from "@wikimedia/codex";
import { cdxIconHistory } from "@wikimedia/codex-icons";
</script>
