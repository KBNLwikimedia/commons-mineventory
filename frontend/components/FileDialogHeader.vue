<!--
  The header of a window about one Commons file: a title with under it the file name, or (without
  `title`) the file name itself as the title, as in the large view of an image. The name is always
  CommonsFileLink.vue: a link to the file on Commons with the external-link icon (wish Olaf 9-12-2026).
  Use it in the #header slot of a CdxDialog that keeps use-close-button (else Codex hides the close
  button on wide screens; the magnifier does the same); `close` closes it.
-->
<template>
  <div class="cdx-dialog__header__title-group cc-bestandskop">
    <template v-if="title">
      <h2 class="cdx-dialog__header__title">{{ title }}</h2>
      <p class="cdx-dialog__header__subtitle"><commons-file-link :title="file.titel" :url="file.url" /></p>
    </template>
    <h2 v-else class="cdx-dialog__header__title"><commons-file-link :title="file.titel" :url="file.url" size="small" /></h2>
  </div>
  <cdx-button class="cdx-dialog__header__close-button" weight="quiet" type="button" :aria-label="t('actions.close')" @click="emit('close')">
    <cdx-icon :icon="cdxIconClose" />
  </cdx-button>
</template>

<script setup>
import { CdxButton, CdxIcon } from "@wikimedia/codex";
import { cdxIconClose } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";
import CommonsFileLink from "./CommonsFileLink.vue";

defineProps({
  title: { type: String, default: "" },
  // {titel, url}: the file on Commons.
  file: { type: Object, required: true },
});
const emit = defineEmits(["close"]);
const t = useT();
</script>
