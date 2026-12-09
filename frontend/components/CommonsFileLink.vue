<!--
  THE name of a Commons file in the app (wish Olaf 9-12-2026): a link to its page on Commons, opening in a
  new tab, with the external-link icon after it. One look everywhere: the file header, the magnifier,
  the windows about a file, the large view of an image, the objects page and the upload menu.
  `url` is the address of the page (file.url from the server); without it the address is made from
  `title` ("File:…"). `text` is what is shown (e.g. the name without "File:"), else the title.
-->
<template>
  <span class="cc-commons-bestand">
    <a :href="href" target="_blank" rel="noopener">{{ text || title }}</a>
    <cdx-icon :icon="cdxIconLinkExternal" :size="size" class="cc-commons-bestand-icoon" />
  </span>
</template>

<script setup>
import { computed } from "vue";
import { CdxIcon } from "@wikimedia/codex";
import { cdxIconLinkExternal } from "@wikimedia/codex-icons";
import { commonsFileUrl } from "../state.js";

const props = defineProps({
  title: { type: String, required: true },
  url: { type: String, default: "" },
  text: { type: String, default: "" },
  // The icon follows the text size: "small" in a large heading, else "x-small".
  size: { type: String, default: "x-small" },
});
const href = computed(() => props.url || commonsFileUrl(props.title.startsWith("File:") ? props.title : `File:${props.title}`));
</script>
