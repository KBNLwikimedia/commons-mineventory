<!--
  What an earlier version held, the same in every list of versions under a text of a cut-out (wish
  Olaf 6-12-2026: kind, subject and description alike): the value in plain text, a second language in
  italics under it, and under that one small grey line with who made it and when it was replaced
  (`meta`; inside a VersionEntry, which has its own line, leave it out). Long texts are cut off after
  two lines until the VersionEntry is unfolded (cc-geschiedenis-beschrijving).
-->
<template>
  <div class="cc-versie-waarde">
    <span class="cc-geschiedenis-beschrijving">{{ text }}</span>
    <i v-if="second" class="cc-geschiedenis-beschrijving">{{ second }}</i>
  </div>
  <span v-if="meta" class="cc-klein cc-geschiedenis-meta">{{ meta }}</span>
</template>

<script setup>
defineProps({
  text: { type: String, default: "" },
  second: { type: String, default: "" },
  meta: { type: String, default: "" },
});
</script>
