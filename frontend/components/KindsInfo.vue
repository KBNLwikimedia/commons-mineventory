<!--
  The kinds of image the AI chooses from when it describes a cut-out, in an (i) window (wish Olaf
  4/5-12-2026): every kind in the interface language with its Wikidata item, in two columns; the
  kinds users added (kinds.js, cutter/soorten.py) with a button to remove them (with Undo), and a
  field to add a Wikidata item as a kind. Then what the kind is used for and where the list comes
  from. Used for "list of kinds" under "Laten beschrijven" and beside the kind of a description.
-->
<template>
  <info-dialog ref="dialog" wide :no-icon="!!text" :title="t('kinds.title')" :label="t('kinds.label')" :text="text" :paragraphs="[t('kinds.intro', { n: list.length })]" @opened="refreshKinds">
    <!-- Adding an own kind first, in a box of its own; then the list, to see whether it is already
         there (wish Olaf 6-12-2026). A hit that is already a kind is marked and cannot be added. -->
    <section class="cc-soorten-blok cc-soort-toevoegen" :aria-label="t('kinds.add_title')">
      <h3>{{ t("kinds.add_title") }}</h3>
      <p class="cc-uitleg">{{ t("kinds.add_help", { n: kinds.eigen.length, max: kinds.max_eigen }) }}</p>
      <wikidata-lookup :label="t('kinds.add_label')" :placeholder="t('kinds.add_placeholder')" :disabled="busy || kinds.eigen.length >= kinds.max_eigen" :known="knownKind" @select="add" />
      <undo-message :note="note" />
    </section>
    <!-- The list in a box of its own too, apart from the explanation below it (wish Olaf 6-12-2026). -->
    <section class="cc-soorten-blok" :aria-label="t('kinds.title')">
      <h3>{{ t("kinds.list_title", { fixed: list.length - ownCount, own: ownCount }) }}</h3>
      <!-- A filter: all kinds, the fixed list or the own ones (wish Olaf 6-12-2026). -->
      <cdx-toggle-button-group v-model="shown" class="cc-soorten-filter" :buttons="filterButtons" :aria-label="t('kinds.filter_label')" />
      <p v-if="!shownList.length" class="cc-uitleg">{{ t("kinds.own_none") }}</p>
      <ul v-else class="cc-info-lijst cc-soorten-lijst">
        <li v-for="kind in shownList" :key="kind.soort">
          {{ kind.name }}<template v-if="kind.q">{{ " · " }}<qid-link :q="kind.q" /></template>
          <template v-if="kind.description.text">
            {{ " " }}<span class="cc-soort-omschrijving" :lang="kind.description.lang || undefined">{{ kind.description.text }}</span><language-mark :lang="kind.description.lang" />
          </template>
          <template v-if="kind.own">
            {{ " " }}<span class="cc-soort-eigen">{{ t("kinds.own_mark") }}</span>
            <cdx-button action="destructive" weight="quiet" size="small" class="cc-soort-weg" :disabled="busy" :aria-label="t('kinds.remove', { name: kind.name })" v-tooltip="t('kinds.remove', { name: kind.name })" @click="remove(kind)">
              <cdx-icon :icon="cdxIconTrash" size="small" />
            </cdx-button>
          </template>
        </li>
      </ul>
    </section>
    <p class="cc-uitleg"><em-text :text="t('kinds.use')" /></p>
    <p class="cc-uitleg">
      <linked-text :text="t('kinds.origin')" :links="{ kb: { href: KB_CATEGORY, label: t('kinds.origin_kb') } }" />
    </p>
  </info-dialog>
</template>

<script setup>
import LinkedText from "./LinkedText.vue";
import { computed, inject, ref } from "vue";
import { CdxButton, CdxIcon, CdxToggleButtonGroup } from "@wikimedia/codex";
import { cdxIconTrash } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";
import { errorText, withBusy } from "../api.js";
import { useUndoMessage } from "../undo.js";
import { addKind, isKind, kindDescription, refreshKinds, removeKind, restoreKinds, sortedKinds, useKinds } from "../kinds.js";
import InfoDialog from "./InfoDialog.vue";
import QidLink from "./QidLink.vue";
import LanguageMark from "./LanguageMark.vue";
import EmText from "./EmText.vue";
import UndoMessage from "./UndoMessage.vue";
import WikidataLookup from "./WikidataLookup.vue";

defineProps({
  // Visible text beside the (i); without it, the (i) alone.
  text: { type: String, default: "" },
});
const KB_CATEGORY = "https://commons.wikimedia.org/wiki/Category:Media_contributed_by_Koninklijke_Bibliotheek";
const t = useT();
const language = inject("language", "nl");
const kinds = useKinds(inject("config"));
const list = computed(() => sortedKinds(t, language).map((kind) => ({ ...kind, description: kindDescription(kind.q, language) })));
// Which kinds the list shows: "alle", "vast" or "eigen".
const shown = ref("alle");
const shownList = computed(() => list.value.filter((kind) => shown.value === "alle" || (shown.value === "eigen") === kind.own));
const ownCount = computed(() => list.value.filter((kind) => kind.own).length);
// A Wikidata hit that is already a kind: "already in the list" (wish Olaf 6-12-2026).
const knownKind = (q) => (isKind(q) ? t("kinds.in_list") : "");
const filterButtons = computed(() => {
  const own = ownCount.value;
  return [
    { value: "alle", label: t("kinds.filter_all", { n: list.value.length }) },
    { value: "vast", label: t("kinds.filter_fixed", { n: list.value.length - own }) },
    { value: "eigen", label: t("kinds.filter_own", { n: own }) },
  ];
});
const note = useUndoMessage(t);
const busy = ref(false);
// The window opened from elsewhere, e.g. the link "soortenlijst" in the question before describing.
const dialog = ref(null);
defineExpose({ show: () => dialog.value?.show() });

async function add(hit) {
  await withBusy(busy, async () => {
    await addKind(hit.q);
    note.show("success", t("kinds.added", { name: hit.label, q: hit.q }), async () => removeKind(hit.q));
  }, (e) => {
    note.show("error", errorText(t, e));
  });
}
async function remove(kind) {
  await withBusy(busy, async () => {
    await removeKind(kind.soort);
    note.show("warning", t("kinds.removed", { name: kind.name }), restoreKinds);
  }, (e) => {
    note.show("error", errorText(t, e));
  });
}
</script>
