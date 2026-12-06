<!--
  A translated text with {placeholders} that become links (textParts in confirm.js), the one way
  to show such a text (wish Olaf 6-12-2026: no copies). The rest of the text goes through EmText
  (*italic*, **bold**). A link is {href, label} and may have:
  - sameTab: opens in this tab (else a new one, with rel="noopener");
  - onClick: a click inside the app (the href stays, for a new tab or copying the address);
  - em: the label in italics; class: a class on the link.
  Slot "link" ({ link, placeholder }; not "name": a bound name would rename the slot itself): something else in place of a link, e.g. a window that opens.
-->
<template>
  <template v-for="(part, i) in textParts(text, links)" :key="i">
    <slot v-if="part.link" name="link" :link="part.link" :placeholder="part.name">
      <a
        :href="part.link.href"
        :class="part.link.class"
        :target="part.link.sameTab || part.link.onClick ? undefined : '_blank'"
        :rel="part.link.sameTab || part.link.onClick ? undefined : 'noopener'"
        @click="(event) => click(event, part.link)"
      ><em v-if="part.link.em">{{ part.link.label }}</em><template v-else>{{ part.link.label }}</template></a>
    </slot>
    <em-text v-else :text="part.text" />
  </template>
</template>

<script setup>
import { textParts } from "../confirm.js";
import EmText from "./EmText.vue";

defineProps({
  text: { type: String, default: "" },
  // {placeholder: link}; a placeholder that is not here stays as it is.
  links: { type: Object, default: () => ({}) },
});

function click(event, link) {
  if (!link.onClick) return;
  event.preventDefault();
  link.onClick(event);
}
</script>
