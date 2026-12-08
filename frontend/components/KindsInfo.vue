<!--
  The kinds of image the AI chooses from when it describes a cut-out, in an (i) window (wish Olaf
  4/5-12-2026): every kind in the interface language with its Wikidata item, in two columns; the
  kinds users added (kinds.js, cutter/soorten.py) with a button to remove them (with Undo), and a
  field to add a Wikidata item as a kind. Then what the kind is used for and where the list comes
  from. Used for "list of kinds" under "Laten beschrijven" and beside the kind of a description.
-->
<template>
  <info-dialog ref="dialog" wide :no-icon="!!text" :title="t('kinds.title')" :label="t('kinds.label')" :text="text" :paragraphs="[t('kinds.intro', { n: list.length })]" @opened="opened">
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
      <!-- A filter: all kinds, the fixed list or the own ones (wish Olaf 6-12-2026); on the right a
           small search in names, Q-ids and descriptions (wish Olaf 8-12-2026). -->
      <div class="cc-soorten-balk">
        <cdx-toggle-button-group v-model="shown" class="cc-soorten-filter" :buttons="filterButtons" :aria-label="t('kinds.filter_label')" />
        <cdx-search-input v-model="searchText" class="cc-soorten-zoek" clearable :placeholder="t('kinds.search_placeholder')" :aria-label="t('kinds.search_label')" @keydown.esc.stop="searchText = ''" :maxlength="LIMITS.short" /><char-count :text="searchText" :max="LIMITS.short" />
      </div>
      <!-- Fixing a kind for this file (wish Olaf 8-12-2026): the pin on a row; the fixed kind on top. -->
      <p v-if="mid" class="cc-uitleg"><em-text :text="fixed ? t('kinds.fixed_help_on', { name: fixedName }) : t('kinds.fixed_help')" /></p>
      <undo-message :note="pinNote" />
      <p v-if="searchText.trim() && !shownList.length" class="cc-uitleg">{{ t("kinds.search_none", { term: searchText.trim() }) }}</p>
      <p v-else-if="!shownList.length" class="cc-uitleg">{{ t("kinds.own_none") }}</p>
      <ul v-else class="cc-info-lijst cc-soorten-lijst">
        <li v-for="kind in shownList" :key="kind.soort" :class="{ 'cc-soort-vast': kind.soort === fixed }">
          <cdx-button
            v-if="mid"
            weight="quiet"
            size="small"
            class="cc-soort-pin"
            :action="kind.soort === fixed ? 'progressive' : 'default'"
            :disabled="busy"
            :aria-pressed="kind.soort === fixed"
            :aria-label="pinText(kind)"
            v-tooltip="pinText(kind)"
            @click="togglePin(kind)"
          >
            <cdx-icon :icon="cdxIconPushPin" size="small" />
          </cdx-button>
          <marked-text :text="kind.name" :search="searchText" /><template v-if="kind.q">{{ " · " }}<qid-link :q="kind.q" /></template>
          <template v-if="kind.description.text">
            {{ " " }}<span class="cc-soort-omschrijving" :lang="kind.description.lang || undefined"><marked-text :text="kind.description.text" :search="searchText" /></span><language-mark :lang="kind.description.lang" />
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
import CharCount from "./CharCount.vue";
import { LIMITS } from "../limits.js";
import LinkedText from "./LinkedText.vue";
import { computed, inject, ref } from "vue";
import { CdxButton, CdxIcon, CdxSearchInput, CdxToggleButtonGroup } from "@wikimedia/codex";
import { cdxIconPushPin, cdxIconTrash } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";
import { errorText, withBusy } from "../api.js";
import { useUndoMessage } from "../undo.js";
import { addKind, fixKind, fixedKind, kindDescription, kindHasText, kindKnownText, loadFixedKind, refreshKinds, removeKind, restoreKinds, sortedKinds, useKinds } from "../kinds.js";
import InfoDialog from "./InfoDialog.vue";
import QidLink from "./QidLink.vue";
import LanguageMark from "./LanguageMark.vue";
import MarkedText from "./MarkedText.vue";
import EmText from "./EmText.vue";
import UndoMessage from "./UndoMessage.vue";
import WikidataLookup from "./WikidataLookup.vue";

const props = defineProps({
  // Visible text beside the (i); without it, the (i) alone.
  text: { type: String, default: "" },
  // The Commons file of the cut-out (M-id): with it, a kind can be fixed for that file.
  mid: { type: String, default: "" },
});
const KB_CATEGORY = "https://commons.wikimedia.org/wiki/Category:Media_contributed_by_Koninklijke_Bibliotheek";
const t = useT();
const language = inject("language", "nl");
const kinds = useKinds(inject("config"));
const list = computed(() => sortedKinds(t, language).map((kind) => ({ ...kind, description: kindDescription(kind.q, language) })));
// Which kinds the list shows: "alle", "vast" or "eigen".
const shown = ref("alle");
// The search on the right of the filter: kinds whose name, Q-id or description has the text.
const searchText = ref("");
// The kind fixed for this file comes first (wish Olaf 8-12-2026).
const fixed = computed(() => (props.mid ? fixedKind(props.mid) : null));
const fixedName = computed(() => list.value.find((kind) => kind.soort === fixed.value)?.name || "");
const shownList = computed(() => {
  const found = list.value.filter((kind) => (shown.value === "alle" || (shown.value === "eigen") === kind.own) && kindHasText(kind, searchText.value));
  return [...found.filter((kind) => kind.soort === fixed.value), ...found.filter((kind) => kind.soort !== fixed.value)];
});
const pinText = (kind) => t(kind.soort === fixed.value ? "kinds.unfix" : "kinds.fix", { name: kind.name });
function opened() {
  refreshKinds();
  loadFixedKind(props.mid);
}
async function togglePin(kind) {
  const loosen = kind.soort === fixed.value;
  await withBusy(busy, async () => {
    const answer = await fixKind(props.mid, loosen ? null : kind.soort);
    const before = answer.eerder;
    const nameOf = (value) => list.value.find((one) => one.soort === value)?.name || value;
    if (loosen) pinNote.show("warning", t("kinds.unfixed", { name: kind.name }), async () => fixKind(props.mid, kind.soort));
    else pinNote.show("success", before ? t("kinds.fixed_instead", { name: kind.name, before: nameOf(before) }) : t("kinds.fixed", { name: kind.name }), async () => fixKind(props.mid, before));
  }, (e) => {
    pinNote.show("error", errorText(t, e));
  });
}
const ownCount = computed(() => list.value.filter((kind) => kind.own).length);
// A Wikidata hit that is already a kind: "already in the list" (wish Olaf 6-12-2026).
const knownKind = (q) => kindKnownText(q, t, language);
const filterButtons = computed(() => {
  const own = ownCount.value;
  return [
    { value: "alle", label: t("kinds.filter_all", { n: list.value.length }) },
    { value: "vast", label: t("kinds.filter_fixed", { n: list.value.length - own }) },
    { value: "eigen", label: t("kinds.filter_own", { n: own }) },
  ];
});
const note = useUndoMessage(t);
const pinNote = useUndoMessage(t);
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
