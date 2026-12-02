<!--
  Asking a part of the image's AI suggestions anew (wish Olaf 13-11-2026): "Beschrijvingen
  opnieuw laten maken" and "Zoektermen opnieuw laten maken" (`part`). First what will happen and
  what it costs; then, folded away as a refinement, the prompt the AI gets for that part, which
  you may change, with your earlier prompts. Like the own prompt of "Wat staat hierop?" for an
  object, but in a window of its own, so the panel stays calm. The first time always goes with
  the app's prompt; this window is only for asking anew.
-->
<template>
  <cdx-dialog
    :open="open"
    class="cc-pagina-beschrijven"
    :title="text('title')"
    :use-close-button="true"
    :close-button-label="t('actions.close')"
    :primary-action="{ label: goLabel, actionType: 'progressive', disabled: saving || (steer && !info) || changed }"
    :default-action="{ label: t('actions.cancel') }"
    @primary="go"
    @default="emit('answer', false)"
    @update:open="(value) => !value && emit('answer', false)"
  >
    <!-- The whole first overview: what the AI makes, one point each; the slider under the point
         it is about, the search terms (wish Olaf 13-11-2026). -->
    <template v-if="part === 'alles'">
      <p>{{ text("intro") }}</p>
      <ul class="cc-pagina-delen">
        <li>
          <template v-for="(piece, i) in boldPieces(text('item_description'))" :key="i"><strong v-if="piece.bold">{{ piece.text }}</strong><template v-else>{{ piece.text }}</template></template>
          <!-- The four lengths as sub-points (wish Olaf 13-11-2026). -->
          <ul class="cc-pagina-lengtes">
            <!-- The name of the length in italics, before the colon (wish Olaf). -->
            <li v-for="length in ['kort', 'normaal', 'caption', 'uitgebreid']" :key="length">
              <em>{{ text(`length_${length}`).split(":")[0] }}</em>:{{ text(`length_${length}`).split(":").slice(1).join(":") }}
            </li>
          </ul>
        </li>
        <li><template v-for="(piece, i) in boldPieces(text('item_text'))" :key="i"><strong v-if="piece.bold">{{ piece.text }}</strong><template v-else>{{ piece.text }}</template></template></li>
        <li>
          <template v-for="(piece, i) in boldPieces(text('item_terms'))" :key="i"><strong v-if="piece.bold">{{ piece.text }}</strong><template v-else>{{ piece.text }}</template></template>
          <detail-slider v-model="level" class="cc-pagina-detail" />
        </li>
      </ul>
    </template>
    <template v-else>
      <p>{{ text("intro", { level: levelText }) }}</p>
      <!-- How many kinds of objects the AI suggests as search terms: chosen here, in the window where
           you also confirm the cost, never in the panel (wish Olaf 13-11-2026). -->
      <detail-slider v-if="part === 'zoektermen'" v-model="level" class="cc-pagina-detail" />
      <p class="cc-bevestig-noot">{{ text("note") }}</p>
    </template>
    <p v-if="costLine"><strong>{{ costLine }}</strong></p>

    <!-- AI steering, folded away (wish Olaf 13-11-2026): a hint at the end of the prompt, how hard
         the AI thinks (the price follows), and at the bottom the prompt itself. -->
    <cdx-accordion v-if="steer" v-model="steerOpen" class="cc-pagina-prompt cc-ai-bijsturing">
      <template #title>{{ t("pagedescribe.steer_title") }}</template>
      <template #description>{{ steerSummary }}</template>
      <cdx-field class="cc-pagina-veld" :optional="true" :optional-flag="t('confirm.optional')">
        <template #label>{{ t("pagedescribe.hint_label") }}</template>
        <template #help-text>{{ t(key("hint_help")) }}</template>
        <cdx-text-input v-model="hint" clearable :placeholder="t(key('hint_placeholder'))" :maxlength="LIMITS.hint" /><char-count :text="hint" :max="LIMITS.hint" />
      </cdx-field>
      <cdx-field class="cc-pagina-veld" :is-fieldset="true">
        <template #label>{{ t("pagedescribe.effort_label") }}</template>
        <template #help-text>{{ t("pagedescribe.effort_help") }}</template>
        <cdx-radio v-for="level in EFFORTS" :key="level" v-model="effort" name="cc-pagina-redeneren" :input-value="level">
          {{ t(`pagedescribe.effort_${level}`) }}<span v-if="paid" class="cc-kosten"> ({{ money(costs[level], language) }})</span>
        </cdx-radio>
      </cdx-field>
      <!-- The prompt: the heaviest way to steer, inside AI steering and folded itself (wish Olaf). -->
      <cdx-accordion v-model="promptOpen" class="cc-pagina-prompt cc-ai-bijsturing-deel">
        <template #title>{{ t("pagedescribe.prompt_title") }}</template>
        <template #description>
          <span :class="{ 'cc-eigen-prompt': info?.eigen }">{{ promptLine(t, info, formatTime) }}</span>
        </template>
        <p class="cc-uitleg">{{ t(key("prompt_help")) }}</p>
        <p v-if="error" class="cc-klein cc-te-lang">{{ error }}</p>
        <cdx-text-area v-model="draft" :rows="12" :maxlength="LIMITS.long" class="cc-eigen-prompt-veld" :disabled="!info || saving" :aria-label="t('pagedescribe.prompt_title')" />
        <!-- Your short description of it, kept with it and shown in the earlier prompts (wish Olaf 2-12-2026). -->
        <prompt-label-field v-model="label" :disabled="!labelEditable || saving" />
        <!-- Only a saved prompt (yours, or the app's) goes to the AI (wish Olaf 13-11-2026): a changed
             one is saved first with this button, or the change is undone; until then
             "Beschrijvingen maken" is off. -->
        <div class="cc-pagina-prompt-acties">
          <cdx-button action="progressive" :disabled="!changed || saving" @click="save">{{ t("describe.prompt_save") }}</cdx-button>
          <button v-if="changed" type="button" class="cc-link" :disabled="saving" @click="undoChange">{{ t("pagedescribe.prompt_undo") }}</button>
          <button v-else-if="info?.eigen" type="button" class="cc-link" :disabled="saving" @click="backToApp">{{ t("describe.prompt_back") }}</button>
        </div>
        <p v-if="changed" class="cc-klein cc-pagina-prompt-let-op">{{ t(key("prompt_unsaved")) }}</p>
        <!-- What saving or using a prompt did, with Undo (wish Olaf 13-11-2026). -->
        <undo-message :note="note" />
        <template v-if="info?.geschiedenis?.length">
          <p class="cc-versie-label">{{ t("describe.prompt_history", { n: info.geschiedenis.length }) }}</p>
          <version-carousel :items="info.geschiedenis" item-key="bewaard_op" :label="t('describe.prompt_history_short')" :disabled="saving" :delete-all-from="5" @use="useEarlier" @delete="deleteEarlier" @delete-all="deleteAllEarlier">
            <template #default="{ item }">
              <strong v-if="item.label" class="cc-prompt-label-tekst">{{ item.label }}</strong>
              <pre class="cc-prompt-tekst cc-prompt-kort">{{ item.tekst }}</pre>
              <span class="cc-klein cc-geschiedenis-meta">{{ formatTime(item.bewaard_op) }}</span>
            </template>
          </version-carousel>
        </template>
      </cdx-accordion>
    </cdx-accordion>

  </cdx-dialog>
</template>

<script setup>
import { LIMITS } from "../limits.js";
import CharCount from "./CharCount.vue";
import { computed, inject, ref, watch } from "vue";
import { CdxAccordion, CdxButton, CdxDialog, CdxField, CdxRadio, CdxTextArea, CdxTextInput } from "@wikimedia/codex";
import { del, errorText, get, post, put } from "../api.js";
import { askConfirm, confirmDeleteVersion } from "../confirm.js";
import { formatStamp, money, useT } from "../i18n.js";
import VersionCarousel from "./VersionCarousel.vue";
import DetailSlider from "./DetailSlider.vue";
import UndoMessage from "./UndoMessage.vue";
import { promptBack, promptDeleteQuestion, promptLine, promptName, useUndoMessage } from "../undo.js";
import PromptLabelField from "./PromptLabelField.vue";

const props = defineProps({
  open: { type: Boolean, default: false },
  // The page, e.g. /api/v1/bestand/M1/pagina/1.
  path: { type: String, default: "" },
  // Paid (live mode): the price shows on the button and in the cost line.
  paid: { type: Boolean, default: false },
  // What asking anew costs per reasoning effort ({low, medium, high} in USD).
  costs: { type: Object, default: () => ({}) },
  // The effort the app uses when you choose nothing (its setting).
  defaultEffort: { type: String, default: "low" },
  // What is asked: "beschrijving" or "zoektermen" (anew, or the first terms), or "alles" (the
  // whole first overview: description and search terms in one call).
  part: { type: String, default: "beschrijving" },
  // AI steering (hint, effort, prompt): only when asking anew; the first time goes with the app's
  // prompt (wish Olaf), so then the window has just what happens, the level of detail and the cost.
  steer: { type: Boolean, default: true },
  // For the search terms: the level of detail (DETAIL_LEVELS), which shapes the app's prompt.
  detail: { type: String, default: "" },
});
// answer: {hint, effort} to ask anew with the saved prompt, or false (cancelled).
const emit = defineEmits(["answer"]);
const t = useT();
const language = inject("language", "nl");

const info = ref(null); // {prompt, standaard_prompt, eigen, eigen_prompt, geschiedenis}
const draft = ref("");
const promptOpen = ref(false);
const saving = ref(false);
const error = ref("");
const promptUrl = computed(() => `${props.path}/inventaris/${props.part}/prompt`);
// The texts of this part: pagedescribe.* (description) or pageterms.* (search terms).
const key = (name) => `${{ zoektermen: "pageterms", alles: "pageall" }[props.part] || "pagedescribe"}.${name}`;
// The texts of this window; the first search terms (no steering) have their own wording.
// A text with **bold** parts (the key words of the three points, wish Olaf 13-11-2026), as pieces.
const boldPieces = (value) => String(value || "").split("**").map((piece, i) => ({ text: piece, bold: i % 2 === 1 })).filter((piece) => piece.text);
const text = (name, params) => t(!props.steer && props.part === "zoektermen" ? `${key(name)}_first` : key(name), params);
// The level of detail of the search terms, chosen in this window (starts at the panel's).
const level = ref(props.detail || "normaal");
const levelText = computed(() => (level.value ? t(`detail.${level.value}`) : ""));
// Every keystroke counts as a change, also a space at the end (wish Olaf 13-11-2026); saving tidies
// spaces at the ends, and the tidy text then shows.
const textChanged = computed(() => Boolean(info.value) && draft.value !== (info.value.prompt || ""));
// Your description of your own prompt (wish Olaf 2-12-2026): once the text differs from the app's,
// or for a prompt of your own already saved.
const label = ref("");
const labelBase = computed(() => (info.value?.eigen && info.value.eigen_prompt?.label) || "");
const labelEditable = computed(() => Boolean(info.value) && (info.value.eigen || textChanged.value));
const changed = computed(() => textChanged.value || (labelEditable.value && label.value.trim() !== labelBase.value));
// AI steering: a hint and the reasoning effort, both for this one question.
const EFFORTS = ["low", "medium", "high"];
const steerOpen = ref(false);
const hint = ref("");
const effort = ref("low");
const amount = computed(() => props.costs?.[effort.value] ?? 0);
const price = computed(() => (props.paid ? `(${money(amount.value, language)})` : ""));
const costLine = computed(() => (props.paid ? t("confirm.cost", { n: 1, amount: money(amount.value, language) }) : ""));
const steerSummary = computed(() =>
  [
    hint.value.trim() ? t("pagedescribe.steer_hint", { hint: hint.value.trim() }) : t("pagedescribe.steer_no_hint"),
    t(`pagedescribe.effort_${effort.value}`),
    info.value?.eigen ? t("pagedescribe.steer_own_prompt") : t("pagedescribe.steer_app_prompt"),
  ].join(" · ")
);
const goLabel = computed(() => `${text("go")}${price.value ? ` ${price.value}` : ""}`);

const promptQueryUrl = () => `${promptUrl.value}${props.part === "zoektermen" ? `?detailniveau=${encodeURIComponent(level.value)}` : ""}`;
// Another level of detail: the app's prompt follows; a change of your own in the text stays.
watch(level, async () => {
  if (!props.open || props.part !== "zoektermen" || !props.steer || !info.value) return;
  try {
    const answer = await get(promptQueryUrl());
    if (textChanged.value) info.value = { ...info.value, standaard_prompt: answer.standaard_prompt };
    else show(answer);
  } catch (failure) {
    error.value = errorText(t, failure);
  }
});
function show(answer) {
  info.value = answer;
  draft.value = answer.prompt || "";
  label.value = (answer.eigen && answer.eigen_prompt?.label) || "";
}
// Each time the window opens: the prompt as it would go now, folded away.
watch(
  () => props.open,
  async (open) => {
    if (!open) return;
    info.value = null;
    draft.value = "";
    label.value = "";
    error.value = "";
    promptOpen.value = false;
    note.clear();
    steerOpen.value = false;
    hint.value = "";
    effort.value = EFFORTS.includes(props.defaultEffort) ? props.defaultEffort : "low";
    level.value = props.detail || "normaal";
    if (!props.steer) return; // no prompt to show the first time
    try {
      show(await get(promptQueryUrl()));
    } catch (failure) {
      error.value = errorText(t, failure);
    }
  }
);

// The message after a change of the prompt (undo.js): Undo goes back to the prompt before.
const note = useUndoMessage(t);
// `done`: the message afterwards; with `undoable` it gets Undo.
async function change(request, done, undoable = true) {
  saving.value = true;
  error.value = "";
  const back = promptBack(promptUrl.value, info.value);
  try {
    show(await request());
    note.show("success", done, undoable ? async () => show(await back()) : null);
    return true;
  } catch (failure) {
    error.value = errorText(t, failure);
    return false;
  } finally {
    saving.value = false;
  }
}
// The app's prompt typed back in is no prompt of your own: then back to the app's.
const typedApp = () => draft.value.trim() === (info.value?.standaard_prompt || "").trim();
const saveDraft = () => (typedApp() ? del(promptUrl.value) : put(promptUrl.value, { prompt: draft.value, label: label.value }));
const save = () => change(saveDraft, t(typedApp() ? "feedback.prompt_app" : "feedback.prompt_saved"));
const backToApp = () => change(() => del(promptUrl.value), t("feedback.prompt_app"));
// An earlier prompt was saved before: "Use this one" makes it the prompt at once, so
// "Beschrijvingen maken" can go straight away (wish Olaf 13-11-2026); only a change of your own
// still needs "Prompt bewaren".
const useEarlier = (entry) => change(() => put(promptUrl.value, { prompt: entry.tekst, label: entry.label || "" }), t("feedback.prompt_used"));
const undoChange = () => {
  draft.value = info.value?.prompt || "";
  label.value = labelBase.value;
};
// All earlier prompts at once (more than five; wish Olaf 2-12-2026), with Undo. Only the list
// changes: a change you are typing in the field stays.
async function deleteAllEarlier() {
  const n = info.value?.geschiedenis?.length || 0;
  const ok = await askConfirm(t("describe.prompt_history_delete_all_confirm", { n }), { title: t("version.delete_all", { n }), go: t("version.delete_all", { n }), destructive: true });
  if (!ok) return;
  saving.value = true;
  error.value = "";
  const path = `${promptUrl.value}/geschiedenis`;
  try {
    info.value = await del(path);
    note.show("success", t("feedback.prompts_deleted", { n }), async () => (info.value = await post(path, { terugzetten: true })));
  } catch (failure) {
    error.value = errorText(t, failure);
  } finally {
    saving.value = false;
  }
}
async function deleteEarlier(entry) {
  if (!(await confirmDeleteVersion(promptDeleteQuestion(t, entry, formatTime), t, entry.tekst))) return;
  // Which prompt went, and Undo brings it back (wish Olaf 2-12-2026); a change being typed stays.
  saving.value = true;
  error.value = "";
  try {
    info.value = await del(`${promptUrl.value}/geschiedenis/${encodeURIComponent(entry.bewaard_op)}`);
    note.show("success", t("feedback.prompt_deleted_which", { what: promptName(t, entry, formatTime) }), async () => (info.value = await post(`${promptUrl.value}/geschiedenis`, { terugzetten: true })));
  } catch (failure) {
    error.value = errorText(t, failure);
  } finally {
    saving.value = false;
  }
}
// Describe anew, with the saved prompt (the button is off while a change is not saved).
function go() {
  if (changed.value) {
    steerOpen.value = true;
    promptOpen.value = true;
    return;
  }
  emit("answer", { hint: hint.value.trim(), effort: effort.value, ...(props.part !== "beschrijving" ? { detail: level.value } : {}) });
}

const formatTime = (stamp) => formatStamp(stamp, language);
</script>
