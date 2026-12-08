<!--
  One image to zoom and pan, as in the main viewer (the same PageViewer module, without
  objects): a toolbar with zoom out/in, the current zoom, a logarithmic slider, "Actual
  size" and "Fit"; the mouse wheel zooms and dragging pans. Used in the magnifier for the
  cut-out and the AI-completed version. The background is a checkerboard, so transparent
  parts show as transparent. An optional overlay image lies exactly over the image.
-->
<template>
  <div class="cc-zoombeeld">
    <div class="cc-viewer-balk" role="toolbar" :aria-label="t('viewer.toolbar')">
      <cdx-button action="progressive" weight="quiet" :aria-label="t('viewer.zoom_out')" @click="viewer?.zoomStep(-1)"><cdx-icon :icon="cdxIconZoomOut" /></cdx-button>
      <span class="cc-zoom" v-tooltip="t('viewer.zoom_now')">{{ Math.round(scale * 100) }}%</span>
      <cdx-button action="progressive" weight="quiet" :aria-label="t('viewer.zoom_in')" @click="viewer?.zoomStep(1)"><cdx-icon :icon="cdxIconZoomIn" /></cdx-button>
      <input
        class="cc-zoom-schuif"
        type="range"
        :min="ZOOM_MIN_LOG"
        :max="ZOOM_MAX_LOG"
        step="0.05"
        :value="Math.log2(scale)"
        :aria-label="t('viewer.zoom_slider')"
        :aria-valuetext="`${Math.round(scale * 100)}%`"
        v-tooltip="t('viewer.zoom_slider')"
        @input="viewer?.zoomTo(2 ** Number($event.target.value))"
      />
      <cdx-button action="progressive" weight="quiet" v-tooltip="t('viewer.actual_size_help')" @click="viewer?.zoomTo(1)">{{ t("viewer.actual_size") }}</cdx-button>
      <cdx-button action="progressive" weight="quiet" @click="viewer?.fit()">{{ t("viewer.fit") }}</cdx-button>
    </div>
    <!-- Until the image is there, the area where it will be is a pulsing skeleton in its own size and
         place (the viewer fits it before the pixels arrive), with `loadingText` small on top (wish Olaf
         8-12-2026). -->
    <div class="cc-zoombeeld-houder" :aria-busy="pending ? 'true' : 'false'">
      <div ref="host" class="viewer cc-zoombeeld-vlak" :aria-label="alt" role="img"></div>
      <busy-note v-if="pending && loadingText" :overlay="true" :message="loadingText" />
    </div>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref, shallowRef, watch } from "vue";
import { CdxButton, CdxIcon } from "@wikimedia/codex";
import { cdxIconZoomIn, cdxIconZoomOut } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";
import { PageViewer } from "../viewer/viewer.js";
import BusyNote from "./BusyNote.vue";

const props = defineProps({
  src: { type: String, required: true },
  // The image's own size in pixels (100% = one image pixel per screen pixel).
  width: { type: Number, required: true },
  height: { type: Number, required: true },
  alt: { type: String, default: "" },
  // Optional: an image of the same size laid exactly over it (e.g. what the AI filled in).
  overlay: { type: String, default: "" },
  // Optional: objects to outline on the image (their box in the image's own pixels), and how
  // the tooltip names them ({title, details, hint}, as in the main viewer).
  objects: { type: Array, default: () => [] },
  describe: { type: Function, default: null },
  // Optional, for a large image (the whole original): the width of `src` and a sharper version
  // loaded when zooming in, as in the main viewer.
  srcWidth: { type: Number, default: 0 },
  srcLarge: { type: String, default: "" },
  // Optional: the id of an object in `objects` to open on, zoomed in and marked with its mask,
  // instead of the whole image (wish Olaf 2-12-2026); zooming out shows it in context.
  focus: { type: String, default: "" },
  // Optional: a cross of a horizontal and a vertical line through a point of the image (its own
  // pixels), with its coordinates at the crossing, e.g. the corner of a cut-out (wish Olaf 2-12-2026).
  marker: { type: Object, default: null },
  // Shown on the skeleton while the image comes in, e.g. that a cut-out is being made.
  loadingText: { type: String, default: "" },
});
const emit = defineEmits(["load", "error"]);
const t = useT();
const host = ref(null);
const viewer = shallowRef(null);
const scale = ref(1);
const ZOOM_MIN_LOG = Math.log2(0.02); // MIN_SCALE in viewer.js
const ZOOM_MAX_LOG = Math.log2(3); // MAX_SCALE in viewer.js
let layer = null;

// The first time the image is there: open on the object, or fit; a sharper version that comes
// in later (srcLarge) keeps the zoom.
let placed = false;
// A new image is coming: the skeleton until it is there (or failed); a sharper version later does not.
const pending = ref(true);
watch(pending, (on) => viewer.value?.stage.classList.toggle("cc-skelet", on));
function load() {
  placed = false;
  pending.value = true;
  viewer.value?.stage.classList.add("cc-skelet");
  viewer.value.load({ width: Math.max(1, props.width), height: Math.max(1, props.height), src: props.src, srcWidth: props.srcWidth || props.width, srcLarge: props.srcLarge || null });
  viewer.value.setObjects(props.objects, []);
}
// The cross: two thin lines over the whole image and the label; they keep their width at every zoom
// (the viewer's --stroke and --label-size).
const SVG_NS = "http://www.w3.org/2000/svg";
let cross = null;
function setMarker() {
  cross?.remove();
  cross = null;
  const m = props.marker;
  if (!viewer.value || !m || !Number.isFinite(m.x) || !Number.isFinite(m.y)) return;
  cross = document.createElementNS(SVG_NS, "g");
  cross.setAttribute("class", "cc-kruis");
  const line = (x1, y1, x2, y2) => {
    const el = document.createElementNS(SVG_NS, "line");
    Object.entries({ x1, y1, x2, y2 }).forEach(([k, v]) => el.setAttribute(k, v));
    cross.append(el);
  };
  line(0, m.y, props.width, m.y);
  line(m.x, 0, m.x, props.height);
  if (m.label) {
    const text = document.createElementNS(SVG_NS, "text");
    text.setAttribute("x", m.x);
    text.setAttribute("y", m.y);
    text.setAttribute("dx", "0.4em");
    text.setAttribute("dy", "-0.4em");
    text.textContent = m.label;
    cross.append(text);
  }
  viewer.value.svg.append(cross);
}
function place() {
  if (!(props.focus && viewer.value.focusObject(props.focus))) viewer.value.fit();
}

function setOverlay(src) {
  if (!src) {
    layer?.remove();
    layer = null;
    return;
  }
  if (!layer) {
    layer = document.createElement("img");
    layer.className = "cc-zoombeeld-laag";
    layer.alt = "";
    layer.draggable = false;
    viewer.value.stage.append(layer);
  }
  layer.src = src;
}

onMounted(() => {
  viewer.value = new PageViewer(host.value, props.describe ? { describe: props.describe } : {});
  viewer.value.on("zoom", (s) => (scale.value = s));
  viewer.value.on("imageload", () => {
    if (!placed) place();
    placed = true;
    pending.value = false;
    emit("load");
  });
  viewer.value.on("imageerror", () => {
    pending.value = false;
    emit("error");
  });
  load();
  setOverlay(props.overlay);
  setMarker();
});

onBeforeUnmount(() => {
  viewer.value?.destroy();
  host.value?.replaceChildren();
});

watch(() => [props.src, props.width, props.height], () => viewer.value && load());
watch(() => props.overlay, (src) => viewer.value && setOverlay(src));
watch(() => props.objects, (list) => {
  viewer.value?.setObjects(list, []);
  if (props.focus) viewer.value?.focusObject(props.focus, false); // the mask stays on after a redraw
});
watch(() => [props.marker?.x, props.marker?.y, props.marker?.label, props.width, props.height], setMarker);
// Another object: open on that one.
watch(() => props.focus, () => viewer.value && placed && place());
</script>
