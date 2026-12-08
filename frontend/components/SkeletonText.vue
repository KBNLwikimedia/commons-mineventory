<!--
  Grey pulsing lines where text is still coming (a concept, data from Commons): the shape of what
  comes, not a sentence about it (wish Olaf 8-12-2026). `lines` lines of different widths; `label`
  says to a screen reader what is loading. For an image the viewer itself is the skeleton
  (cc-skelet on its stage, ZoomImage.vue/ViewerPane.vue).
-->
<template>
  <div class="cc-skelet-tekst" role="status" :aria-label="label">
    <div v-for="n in lines" :key="n" class="cc-skelet cc-skelet-regel" :style="{ width: WIDTHS[(n - 1) % WIDTHS.length] }"></div>
  </div>
</template>

<script setup>
defineProps({
  lines: { type: Number, default: 3 },
  label: { type: String, required: true },
});
// Uneven, as text is: a full line, a shorter one, …
const WIDTHS = ["90%", "75%", "85%", "60%", "80%", "45%"];
</script>
