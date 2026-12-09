<!-- The objects of the page with checkboxes (functional design 10.4). -->
<template>
  <section ref="root" class="cc-objecten">
    <!-- Three layers, from top to bottom (wish Olaf 10-12-2026): what you see (slot "search": the search
         box and the filters, from the app; the column header already names the objects), what you tick
         (the bar right above the tick boxes), and the list itself. -->
    <header class="cc-objecten-kop">
      <slot name="search" />
    </header>
    <slot name="under-header" />
    <!-- Ticking: one box for all (half when some), Invert, and how many are ticked. -->
    <div v-if="objects.length > 1" class="cc-objecten-vinkregel">
      <cdx-checkbox
        :model-value="tickable.length > 0 && tickedCount === tickable.length"
        :indeterminate="tickedCount > 0 && tickedCount < tickable.length"
        inline
        v-tooltip="tickedCount === tickable.length ? t('objects.tick_none_help') : t('objects.tick_all_help')"
        @update:model-value="(on) => emit('select', on ? tickable.map((o) => o.id) : [])"
      >{{ t("objects.tick_all_n", { n: tickable.length }) }}</cdx-checkbox>
      <button type="button" class="cc-link" v-tooltip="t('objects.tick_invert_help')" @click="emit('select', tickable.filter((o) => o.status !== 'geselecteerd').map((o) => o.id))">{{ t("objects.tick_invert") }}</button>
      <span class="cc-objecten-aangevinkt">{{ t("objects.ticked_n", { n: tickedCount }) }}</span>
    </div>
    <p v-if="!objects.length" class="cc-leeg">{{ emptyText || t("objects.empty") }}</p>
    <ul ref="list" :class="{ 'cc-vaste-hoogte': listHeight }" :style="listHeight ? { height: `${listHeight}px` } : null">
      <!-- A message about an object that is gone and was first in the list (wish Olaf 1-12-2026). -->
      <li v-for="note in notesAt(null)" :key="`m${note.id}`" class="cc-object-melding"><notice-list :notices="[note]" @dismiss="emit('dismiss', $event)" /></li>
      <template v-for="obj in sorted" :key="obj.id">
      <li
        :data-id="obj.id"
        :class="[`cc-object-${obj.status}`, `cc-bron-${obj.bron}`, { focus: obj.id === focused, hover: obj.id === hovered, 'cc-nieuw': newIds.includes(obj.id), 'cc-uitkomst': resultIds.includes(obj.id) }]"
        @mouseenter="emit('hover', obj.id, true)"
        @mouseleave="emit('hover', obj.id, false)"
      >
        <button type="button" class="cc-object-duim" :aria-label="t('objects.open')" v-tooltip="t('objects.open')" @click="emit('open', obj.id)">
          <img :src="thumbnail(obj)" alt="" loading="lazy" />
        </button>
        <cdx-checkbox
          class="cc-object-vinkje"
          :model-value="obj.status === 'geselecteerd'"
          :disabled="obj.status === 'uitgesloten'"
          @update:model-value="emit('toggle', obj.id)"
        >
          <!-- Double-click (or the pencil) to rename it, like a layer in Photoshop. -->
          <template v-if="editingId === obj.id">
          <input
            ref="nameInput"
            v-model="draft"
            class="cc-object-naam-veld" :maxlength="LIMITS.short"
            :aria-label="t('objects.rename')"
            :placeholder="autoName(obj)"
            @click.stop.prevent
            @keydown.enter.prevent="saveName(obj)"
            @keydown.esc.prevent="editingId = null"
            @blur="saveName(obj)"
          /><char-count :text="draft" :max="LIMITS.short" />
          </template>
          <template v-else>
            <!-- A dot in the colour of the masks of its kind (wish Olaf). -->
            <span
              v-if="classColor(classColors, obj)"
              class="cc-klasse-stip"
              :style="{ background: classColor(classColors, obj) }"
              v-tooltip="t('objects.kind_dot', { kind: classKey(obj) })"
            ></span>
            <span class="cc-object-naam" v-tooltip="t('objects.rename_help')" @click.prevent="emit('focus', obj.id)" @dblclick.prevent.stop="startRename(obj)">{{ listName(obj) }}</span>
          </template>
          <template #description>
            {{ sourceLabel(obj, t) }}<template v-if="obj.score != null"> · {{ Math.round(obj.score * 100) }}%</template>
            <!-- No shape yet (a drawn rectangle, a region from Commons, a shape removed): no transparent PNG,
                 so you see which ones still need "Transparante PNG maken met AI" (wish Olaf 10-12-2026). -->
            <template v-if="hasNoPng(obj)"> · <span class="cc-geen-png-label" v-tooltip="t('objects.no_png_help', { price: priceLabel(config.sam_usd, config.betaald, config.taal, t) })">{{ t("objects.no_png") }}</span></template>
            <!-- Described: "Describe selected objects" skips it, so show it in the row. -->
            <template v-if="obj.beschrijving"> · <span class="cc-beschreven-label" v-tooltip="t('objects.described_help')">{{ t("objects.described") }}</span></template>
            <!-- Not described yet, neither by the AI nor with a caption of your own (wish Olaf). -->
            <template v-else-if="isUndescribed(obj)"> · <span class="cc-onbeschreven-label" v-tooltip="t('objects.not_described_help')">{{ t("objects.not_described") }}</span></template>
            <template v-if="obj.opgeslagen"> · <saved-label :object="obj" /></template>
            <template v-if="obj.al_uitgesneden"> · {{ t("objects.already_extracted") }}</template>
            <span v-if="obj.bijschrift?.tekst && name(obj) !== obj.bijschrift.tekst" class="cc-object-bijschrift" v-tooltip="obj.bijschrift.tekst">“{{ obj.bijschrift.tekst }}”</span>
            <template v-if="obj.status === 'uitgesloten'"> · {{ t("status.uitgesloten") }}</template>
            <template v-if="obj.bron === 'groep'"> · <button type="button" class="cc-link" @click.prevent.stop="emit('ungroup', obj.id)">{{ t("objects.ungroup") }}</button></template>
            <!-- The words it was also found with, each with a × and Undo (wish Olaf). -->
            <also-found-as :object="obj" :mid="mid" :n="n" :fold="2" undo @changed="emit('changed', $event)" @error="emit('error', $event)" />
          </template>
        </cdx-checkbox>
        <span class="cc-object-knoppen">
          <cdx-button action="progressive" weight="quiet" size="small" :aria-label="`${t('objects.rename')}: ${listName(obj)}`" v-tooltip="t('objects.rename_help')" @click="startRename(obj)">
            <cdx-icon :icon="cdxIconEdit" />
          </cdx-button>
          <cdx-button action="progressive" weight="quiet" size="small" :aria-label="`${t('objects.open')}: ${listName(obj)}`" v-tooltip="t('objects.open')" @click="emit('open', obj.id)">
            <cdx-icon :icon="cdxIconEye" />
          </cdx-button>
          <cdx-button weight="quiet" size="small" action="destructive" :aria-label="`${t('objects.trash')}: ${listName(obj)}`" v-tooltip="t('objects.trash')" @click="emit('trash', obj.id)">
            <cdx-icon :icon="cdxIconTrash" />
          </cdx-button>
        </span>
      </li>
      <!-- The outcome of an action on this object (renaming), or on one that stood here and is
           gone now (e.g. put in the trash in another tab): in the list, not above it (wish Olaf 1-12-2026). -->
      <li v-for="note in notesAt(obj.id)" :key="`m${note.id}`" class="cc-object-melding"><notice-list :notices="[note]" @dismiss="emit('dismiss', $event)" /></li>
      </template>
      <!-- Where it stood is not known: at the bottom of the list. -->
      <li v-for="note in notesAt(undefined)" :key="`m${note.id}`" class="cc-object-melding"><notice-list :notices="[note]" @dismiss="emit('dismiss', $event)" /></li>
    </ul>
    <!-- The grey line under the list: drag it up or down to make the list shorter or longer
         (wish Olaf, 12-11-2026); arrow keys too, a double-click gives the list its own height back. -->
    <div
      v-if="objects.length"
      class="cc-rij-splitter"
      role="separator"
      tabindex="0"
      aria-orientation="horizontal"
      :aria-label="t('objects.resize_list')"
      v-tooltip="t('objects.resize_list')"
      @pointerdown="startResize"
      @keydown="resizeKey"
      @dblclick="resetHeight"
    ></div>
  </section>
</template>

<script setup>
import CharCount from "./CharCount.vue";
import { useDebounce } from "../timing.js";
import { LIMITS } from "../limits.js";
import { computed, inject, nextTick, ref, watch } from "vue";
import { CdxButton, CdxCheckbox, CdxIcon } from "@wikimedia/codex";
import { cdxIconEdit, cdxIconEye, cdxIconTrash } from "@wikimedia/codex-icons";
import { objectPath } from "../api.js";
import { priceLabel, useT } from "../i18n.js";
import SavedLabel from "./SavedLabel.vue";
import AlsoFoundAs from "./AlsoFoundAs.vue";
import NoticeList from "./NoticeList.vue";
import { hasNoPng, isUndescribed, numberedNames, objectName, sourceLabel } from "../state.js";
import { classColor, classKey } from "../class-colors.js";
import { readStored, removeStored, writeStored } from "../storage.js";

const props = defineProps({
  // Shown instead of "No objects yet" when a search in the list finds nothing.
  emptyText: { type: String, default: "" },
  objects: { type: Array, required: true },
  // {kind: colour}: a dot in the colour of the masks of that kind (class-colors.js).
  classColors: { type: Object, default: () => ({}) },
  focused: { type: String, default: null },
  hovered: { type: String, default: null },
  // Objects from the latest search: their frame is orange, so is their outline here.
  newIds: { type: Array, default: () => [] },
  // Objects the latest search message is about (found, or where a hit went): a green outline.
  resultIds: { type: Array, default: () => [] },
  // Messages about one object ({id, at, …}): shown under that object, or where it stood.
  notices: { type: Array, default: () => [] },
  mid: { type: String, required: true },
  n: { type: Number, required: true },
});
const emit = defineEmits(["toggle", "select", "focus", "open", "hover", "trash", "ungroup", "rename", "changed", "error", "dismiss"]);

// Renaming in the list: Enter or leaving the field saves, Esc cancels; empty goes back
// to the automatic name (which shows in grey while typing).
const editingId = ref(null);
const draft = ref("");
const nameInput = ref(null);
function autoName(obj) {
  return objectName({ ...obj, naam: null }, language, t);
}
async function startRename(obj) {
  editingId.value = obj.id;
  // Start from the name as the list shows it, so you can edit it (wish Olaf); selected, so typing replaces it.
  draft.value = listName(obj);
  await nextTick();
  const input = Array.isArray(nameInput.value) ? nameInput.value[0] : nameInput.value;
  input?.focus();
  input?.select();
}
function saveName(obj) {
  if (editingId.value !== obj.id) return;
  editingId.value = null;
  const name = draft.value.trim();
  if (!obj.naam && name === listName(obj)) return; // unchanged automatic name: nothing to store
  if (name !== (obj.naam || "")) emit("rename", obj.id, name);
}
const t = useT();
const language = inject("language", "nl");
const config = inject("config", {});
// What the bar above the list ticks: every object here but the excluded ones.
const tickable = computed(() => props.objects.filter((o) => o.status !== "uitgesloten"));
const tickedCount = computed(() => tickable.value.filter((o) => o.status === "geselecteerd").length);

// The mouse on an object in the image: its row scrolls into view in the list, if it
// is out of view. Only the list's own column scrolls (never the page), after a short
// pause, so moving the mouse across the image does not make the list jump.
const root = ref(null);
const scrollLater = useDebounce(150);
function scrollContainer(element) {
  for (let node = element?.parentElement; node; node = node.parentElement) {
    const overflow = getComputedStyle(node).overflowY;
    if ((overflow === "auto" || overflow === "scroll") && node.scrollHeight > node.clientHeight) return node;
  }
  return null;
}
function revealRow(id) {
  const row = root.value?.querySelector(`li[data-id="${CSS.escape(id)}"]`);
  const box = scrollContainer(row);
  if (!row || !box) return;
  const rowRect = row.getBoundingClientRect();
  const boxRect = box.getBoundingClientRect();
  const margin = 8;
  let delta = 0;
  if (rowRect.top < boxRect.top + margin) delta = rowRect.top - boxRect.top - margin;
  else if (rowRect.bottom > boxRect.bottom - margin) delta = rowRect.bottom - boxRect.bottom + margin;
  if (!delta) return;
  animateScroll(box, box.scrollTop + delta);
}

// A short glide of our own (native smooth scrolling is not reliable everywhere);
// it always ends at the target, also when the browser does not animate.
function animateScroll(box, target) {
  const start = box.scrollTop;
  if (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches || !window.requestAnimationFrame) {
    box.scrollTop = target;
    return;
  }
  const duration = 200;
  const began = performance.now();
  const step = (now) => {
    const k = Math.min(1, (now - began) / duration);
    box.scrollTop = start + (target - start) * (1 - (1 - k) ** 3);
    if (k < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
  setTimeout(() => (box.scrollTop = target), duration + 50);
}
watch(
  () => props.hovered,
  (id) => {
    scrollLater.cancel();
    if (id) scrollLater(() => props.hovered === id && revealRow(id));
  }
);

// The height of the list, set by dragging the line under it; remembered in this browser.
// Without one the list takes the room the column has (and scrolls inside it).
const HEIGHT_KEY = "cc-hoogte-objecten";
const MIN_HEIGHT = 80;
const list = ref(null);
const listHeight = ref(Number(readStored(HEIGHT_KEY)) || 0);
function setHeight(value) {
  listHeight.value = Math.round(Math.max(MIN_HEIGHT, value));
  writeStored(HEIGHT_KEY, String(listHeight.value));
}
function startResize(event) {
  const el = event.currentTarget;
  const startY = event.clientY;
  const startHeight = list.value.getBoundingClientRect().height;
  el.setPointerCapture(event.pointerId);
  el.classList.add("actief");
  const move = (e) => setHeight(startHeight + e.clientY - startY);
  const stop = () => {
    el.classList.remove("actief");
    el.removeEventListener("pointermove", move);
    el.removeEventListener("pointerup", stop);
    el.removeEventListener("pointercancel", stop);
  };
  el.addEventListener("pointermove", move);
  el.addEventListener("pointerup", stop);
  el.addEventListener("pointercancel", stop);
  event.preventDefault();
}
function resizeKey(event) {
  const step = event.shiftKey ? 64 : 16;
  const now = list.value.getBoundingClientRect().height;
  if (event.key === "ArrowUp") setHeight(now - step);
  else if (event.key === "ArrowDown") setHeight(now + step);
  else return;
  event.preventDefault();
}
function resetHeight() {
  listHeight.value = 0;
  removeStored(HEIGHT_KEY);
}
const name = (obj) => objectName(obj, language, t);
// A small cut-out; the box in the URL makes a changed object load anew.
const thumbnail = (obj) => `${objectPath(props.mid, props.n, obj.id)}/uitsnede.jpg?w=96&v=${obj.box.x}-${obj.box.y}-${obj.box.w}-${obj.box.h}`;
// Alphabetically by name; the same name in reading order (top to bottom, left to right).
const sorted = computed(() =>
  [...props.objects].sort((a, b) => name(a).localeCompare(name(b), language, { sensitivity: "base" }) || a.box.y - b.box.y || a.box.x - b.box.x)
);
// Names that occur more than once get a number ("house 1", "house 2"), the same
// as the names in the image (numberedNames); the magnifier and Commons keep the name.
const numbered = computed(() => numberedNames(props.objects, language, t));
const listName = (obj) => numbered.value[obj.id] || name(obj);

// Where a message about an object goes (wish Olaf 1-12-2026): under that object; when it is gone
// from the list, under the object that stood just above it (null: it was the first); when that is
// not known either, at the bottom (undefined). The list remembers, for each object that left it,
// which one stood above it.
const stoodAfter = new Map();
watch(sorted, (now, before) => {
  if (!before) return;
  const present = new Set(now.map((o) => o.id));
  before.forEach((obj, i) => {
    if (present.has(obj.id)) return;
    const above = before.slice(0, i).reverse().find((o) => present.has(o.id));
    stoodAfter.set(obj.id, above ? above.id : null);
  });
});
function anchorOf(note) {
  if (sorted.value.some((o) => o.id === note.at)) return note.at;
  return stoodAfter.has(note.at) ? stoodAfter.get(note.at) : undefined;
}
const notesAt = (anchor) => props.notices.filter((note) => anchorOf(note) === anchor);
// A new message scrolls into view in the list (it may be far down).
watch(
  () => props.notices.map((n) => n.id).join(),
  async () => {
    await nextTick();
    root.value?.querySelector(".cc-object-melding:last-of-type")?.scrollIntoView({ block: "nearest" });
  }
);
// A new search message: the first object it is about (in list order) scrolls into view,
// once the list shows it (wish Olaf).
watch(
  () => props.resultIds,
  async (ids) => {
    if (!ids?.length) return;
    await nextTick();
    const first = sorted.value.find((obj) => ids.includes(obj.id));
    if (first) revealRow(first.id);
  }
);
</script>
