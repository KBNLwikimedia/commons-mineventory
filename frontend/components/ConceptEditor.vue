<!--
  The Commons concept of one cut-out (functional design 9.1-9.4): file name,
  format, caption and description in Dutch and English, date, maker,
  categories, depicts, the rights label, and the wikitext and SDC preview.
  Free: it only reads and writes the concept in this app.
-->
<template>
  <div v-if="concept" ref="root" class="cc-concept">
    <cdx-message v-if="!concept.upload_toegestaan" type="warning" :inline="true">{{ t("concept.not_allowed") }}</cdx-message>
    <!-- For the whole concept, above the blocks (wish Olaf 8-12-2026: not inside the block of the file):
         that changes are saved by themselves, and going back to the proposal of the app. -->
    <div class="cc-concept-balk">
      <!-- The rights label in this bar, not on a line of its own (wish Olaf 8-12-2026). -->
      <span class="cc-concept-balk-links">
        <rights-label v-for="label in concept.rechten.labels" :key="label" :label="label" />
        <span class="cc-klein cc-uitleg cc-opslagstatus" role="status">{{ saving ? t("concept.saving") : t("concept.autosave") }}</span>
      </span>
      <cdx-button action="progressive" :disabled="saving" @click="reset"><cdx-icon :icon="cdxIconHistory" /> {{ t("concept.reset") }}</cdx-button>
    </div>
    <!-- After "reset": green, with Undo (the concept as it was, wish Olaf 13-11-2026). -->
    <undo-message :note="resetNote" />
    <!-- Three blocks, each in its own box with its own head, as on the other tabs (wish Olaf
         8-12-2026): the file, how it comes on Commons, and the region on the original. -->
    <section class="cc-blok cc-concept-bestand">
    <!-- Left: rights label, file name and format; right: the cut-out as it goes to Commons. -->
    <div class="cc-concept-kop">
      <div class="cc-concept-links">
        <!-- One choice for what the cut-out shows (wish Olaf 10-12-2026): a depicts item (both languages),
             a name of your own, the caption, the AI subject or the detection word. File name and captions
             follow it; Undo puts the concept back as it was. -->
        <cdx-field class="cc-onderwerp-veld">
          <!-- Which fields the subject sets, with and without an AI description (wish Olaf 10-12-2026). -->
          <template #label>{{ t("concept.subject") }} <field-info topic="concept.subject_info" /></template>
          <template #help-text>{{ t("concept.subject_help") }}</template>
          <cdx-select :selected="subjectKey" :menu-items="subjectMenu" :default-label="t('concept.subject_app')" :disabled="saving" @update:selected="chooseSubject" />
        </cdx-field>
        <undo-message :note="subjectNote" />

        <!-- File name and, right beside it, the format (it sets the extension). -->
        <div class="cc-naam-formaat">
          <cdx-field class="cc-naam-veld">
            <template #label>{{ t("concept.filename") }}</template>
            <template #help-text>{{ t("concept.filename_help") }}</template>
            <cdx-text-input v-model="draft.bestandsnaam" :maxlength="LIMITS.filename" /><char-count :text="draft.bestandsnaam" :max="LIMITS.filename" />
          </cdx-field>
          <cdx-field :is-fieldset="true" class="cc-formaat-veld">
            <template #label>{{ t("concept.format") }}</template>
            <cdx-toggle-button-group v-model="draft.formaat" :buttons="formats" />
          </cdx-field>
        </div>
      </div>
      <cutout-preview :src="previewUrl" :caption="t('concept.preview_image')" />
    </div>
    <!-- The template's name and the original are links to their pages on Commons (wish Olaf 8-12-2026). -->
    <cdx-checkbox v-model="draft.image_extracted"><linked-text :text="t('concept.image_extracted')" :links="{ template: { href: IMAGE_EXTRACTED_URL, label: '{{Image extracted}}' }, original: { href: originalUrl, label: t('concept.original_image') } }" /></cdx-checkbox>
    <!-- What the original gets: the cut-outs it names already and this one, in one template (9.3). -->
    <p v-if="draft.image_extracted && concept.image_extracted_wikitekst" class="cc-klein cc-uitleg cc-image-extracted">{{ t("concept.image_extracted_shows") }} <code>{{ concept.image_extracted_wikitekst }}</code></p>
    <cdx-field v-if="concept.rechten.labels.includes('merk')">
      <template #label>{{ t("concept.trademark") }}</template>
      <template #help-text>{{ t("concept.trademark_help") }}</template>
      <cdx-text-input v-model="draft.merk_bevestigd" :maxlength="LIMITS.reason" /><char-count :text="draft.merk_bevestigd" :max="LIMITS.reason" />
    </cdx-field>

    <cdx-message v-if="message" :type="messageType" :inline="true">{{ message }}</cdx-message>
    </section>

    <!-- The file page as on Commons: two tabs, "File information" and "Structured data", with
         Edit / [edit] links in the same places; a pencil on every row too. -->
    <section class="cc-blok cc-commons-pagina">
      <!-- Copying the wikitext is the main action here: on the right in the head of the block, outside
           the page that imitates Commons, with its message right under it (wish Olaf 8-12-2026). -->
      <div class="cc-voorbeeld-kop cc-blok-kopregel">
        <h4 class="cc-blok-kop">{{ t("concept.preview") }}</h4>
        <cdx-button action="progressive" @click="copy(concept.wikitekst)"><cdx-icon :icon="cdxIconCopy" /> {{ t("concept.copy") }}</cdx-button>
      </div>
      <cdx-message v-if="copyMessage" :type="copyType" :inline="true">{{ copyMessage }}</cdx-message>
      <p class="cc-klein cc-uitleg"><strong>{{ t("concept.summary_label") }}:</strong> {{ concept.samenvatting }}</p>
      <!-- A window with the file page as on Commons, set apart from the app (wish Olaf 8-12-2026): a
           bar with the address and "Voorbeeld", then the page with its title, as Commons shows it. -->
      <div class="cc-commons-venster" role="region" :aria-label="t('concept.preview_label')">
        <div class="cc-commons-venster-balk">
          <span class="cc-commons-venster-adres">commons.wikimedia.org/wiki/File:{{ draft.bestandsnaam }}</span>
          <cdx-info-chip>{{ t("concept.preview_label") }}</cdx-info-chip>
        </div>
        <div class="cc-commons-venster-pagina">
          <p class="cc-commons-venster-titel">File:{{ draft.bestandsnaam }}</p>
      <cdx-tabs v-model:active="pageTab" class="cc-commons-tabs">
        <cdx-tab name="info" :label="t('concept.tab_info')">
          <!-- Captions: on Commons above the summary, with Edit at the right. -->
          <div class="cc-commons-kader">
            <div class="cc-commons-kader-kop">
              <!-- One AI mark after the heading when the AI wrote a caption (Olaf 10-12-2026: not one per line). -->
              <strong>{{ t("sdc.captions") }}</strong> <ai-badge v-if="aiWrote('caption')" kind="concept_caption" :model="aiModel" />
            </div>
            <!-- A pencil after the text, as everywhere you edit here (wish Olaf 10-12-2026). -->
            <table class="cc-captions">
              <tr v-for="lang in ['en', 'nl']" :key="lang">
                <th>{{ t(`concept.language_${lang}`) }}</th>
                <td :class="{ leeg: !draft.caption[lang] }">
                  {{ draft.caption[lang] || t("concept.caption_empty") }}
                  <button type="button" class="cc-weergave-potlood" :aria-label="t('concept.edit_caption')" v-tooltip="t('concept.edit_caption')" @click="openEdit('caption')"><cdx-icon :icon="cdxIconEdit" size="small" /></button>
                </td>
              </tr>
            </table>
          </div>
          <div class="cc-voorbeeld-kop">
            <span class="cc-klein">{{ wikitextView === "weergave" ? t("concept.rendered_note_edit") : t("concept.source_note") }}</span>
            <cdx-toggle-button-group v-model="wikitextView" :buttons="views" :aria-label="t('concept.view')" />
          </div>
          <template v-if="wikitextView === 'weergave'">
            <p v-if="rendering && !renderedHtml" class="cc-klein">{{ t("concept.rendering") }}</p>
            <cdx-message v-if="renderError" type="error" :inline="true">{{ renderError }}</cdx-message>
            <!-- Made by Commons, cleaned by the server (cutter/weergave.py): safe tags only. -->
            <div v-if="renderedHtml" ref="renderedBox" class="cc-weergave-commons" :class="{ bezig: rendering }" @click="onRenderedClick" v-html="renderedHtml"></div>
            <!-- Which of the four AI lengths is the description (wish Olaf 10-12-2026): the same slider as on
                 "Wat staat hierop?", inside the page itself, right above the description (addLengthSlot);
                 text typed by hand stays. Without an AI description it is off. -->
            <!-- The AI mark after the label of the description and of the title (the caption), when the AI
                 wrote that text (Olaf 10-12-2026); one stable place each, as the slider's. -->
            <teleport v-if="aiSlots.beschrijving && aiWrote('beschrijving')" :to="aiSlots.beschrijving"><ai-badge kind="concept_beschrijving" :model="aiModel" /></teleport>
            <teleport v-if="aiSlots.caption && aiWrote('caption')" :to="aiSlots.caption"><ai-badge kind="concept_titel" :model="aiModel" /></teleport>
            <teleport v-if="lengthSlot" :to="lengthSlot">
              <!-- No message afterwards (wish Olaf 10-12-2026): the slider itself shows and undoes it. -->
              <!-- After an edit by hand the slider is off, so it never throws your text away (Olaf 10-12-2026);
                   "Terug naar de AI-tekst" puts the AI text of this length back, with Undo. -->
              <description-length :model-value="draft.lengte || 'uitgebreid'" prefix="objdetail" :disabled="!hasLengths || handEdited" @update:model-value="chooseLength" />
              <p v-if="hasLengths && handEdited" class="cc-klein cc-uitleg">
                {{ t("concept.length_hand") }}
                <back-to-default @click="backToAiText">{{ t("concept.length_back_ai") }}</back-to-default>
              </p>
              <p v-else class="cc-klein cc-uitleg">{{ t(hasLengths ? "concept.length_help" : "concept.length_none") }}</p>
              <undo-message :note="lengthNote" />
            </teleport>
          </template>
          <pre v-else class="cc-wikitekst">{{ concept.wikitekst }}</pre>
          <!-- Categories, as at the bottom of a Commons page: remove with ×, add below. -->
          <div class="cc-categorie-balk">
            <strong>{{ t("concept.categories") }}:</strong>
            <template v-for="(category, i) in draft.categorieen" :key="category.naam + i">
              <span v-if="category.gekozen" class="cc-categorie">
                <a :href="commonsFileUrl(`Category:${category.naam}`)" target="_blank" rel="noopener">{{ category.naam }}</a>
                <button type="button" class="cc-categorie-weg" :aria-label="`${t('actions.remove')}: ${category.naam}`" v-tooltip="t('actions.remove')" @click="category.gekozen = false">×</button>
              </span>
            </template>
            <!-- While you type, the categories on Commons that start with it, in the same menu as the
                 Wikidata searches (wish Olaf 8-12-2026); + adds what you typed, also a new category. -->
            <form class="cc-categorie-erbij" @submit.prevent="addCategory(newCategory)">
              <wikidata-lookup source="categorie" v-model:text="newCategory" :placeholder="t('concept.category_add')" :label="t('concept.category_search')" @select="(hit) => addCategory(hit.naam)" />
              <cdx-button action="progressive" type="submit" :disabled="!newCategory.trim()" :aria-label="t('concept.category_add')" v-tooltip="t('concept.category_add')">+</cdx-button>
            </form>
            <span v-if="draft.categorieen.some((c) => !c.gekozen)" class="cc-klein cc-categorie-uit">
              {{ t("concept.categories_removed") }}
              <template v-for="(category, i) in draft.categorieen.filter((c) => !c.gekozen)" :key="'uit' + i">
                <undo-link :title="t('concept.category_back')" @click="category.gekozen = true">{{ category.naam }}</undo-link>{{ " " }}
              </template>
            </span>
          </div>
        </cdx-tab>

        <cdx-tab name="sdc" :label="t('concept.tab_sdc')">
          <!-- The app has a simple editor; fine-tuning the structured data happens on Commons itself. -->
          <cdx-message type="notice" :inline="true" class="cc-sdc-melding"><em-text :text="t('concept.sdc_simple')" /></cdx-message>
          <div class="cc-voorbeeld-kop">
            <span class="cc-klein"><em-text :text="sdcView === 'weergave' ? t('concept.sdc_note_edit') : t('concept.source_note')" /></span>
            <cdx-toggle-button-group v-model="sdcView" :buttons="views" :aria-label="t('concept.view')" />
          </div>
          <!-- As the Structured data tab: the statements (the captions are on the first tab). -->
          <sdc-preview
            v-if="sdcView === 'weergave'"
            :sdc="shownSdc"
            :labels="shownLabels"
            :captions-shown="false"
            :editable="true"
            :overrides="draft.sdc_waarden"
            @remove-depicts="removeDepicts"
            @save-statement="saveStatement"
          >
            <template #depicts-add>
              <wikidata-lookup class="cc-sdc-erbij" :placeholder="t('concept.depicts_search')" :label="t('concept.depicts_search')" @select="(hit) => addDepicts({ q: hit.q, label: hit.label }, false)" />
            </template>
          </sdc-preview>
          <pre v-else class="cc-wikitekst">{{ JSON.stringify(concept.sdc, null, 2) }}</pre>
        </cdx-tab>
      </cdx-tabs>
        </div>
      </div>
    </section>

    <!-- The other way round: what the original would get, the cut-out as a region (phase 2). -->
    <section class="cc-blok">
      <div class="cc-voorbeeld-kop cc-blok-kopregel">
        <h4 class="cc-blok-kop">{{ t("concept.original_regions") }}</h4>
        <cdx-toggle-button-group v-if="concept.origineel?.sdc.claims.length" v-model="originalView" :buttons="views" :aria-label="t('concept.view')" />
      </div>
      <p v-if="!concept.origineel" class="cc-klein cc-uitleg">{{ t("concept.original_regions_na") }}</p>
      <!-- "Beeldt af" is a link to the field for it (structured data), which it points out (wish Olaf 8-12-2026). -->
      <p v-else-if="!concept.origineel.regios.length" class="cc-klein cc-uitleg"><linked-text :text="t('concept.original_regions_none')" :links="{ depicts: { href: '#', label: t('concept.depicts_link'), em: true, onClick: goToDepicts } }" /></p>
      <template v-else>
        <!-- "het origineel" is a link to it on Commons (wish Olaf 8-12-2026), as in the line about {{Image extracted}}. -->
        <p class="cc-klein cc-uitleg"><linked-text :text="t('concept.original_regions_help')" :links="{ original: { href: originalUrl, label: t('concept.the_original') } }" /> <field-info topic="concept.original_regions_help_info" /></p>
        <ul v-if="concept.origineel.regios.some((r) => r.aanwezig)" class="cc-klein">
          <li v-for="r in concept.origineel.regios.filter((x) => x.aanwezig)" :key="r.q">{{ t("concept.original_region_present", { item: inLanguage(concept.sdc_labels?.[r.q], language) || r.q }) }}</li>
        </ul>
        <!-- Rule 1 of 9.7: one list of planned changes per original; what the window has too. -->
        <p v-if="concept.in_venster?.length" class="cc-klein">
          {{ t("concept.in_window", { items: concept.in_venster.map((q) => inLanguage(concept.sdc_labels?.[q], language) || q).join(", ") }) }}
        </p>
        <template v-if="concept.origineel.sdc.claims.length">
          <sdc-preview v-if="originalView === 'weergave'" :sdc="concept.origineel.sdc" :labels="concept.sdc_labels || {}" :captions-shown="false" />
          <pre v-else class="cc-wikitekst">{{ JSON.stringify(concept.origineel.sdc, null, 2) }}</pre>
        </template>
      </template>
    </section>

    <!-- Editing one row of the Commons page: Opslaan or Annuleren. -->
    <cdx-dialog
      v-model:open="editOpen"
      class="cc-veld-dialoog"
      :title="editTitle"
      :use-close-button="true"
      :close-button-label="t('actions.close')"
      :primary-action="{ label: t('actions.save_short'), actionType: 'progressive' }"
      :default-action="{ label: t('actions.cancel') }"
      @primary="saveEdit"
      @default="editOpen = false"
    >
      <template v-for="field in editFields" :key="field">
        <template v-if="field === 'caption' || field === 'beschrijving'">
          <cdx-field v-for="lang in ['nl', 'en']" :key="`${field}.${lang}`">
            <template #label>{{ t(field === "caption" ? "concept.caption" : "concept.description") }} ({{ lang }})</template>
            <template v-if="canUndo(field, lang, editDraft)" #help-text>
              <undo-link @click="undoFill(field, lang, editDraft)" />
            </template>
            <div class="cc-veld-met-menu">
              <template v-if="field === 'caption'"><cdx-text-input v-model="editDraft[field][lang]" :maxlength="LIMITS.caption" /><char-count :text="editDraft[field][lang]" :max="LIMITS.caption" /></template>
              <template v-else><cdx-text-area v-model="editDraft[field][lang]" :maxlength="LIMITS.long" :autosize="true" /><char-count :text="editDraft[field][lang]" :max="LIMITS.long" /></template>
              <cdx-menu-button
                v-if="fillOptions(field, lang, editDraft).length"
                :selected="null"
                :menu-items="fillOptions(field, lang, editDraft)"
                :aria-label="t('concept.fill_from')"
                v-tooltip="t('concept.fill_from')"
                @update:selected="(value) => fillField(field, lang, value, editDraft)"
              >
                <cdx-icon :icon="cdxIconEllipsis" />
              </cdx-menu-button>
            </div>
          </cdx-field>
        </template>
        <!-- The texts read in and around the cut-out (they belong to the description of the object). -->
        <cdx-field v-else-if="field === 'tekst_in_beeld' || field === 'tekst_rond_beeld'">
          <template #label>{{ t(`describe.field_${field}`) }} <code>type={{ field === "tekst_in_beeld" ? "text" : "caption" }}</code></template>
          <cdx-text-area v-model="editDraft[field]" :autosize="true" class="cc-inscriptie-veld" :maxlength="LIMITS.long" /><char-count :text="editDraft[field]" :max="LIMITS.long" />
        </cdx-field>
        <cdx-field v-else>
          <template #label>{{ t(field === "datum" ? "concept.date" : "concept.maker") }}</template>
          <template v-if="concept.herkomst?.[field]" #help-text><source-note :source="concept.herkomst[field]" /></template>
          <cdx-text-input v-model="editDraft[field]" :maxlength="LIMITS.meta" /><char-count :text="editDraft[field]" :max="LIMITS.meta" />
        </cdx-field>
      </template>
      <p v-if="editField === 'samenvatting'" class="cc-klein">
        {{ t("concept.summary_edit_note") }}
        <button type="button" class="cc-link" @click="openEdit('teksten')">{{ t("concept.edit_teksten") }}</button>
      </p>
    </cdx-dialog>
  </div>
  <!-- The concept as grey lines until it is there (wish Olaf 8-12-2026). -->
  <skeleton-text v-else :lines="8" :label="t('concept.loading')" />
</template>

<script setup>
import SkeletonText from "./SkeletonText.vue";
import FieldInfo from "./FieldInfo.vue";
import { useDebounce } from "../timing.js";
import { commonsFileUrl } from "../state.js";
import UndoLink from "./UndoLink.vue";
import EmText from "./EmText.vue";
import LinkedText from "./LinkedText.vue";
import { pointTo } from "../point-to.js";
import { LIMITS } from "../limits.js";
import CharCount from "./CharCount.vue";
import { computed, inject, nextTick, onBeforeUnmount, reactive, ref, watch } from "vue";
import {
  CdxButton, CdxCheckbox, CdxDialog, CdxField, CdxIcon, CdxInfoChip, CdxMenuButton, CdxMessage, CdxSelect, CdxTab, CdxTabs, CdxToggleButtonGroup, CdxTextArea, CdxTextInput,
} from "@wikimedia/codex";
import { cdxIconCopy, cdxIconEdit, cdxIconEllipsis, cdxIconHistory } from "@wikimedia/codex-icons";
import { API, errorText, get, objectPath, patch, query, withBusy } from "../api.js";
import { makeCollapsible } from "../collapsible.js";
import { askConfirm } from "../confirm.js";
import { useT } from "../i18n.js";
import { inLanguage, itemInfo } from "../wikidata.js";
import CutoutPreview from "./CutoutPreview.vue";
import RightsLabel from "./RightsLabel.vue";
import SdcPreview from "./SdcPreview.vue";
import DescriptionLength from "./DescriptionLength.vue";
import WikidataLookup from "./WikidataLookup.vue";
import SourceNote from "./SourceNote.vue";
import UndoMessage from "./UndoMessage.vue";
import BackToDefault from "./BackToDefault.vue";
import AiBadge from "./AiBadge.vue";
import { useUndoMessage } from "../undo.js";

const props = defineProps({
  mid: { type: String, required: true },
  n: { type: Number, required: true },
  objectId: { type: String, required: true },
  // The title of the original on Commons ("File:…"), for links to it.
  fileTitle: { type: String, default: "" },
  // The object itself: its names, caption and AI subject, for the choice of the subject.
  object: { type: Object, default: null },
});
const emit = defineEmits(["saved", "texts-changed", "format"]);
const t = useT();
// The message after "reset", with Undo (undo.js).
const resetNote = useUndoMessage(t);
const language = inject("language", "nl");
const concept = ref(null);
const draft = ref(null);
// Every action that fills a field remembers what was there, so "Ongedaan
// maken" can put it back (also when the AI description is gone).
const undoValues = reactive({});
const saving = ref(false);
const message = ref("");
const messageType = ref("success");
const newCategory = ref("");
// Preview or source, for the wikitext and the structured data.
const views = [
  { value: "weergave", label: t("concept.view_rendered") },
  { value: "broncode", label: t("concept.view_source") },
];
// The Commons page is always shown now (it is where you edit): rendered by Commons, a read.
const previewOpen = ref(true);
const wikitextView = ref("weergave");
const sdcView = ref("weergave");
// To the field for Beeldt af: the tab with the structured data, as a view, then point at the block.
const root = ref(null);
async function goToDepicts() {
  pageTab.value = "sdc";
  sdcView.value = "weergave";
  await nextTick();
  pointTo(root.value?.querySelector(".cc-sdc-beeldt-af"), { where: "center" });
}
const originalView = ref("weergave");
const renderedHtml = ref("");
const renderedBox = ref(null);
// Boxes that start closed on Commons (institution, creator) start closed here too;
// and every row that comes from the concept gets a pencil.
watch([renderedHtml, renderedBox], async () => {
  await nextTick();
  if (!renderedBox.value) {
    lengthSlot.value = null;
    aiSlots.beschrijving = aiSlots.caption = null;
    return;
  }
  makeCollapsible(renderedBox.value, { open: t("concept.box_open"), close: t("concept.box_close") });
  addPencils(renderedBox.value);
  addLengthSlot(renderedBox.value);
  addAiSlots(renderedBox.value);
});

// Per field whether the AI wrote it, from the server (concept.written_by_ai): in one language, or in any.
const aiWrote = (field, lang) => {
  const per = concept.value?.door_ai?.[field] || {};
  return lang ? Boolean(per[lang]) : Boolean(per.nl || per.en);
};
const aiModel = computed(() => props.object?.beschrijving?.model || "");
// Places for the AI mark after the labels "Description" and "Title" of the rendered page.
const aiPlaces = { beschrijving: document.createElement("span"), caption: document.createElement("span") };
const aiSlots = reactive({ beschrijving: null, caption: null });
function addAiSlots(box) {
  for (const [field, id] of [["beschrijving", "fileinfotpl_desc"], ["caption", "fileinfotpl_art_title"]]) {
    const label = box.querySelector(`#${id}`);
    const place = aiPlaces[field];
    place.className = "cc-ai-in-weergave";
    if (label && place.parentElement !== label) label.append(place);
    aiSlots[field] = label ? place : null;
  }
}

// A place for the length slider at the top of the description's cell (the cell after its label).
// One element for good: every new rendering replaces the HTML, and the same element (with the
// slider in it) is put into the new cell, so the slider is never made again while you drag it.
const lengthPlace = document.createElement("div");
lengthPlace.className = "cc-lengte-in-weergave";
const lengthSlot = ref(null);
function addLengthSlot(box) {
  const cell = box.querySelector("#fileinfotpl_desc")?.nextElementSibling;
  if (cell && cell.firstChild !== lengthPlace) cell.prepend(lengthPlace);
  lengthSlot.value = cell ? lengthPlace : null;
}

// Rows of the information templates (their ids, kept by cutter/weergave.py) and what edits them.
const ROW_FIELDS = {
  fileinfotpl_desc: "beschrijving",
  fileinfotpl_art_title: "caption",
  fileinfotpl_date: "datum",
  fileinfotpl_publication_date: "datum",
  fileinfotpl_aut: "maker",
  fileinfotpl_art_inscriptions: "teksten",
};
const INSCRIPTION_LABELS = ["inscriptions", "inscripties", "inscription", "inscriptie"];
const PENCIL =
  '<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="m16.77 8 1.94-2a1 1 0 000-1.41l-3.34-3.3a1 1 0 00-1.41 0L12 3.23zM1 14.25V19h4.75l9.96-9.96-4.75-4.75z"/></svg>';

function pencilFor(field) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "cc-weergave-potlood";
  button.dataset.veld = field;
  const label = t(`concept.edit_${field}`);
  button.setAttribute("aria-label", label);
  button.title = label;
  button.innerHTML = PENCIL;
  return button;
}

// After the section headings, as on Commons: [edit] at Summary; at Licensing a note
// instead (the licence is taken over from the original and is not changed here).
function addSectionLinks(box) {
  const headings = box.querySelectorAll("h2");
  const summary = headings[0];
  const licence = headings[1];
  if (summary && !summary.parentElement.querySelector(".cc-sectie-edit")) {
    const link = document.createElement("button");
    link.type = "button";
    link.className = "cc-sectie-edit cc-weergave-potlood-tekst";
    link.dataset.veld = "samenvatting";
    link.textContent = `[ ${t("concept.edit_section")} ]`;
    summary.after(link);
  }
  if (licence && !licence.parentElement.querySelector(".cc-sectie-edit")) {
    const note = document.createElement("span");
    note.className = "cc-sectie-edit cc-sectie-vast";
    note.textContent = `[ ${t("concept.licence_fixed")} ]`;
    note.title = t("concept.licence_fixed_help");
    licence.after(note);
  }
}

function addPencils(box) {
  addSectionLinks(box);
  const book = /\{\{\s*book\b/i.test(concept.value?.wikitekst || "");
  for (const [id, field] of Object.entries(ROW_FIELDS)) {
    if (book && field === "caption") continue; // {{Book}}: the title is the book's
    // After the text, in the cell with the value (wish Olaf 10-12-2026), not after the label.
    const label = box.querySelector(`#${id}`);
    const cell = label?.nextElementSibling || label;
    if (cell && !cell.querySelector(".cc-weergave-potlood")) endOfText(cell).append(" ", pencilFor(field));
  }
  // {{Information}} and {{Book}}: the inscriptions are an extra row without an id.
  box.querySelectorAll("td, th").forEach((cell) => {
    // The visible label only ({{Information field}} adds a hidden "InfoField").
    const text = (cell.firstChild?.nodeType === 3 ? cell.firstChild.textContent : cell.textContent).trim().toLowerCase();
    const value = cell.nextElementSibling || cell;
    if (INSCRIPTION_LABELS.includes(text) && !value.querySelector(".cc-weergave-potlood")) endOfText(value).append(" ", pencilFor("teksten"));
  });
}
// Where the text of a cell ends: inside its last visible block (a div or p), so the pencil stays on that
// line. Hidden blocks are skipped: a date carries one with data for QuickStatements (Olaf 10-12-2026: the
// pencil of the date had gone into it).
function endOfText(cell) {
  let place = cell;
  for (;;) {
    const blocks = [...place.children].filter((el) => ["DIV", "P"].includes(el.tagName) && el !== lengthPlace && el.style.display !== "none");
    const last = place.lastElementChild;
    const lastVisible = [...place.children].reverse().find((el) => el.style.display !== "none");
    if (!lastVisible || !blocks.includes(lastVisible) || last !== lastVisible && last.style.display !== "none") return place;
    place = lastVisible;
  }
}

function onRenderedClick(event) {
  const button = event.target.closest(".cc-weergave-potlood, .cc-weergave-potlood-tekst");
  if (!button) return;
  event.preventDefault();
  openEdit(button.dataset.veld);
}

// The small window for one row: a copy of those fields, back into the draft on Opslaan.
const editOpen = ref(false);
const editField = ref("");
const editDraft = ref(null);
const editTitle = computed(() => (editField.value ? t(`concept.edit_${editField.value}`) : ""));
// What each edit link or pencil opens; Summary [edit] opens all its fields at once.
const EDIT_GROUPS = {
  caption: ["caption"],
  beschrijving: ["beschrijving"],
  datum: ["datum"],
  maker: ["maker"],
  samenvatting: ["beschrijving", "datum", "maker"],
  teksten: ["tekst_in_beeld", "tekst_rond_beeld"],
};
// The inscriptions are the texts of the object's description, not fields of the concept.
const TEXT_SOURCE = { tekst_in_beeld: "inscripties", tekst_rond_beeld: "tekst_rond" };
const editFields = computed(() => EDIT_GROUPS[editField.value] || []);
function openEdit(group) {
  editField.value = group;
  editDraft.value = JSON.parse(
    JSON.stringify(Object.fromEntries(EDIT_GROUPS[group].map((field) => [field, field in TEXT_SOURCE ? concept.value[TEXT_SOURCE[field]] || "" : draft.value[field]])))
  );
  editOpen.value = true;
}
async function saveEdit() {
  if (editField.value === "teksten") {
    // Saved on the description (as in "Wat staat hierop?"), so both tabs show the same text.
    editOpen.value = false;
    try {
      const result = await patch(`${objectPath(props.mid, props.n, props.objectId)}/beschrijving`, {
        tekst_in_beeld: editDraft.value.tekst_in_beeld.trim(),
        tekst_rond_beeld: editDraft.value.tekst_rond_beeld.trim(),
      });
      emit("texts-changed", result);
      await reload();
    } catch (e) {
      message.value = errorText(t, e);
      messageType.value = "error";
    }
    return;
  }
  for (const field of editFields.value) draft.value[field] = JSON.parse(JSON.stringify(editDraft.value[field]));
  editOpen.value = false;
  save();
}
// "File information" or "Structured data", as the two tabs of a file page on Commons.
const pageTab = ref("info");

// New values for one statement taken over from the original (an empty list removes it).
function saveStatement({ property, values }) {
  draft.value.sdc_waarden = { ...draft.value.sdc_waarden, [property]: values };
  save();
}

async function removeDepicts(q, persist = false) {
  if (!draft.value) return;
  draft.value.beeldt_af = draft.value.beeldt_af.filter((item) => item.q !== q);
  if (persist) await save();
}
// What 'depicts' of the concept holds now: the tab "Beeldt af (P180)" ticks its proposals by it.
const depicts = computed(() => draft.value?.beeldt_af || []);
// Proposals thrown away with the bin (Q-ids), kept with the concept so they stay away after a reload
// (Olaf 6-12-2026); `on` false brings one back (Undo).
const hiddenProposals = computed(() => draft.value?.voorstellen_verborgen || []);
async function hideProposal(q, on = true) {
  if (!draft.value) await reload();
  const now = draft.value.voorstellen_verborgen || [];
  draft.value.voorstellen_verborgen = on ? [...new Set([...now, q])] : now.filter((one) => one !== q);
  await save();
}
const rendering = ref(false);
const renderError = ref("");
const renderLater = useDebounce(800);
let renderedText = null;

// Commons renders the wikitext (a read, cached on the server); again after a
// change, a moment after the concept has been saved.
async function render() {
  const text = concept.value?.wikitekst;
  if (!previewOpen.value || pageTab.value !== "info" || wikitextView.value !== "weergave" || !text || text === renderedText) return;
  renderError.value = "";
  await withBusy(rendering, async () => {
    const data = await get(`${path.value}/weergave`);
    if (concept.value?.wikitekst === text) {
      renderedHtml.value = data.html;
      renderedText = text;
    }
  }, (e) => {
    renderError.value = errorText(t, e);
  });
}

watch([() => concept.value?.wikitekst, wikitextView, previewOpen, () => pageTab.value], () => {
  renderLater(render, renderedText === null ? 0 : 800);
});

const formats = [
  { value: "jpg", label: "JPG" },
  { value: "png", label: "PNG" },
];
const path = computed(() => `${objectPath(props.mid, props.n, props.objectId)}/commons`);
// The cut-out as it would be uploaded: JPG (the rectangle, a light preview) or
// PNG (the shape of the object, transparent outside it).
const previewUrl = computed(() => {
  const base = objectPath(props.mid, props.n, props.objectId);
  return draft.value?.formaat === "png" ? `${base}/uitsnede.png` : `${base}/uitsnede.jpg?w=480`;
});

// Every change is saved by itself, shortly after the last keystroke or click,
// and right away when the magnifier closes; so nothing gets lost.
const AUTOSAVE_MS = 600;
let lastSaved = "";
let saveTimer = null;
const IMAGE_EXTRACTED_URL = "https://commons.wikimedia.org/wiki/Template:Image_extracted";
// The page of the original on Commons (by its M-id when the title is not known).
const originalUrl = computed(() => (props.fileTitle ? commonsFileUrl(props.fileTitle) : `https://commons.wikimedia.org/wiki/Special:EntityPage/${props.mid}`));
const bodyOf = (d) => ({ ...d, merk_bevestigd: (d.merk_bevestigd || "").trim() || null });

function fill(data) {
  concept.value = data;
  draft.value = JSON.parse(JSON.stringify({
    bestandsnaam: data.bestandsnaam,
    formaat: data.formaat,
    caption: { nl: data.caption.nl || "", en: data.caption.en || "" },
    beschrijving: { nl: data.beschrijving.nl || "", en: data.beschrijving.en || "" },
    datum: data.datum,
    maker: data.maker,
    categorieen: data.categorieen,
    beeldt_af: data.beeldt_af,
    image_extracted: data.image_extracted,
    merk_bevestigd: data.merk_bevestigd || "",
    sdc_waarden: data.sdc_waarden || {},
    voorstellen_verborgen: data.voorstellen_verborgen || [],
    onderwerp: data.onderwerp || null,
    lengte: data.lengte || null,
  }));
  lastSaved = JSON.stringify(bodyOf(draft.value));
}

// -- The subject (wish Olaf 10-12-2026) ---------------------------------------------------------
const subjectNote = useUndoMessage(t);
// Labels of the depicts items in both languages (free, cached).
const itemLabels = ref({});
watch(
  () => (draft.value?.beeldt_af || []).map((d) => d.q).join("|"),
  async (ids) => {
    const missing = ids.split("|").filter((q) => q && !(q in itemLabels.value));
    if (!missing.length) return;
    try {
      const info = await itemInfo(missing);
      itemLabels.value = { ...itemLabels.value, ...Object.fromEntries(missing.map((q) => [q, info[q]?.label || {}])) };
    } catch {
      // Without labels the item gives its own label in one language.
    }
  },
  { immediate: true }
);
const keyOf = (s) => (s ? `${s.bron || ""}:${s.q || ""}:${s.en || ""}:${s.nl || ""}` : "");
// The choices, grouped by where they come from; each value is a subject {en, nl, bron, q}.
const subjectChoices = computed(() => {
  const obj = props.object || {};
  // In the order of the app's own choice (wish Olaf 10-12-2026): after it the AI, then yours (caption
  // first), then the depicts items.
  const groups = [];
  // In the order of the work (wish Olaf 10-12-2026): first cutting out (SAM), then describing (Muse Spark).
  const ai = [];
  if (obj.label && obj.bron !== "handmatig") {
    const nl = obj.label_nl || obj.label;
    ai.push({ bron: "detectie", en: obj.label, nl, label: obj.label === nl ? obj.label : `${obj.label} · ${nl}`, description: t("concept.subject_detection") });
  }
  const description = obj.beschrijving || {};
  if (description.onderwerp || description.onderwerp_en) {
    const en = description.onderwerp_en || description.onderwerp;
    const nl = description.onderwerp || en;
    ai.push({ bron: "ai", en, nl, label: en === nl ? en : `${en} · ${nl}`, description: t("concept.subject_ai") });
  }
  if (ai.length) groups.push({ label: t("concept.subject_from_ai"), items: ai });
  const names = [];
  // Your caption first: it comes before your name in the app's own choice.
  const caption = obj.bijschrift?.tekst;
  if (caption) names.push({ bron: "bijschrift", en: caption, nl: caption, label: caption, description: t("concept.subject_caption") });
  if (obj.naam) names.push({ bron: "naam", en: obj.naam, nl: obj.naam, label: obj.naam, description: t("concept.subject_own_name") });
  for (const entry of obj.naam_geschiedenis || []) names.push({ bron: "eerdere_naam", en: entry.naam, nl: entry.naam, label: entry.naam, description: t("concept.subject_earlier_name") });
  if (names.length) groups.push({ label: t("concept.subject_yours"), items: names });
  const items = (draft.value?.beeldt_af || []).map((d) => {
    const labels = itemLabels.value[d.q] || {};
    const en = labels.en || labels.mul || d.label || d.q;
    const nl = labels.nl || labels.mul || d.label || en;
    return { bron: "item", q: d.q, en, nl, label: en === nl ? en : `${en} · ${nl}`, description: d.q };
  });
  if (items.length) groups.push({ label: t("concept.subject_items"), items });
  // Each choice once (a name can be an item label too).
  const seen = new Set();
  return groups.map((g) => ({ ...g, items: g.items.filter((i) => !seen.has(keyOf(i)) && seen.add(keyOf(i))) })).filter((g) => g.items.length);
});
const subjectMenu = computed(() => [
  { value: "", label: t("concept.subject_app"), description: t("concept.subject_app_help") },
  ...subjectChoices.value.map((g) => ({ label: g.label, items: g.items.map((i) => ({ value: keyOf(i), label: i.label, description: i.description })) })),
]);
const subjectKey = computed(() => keyOf(draft.value?.onderwerp) || "");
// -- The length of the description (wish Olaf 10-12-2026) ----------------------------------------
const aiLengths = computed(() => props.object?.beschrijving?.beschrijvingen || {});
const hasLengths = computed(() => Object.values(aiLengths.value).some((v) => v?.nl || v?.en));
// An AI text of one of the lengths (or nothing yet), per language; anything else was typed by hand.
const isAiText = (lang, text) => !text || Object.values(aiLengths.value).some((v) => v?.[lang] === text);
const handEdited = computed(() => Boolean(draft.value) && ["nl", "en"].some((lang) => !isAiText(lang, draft.value.beschrijving[lang])));
const lengthNote = useUndoMessage(t);
// Your own text goes, so with Undo: the description as it was.
function backToAiText() {
  const before = { ...draft.value.beschrijving };
  const wanted = aiLengths.value[draft.value.lengte || "uitgebreid"] || {};
  for (const lang of ["nl", "en"]) {
    if (wanted[lang] && wanted[lang] !== before[lang]) {
      showInPage(before[lang], wanted[lang]);
      draft.value.beschrijving[lang] = wanted[lang];
    }
  }
  lengthNote.show("success", t("feedback.length_back_ai"), () => {
    for (const lang of ["nl", "en"]) showInPage(draft.value.beschrijving[lang], before[lang]);
    draft.value.beschrijving = before;
  });
}
// At once in the draft, without waiting for the server (wish Olaf 10-12-2026: smooth): per language
// the text of that length, where the description is still an AI text; saved by the autosave after
// the slider rests, as the server does it too (patch_concept).
function chooseLength(level) {
  if (!draft.value || level === (draft.value.lengte || "uitgebreid")) return;
  draft.value.lengte = level === "uitgebreid" ? null : level;
  const wanted = aiLengths.value[level] || {};
  for (const lang of ["nl", "en"]) {
    const now = draft.value.beschrijving[lang];
    const fromAi = !now || Object.values(aiLengths.value).some((v) => v?.[lang] === now);
    if (fromAi && wanted[lang] && wanted[lang] !== now) {
      showInPage(now, wanted[lang]);
      draft.value.beschrijving[lang] = wanted[lang];
    }
  }
}
// The rendering by Commons follows after saving; until then the new text is put into the description's
// cell at once, in place of the old one (plain text: the AI writes no markup).
function showInPage(before, after) {
  const cell = lengthPlace.parentElement;
  if (!cell || !before) return;
  const walker = document.createTreeWalker(cell, NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    if (lengthPlace.contains(node)) continue;
    if (node.textContent.includes(before)) {
      // The wikitext ends the description with a full stop (as the rendering by Commons will show).
      const ending = /[.!?]$/.test(after.trim()) ? "" : ".";
      node.textContent = node.textContent.replace(before, after.trim() + ending).replace(/([.!?])\.(\s|$)/, "$1$2");
      return;
    }
  }
}
async function chooseSubject(key) {
  if (!draft.value || key === subjectKey.value) return;
  const choice = subjectChoices.value.flatMap((g) => g.items).find((i) => keyOf(i) === key);
  const subject = choice ? { en: choice.en, nl: choice.nl, bron: choice.bron, ...(choice.q ? { q: choice.q } : {}) } : null;
  const target = path.value;
  const before = JSON.parse(JSON.stringify(bodyOf(draft.value)));
  clearTimeout(saveTimer);
  draft.value.onderwerp = subject;
  if (!(await save())) return;
  subjectNote.show("success", subject ? t("feedback.subject_chosen", { name: choice.label }) : t("feedback.subject_app"), async () => {
    const data = await patch(target, before);
    if (target !== path.value) return;
    fill(data);
    emit("saved", concept.value);
  });
}

watch(
  draft,
  () => {
    if (!draft.value || JSON.stringify(bodyOf(draft.value)) === lastSaved) return;
    clearTimeout(saveTimer);
    saveTimer = setTimeout(save, AUTOSAVE_MS);
  },
  { deep: true }
);

onBeforeUnmount(() => {
  if (saveTimer && draft.value && JSON.stringify(bodyOf(draft.value)) !== lastSaved) save();
  clearTimeout(saveTimer);
});

async function reload() {
  // A change still waiting to be saved goes first, so reloading never throws it away.
  if (saveTimer) await save();
  try {
    fill(await get(path.value));
  } catch (e) {
    message.value = errorText(t, e);
    messageType.value = "error";
  }
}
// The message of copying the wikitext, under its button.
const copyMessage = ref("");
const copyType = ref("success");
watch(path, (now, before) => {
  copyMessage.value = ""; // the message of copying belongs to the previous object
  // Another object: a change of the previous one is saved there, never on this one.
  if (before && saveTimer && draft.value && JSON.stringify(bodyOf(draft.value)) !== lastSaved) {
    send(bodyOf(draft.value), { target: before });
  }
  clearTimeout(saveTimer);
  saveTimer = null;
  draft.value = null;
  concept.value = null; // "loading…" until the new object's concept is there
  Object.keys(undoValues).forEach((key) => delete undoValues[key]);
  resetNote.clear();
  subjectNote.clear();
  lengthNote.clear();
  renderedHtml.value = "";
  renderedText = null;
  reload();
}, { immediate: true });

async function send(body, { announce = false, target = path.value } = {}) {
  saving.value = true;
  message.value = "";
  const sent = JSON.stringify(body);
  const before = lastSaved;
  if (target === path.value) lastSaved = sent; // the same change is not sent twice
  try {
    const data = await patch(target, body);
    if (target !== path.value) return; // saved for an object that is no longer shown
    // Typed on while saving? Keep what is in the form; the next save follows.
    if (body.herstel || JSON.stringify(bodyOf(draft.value)) === sent) fill(data);
    else {
      concept.value = data;
      lastSaved = sent;
    }
    if (announce) {
      message.value = t("concept.saved");
      messageType.value = "success";
    }
    emit("saved", concept.value);
    return true;
  } catch (e) {
    if (target === path.value) lastSaved = before; // not saved: a later change tries again
    message.value = errorText(t, e);
    messageType.value = "error";
    return false;
  } finally {
    saving.value = false;
  }
}

// One save at a time (bug seen by Olaf 10-12-2026: two at once could end with the older answer, so
// Depicts showed fewer items than were ticked): a save asked for meanwhile runs right after.
let saving_ = null;
let saveAgain = false;
function save() {
  clearTimeout(saveTimer);
  saveTimer = null;
  if (saving_) {
    saveAgain = true;
    return saving_;
  }
  if (!draft.value || JSON.stringify(bodyOf(draft.value)) === lastSaved) return Promise.resolve(true);
  // The extension follows the format; the server makes them match.
  saving_ = send(bodyOf(draft.value)).finally(() => {
    saving_ = null;
  });
  return saving_.then((ok) => {
    if (!saveAgain) return ok;
    saveAgain = false;
    return save();
  });
}

// The structured data as shown: Depicts straight from the draft (wish Olaf 10-12-2026: in step with the
// ticks on "Wat staat hierop?" and the crosses here, without waiting for the save); every other
// statement as the server made it. A depicts claim the server made (with its qualifiers) is reused.
const shownSdc = computed(() => {
  const sdc = concept.value?.sdc || {};
  if (!draft.value) return sdc;
  const claims = sdc.claims || [];
  const made = new Map(claims.filter((c) => c.mainsnak?.property === "P180").map((c) => [c.mainsnak?.datavalue?.value?.id, c]));
  const depicts = draft.value.beeldt_af.map((d) => made.get(d.q) || {
    type: "statement",
    rank: "normal",
    mainsnak: { snaktype: "value", property: "P180", datavalue: { type: "wikibase-entityid", value: { "entity-type": "item", id: d.q } } },
  });
  return { ...sdc, claims: [...depicts, ...claims.filter((c) => c.mainsnak?.property !== "P180")] };
});
// Labels for those, also for an item the server has not named yet.
const shownLabels = computed(() => {
  const labels = { ...(concept.value?.sdc_labels || {}) };
  for (const d of draft.value?.beeldt_af || []) if (!labels[d.q] && d.label) labels[d.q] = { [language]: d.label, mul: d.label };
  return labels;
});

// Throws away the user's changes (texts, categories, chosen Wikidata items) and
// puts back the draft the app composes itself; so it asks first.
// Afterwards a green message with Undo: the concept as it was (taken before), saved again.
async function reset() {
  const ok = await askConfirm(t("concept.reset_confirm"), { title: t("concept.reset"), go: t("concept.reset_go"), destructive: true });
  if (!ok) return;
  const target = path.value;
  const before = draft.value ? JSON.parse(JSON.stringify(bodyOf(draft.value))) : null;
  Object.keys(undoValues).forEach((key) => delete undoValues[key]);
  clearTimeout(saveTimer);
  if (!(await send({ herstel: true }))) return;
  resetNote.show("success", t("feedback.concept_reset"), before ? async () => {
    const data = await patch(target, before);
    if (target !== path.value) return; // another object meanwhile: only the server changes
    fill(data);
    emit("saved", concept.value);
  } : null);
}

// Back to what "Wat staat hierop?" (the AI image description) said, per field.
function differsFromAi(field, language, target = draft.value) {
  const ai = concept.value?.ai?.[field]?.[language];
  return Boolean(ai) && target[field][language].trim() !== ai.trim();
}

// (undoValues, declared at the top, keeps what a field held before an action.)

function setValue(field, language, value, target = draft.value) {
  undoValues[`${field}.${language}`] = { before: target[field][language], after: value };
  target[field][language] = value;
}

function backToAi(field, language, target = draft.value) {
  setValue(field, language, concept.value.ai[field][language].slice(0, field === "caption" ? 250 : undefined), target);
}

// The caption (from the Cut-out tab) as an extra sentence under the description.
function addCaptionToDescription(target = draft.value) {
  const current = target.beschrijving.nl.trim();
  setValue("beschrijving", "nl", current ? `${current}
${concept.value.bijschrift}` : concept.value.bijschrift, target);
}


// What the menu beside a field can fill it with; only what would change it.
function fillOptions(field, language, target = draft.value) {
  const options = [];
  const current = target[field][language];
  const caption = concept.value?.bijschrift;
  if (caption && language === "nl" && field === "caption" && current !== caption) {
    options.push({ value: "caption", label: t("concept.use_caption") });
  }
  if (caption && language === "nl" && field === "beschrijving" && !current.includes(caption)) {
    options.push({ value: "caption", label: t("concept.use_caption_description") });
  }
  if (differsFromAi(field, language, target)) options.push({ value: "ai", label: t("concept.back_to_ai") });
  return options;
}

function fillField(field, language, value, target = draft.value) {
  if (value === "ai") backToAi(field, language, target);
  else if (field === "caption") setValue("caption", "nl", concept.value.bijschrift.slice(0, 250), target);
  else addCaptionToDescription(target);
}

// Undo only while the field still holds what the fill put there; typing
// afterwards has the browser's own undo.
function canUndo(field, language, target = draft.value) {
  const saved = undoValues[`${field}.${language}`];
  return Boolean(saved) && target[field][language] === saved.after;
}

function undoFill(field, language, target = draft.value) {
  const key = `${field}.${language}`;
  target[field][language] = undoValues[key].before;
  delete undoValues[key];
}


function addCategory(text) {
  const name = String(text || "").trim().replace(/^Category:/i, "");
  // Each category once: one that is there (also switched off) is switched on again.
  const there = draft.value.categorieen.find((category) => category.naam === name);
  if (there) there.gekozen = true;
  else if (name) draft.value.categorieen.push({ naam: name, gekozen: true });
  newCategory.value = "";
}


async function addDepicts(item, persist = true) {
  if (!draft.value) await reload();
  if (!draft.value.beeldt_af.some((d) => d.q === item.q)) draft.value.beeldt_af.push(item);
  if (persist) await save();
}

async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    copyMessage.value = t("concept.copied");
    copyType.value = "success";
  } catch {
    copyMessage.value = t("concept.copy_failed");
    copyType.value = "error";
  }
}

// The format (PNG or JPG) is one choice for the Cut-out tab and the Commons concept (wish Olaf
// 8-12-2026): the concept holds it; the Cut-out tab hears every change and can set it.
watch(() => draft.value?.formaat, (format) => format && emit("format", format), { immediate: true });
function setFormat(format) {
  if (draft.value && draft.value.formaat !== format) draft.value.formaat = format; // saved like any change
}
defineExpose({ reload, addDepicts, removeDepicts, depicts, hiddenProposals, hideProposal, openEdit, setFormat });
</script>
