<!--
  A small "AI" mark beside a text that a language model wrote: the subject
  and description from "Wat staat hierop?" (kind "beschrijving"), its kind and certainty (kind "soort"), the page
  overview with its search terms (kind "pagina"), the proposals for 'depicts' (kind "beeldtaf",
  once in the heading of their list), or an object found by the
  AI image detection (kind "detectie"). A click opens a short
  explanation of what that means and what to check. It may sit in an
  accordion title, so the click does not toggle the accordion.
-->
<template>
  <cdx-button
    weight="quiet"
    size="small"
    action="progressive"
    class="cc-ai-merk"
    :aria-label="t('ai.badge_label')"
    v-tooltip="t('ai.badge_label')"
    @click.stop.prevent="open = true"
  >
    <cdx-icon :icon="cdxIconRobot" size="small" /> AI
  </cdx-button>
  <cdx-dialog
    v-model:open="open"
    class="cc-ai-uitleg"
    :title="t('ai.title')"
    :use-close-button="true"
    :close-button-label="t('actions.close')"
    :default-action="{ label: t('actions.close') }"
    @default="open = false"
  >
    <p>
      <linked-text :text="t(texts.what)" :links="{ model: modelLink }" />
      <template v-if="score != null"> {{ t("ai.score_detection", { score: Math.round(score * 100) }) }}</template>
    </p>
    <p>{{ t(texts.risk) }}</p>
    <p>{{ t(texts.check) }}</p>
    <p v-if="edited">{{ t("ai.edited") }}</p>
  </cdx-dialog>
</template>

<script setup>
import LinkedText from "./LinkedText.vue";
import { computed, ref } from "vue";
import { CdxButton, CdxDialog, CdxIcon } from "@wikimedia/codex";
import { cdxIconRobot } from "@wikimedia/codex-icons";
import { useT } from "../i18n.js";

const props = defineProps({
  model: { type: String, default: "" },
  kind: { type: String, default: "beschrijving" },
  // The detection's score (0-1), for kind "detectie".
  score: { type: Number, default: null },
  // The text was changed by hand after the model wrote it.
  edited: { type: Boolean, default: false },
});
const t = useT();
const open = ref(false);
const TEXTS = {
  beschrijving: { what: "ai.what", risk: "ai.risk", check: "ai.check" },
  // Each place its own explanation (wish Olaf 10-12-2026: one text for all did not fit everywhere).
  onderwerp: { what: "ai.what_subject", risk: "ai.risk", check: "ai.check_subject" },
  tekst: { what: "ai.what_text", risk: "ai.risk_text", check: "ai.check_text" },
  concept_caption: { what: "ai.what_concept_caption", risk: "ai.risk", check: "ai.check_concept_caption" },
  concept_titel: { what: "ai.what_concept_title", risk: "ai.risk", check: "ai.check_concept_title" },
  concept_beschrijving: { what: "ai.what_concept_description", risk: "ai.risk", check: "ai.check_concept_description" },
  origineel_caption: { what: "ai.what_original_caption", risk: "ai.risk", check: "ai.check_original_caption" },
  pagina: { what: "ai.what_page", risk: "ai.risk", check: "ai.check_page" },
  detectie: { what: "ai.what_detection", risk: "ai.risk_detection", check: "ai.check_detection" },
  soort: { what: "ai.what_kind", risk: "ai.risk", check: "ai.check_kind" },
  aanvulling: { what: "ai.what_completion", risk: "ai.risk_completion", check: "ai.check_completion" },
  // Once, in the heading of the proposals for 'depicts': for all rows from an AI term (wish Olaf 17-11-2026).
  beeldtaf: { what: "ai.what_depicts", risk: "ai.risk_depicts", check: "ai.check_depicts" },
};
const texts = computed(() => TEXTS[props.kind] || TEXTS.beschrijving);
// The model name links to Meta's page about it (as in the live-mode line).
const modelLink = computed(() => ({
  label: props.model || (props.kind === "detectie" ? "SAM" : props.kind === "aanvulling" ? "Muse Image" : "Muse Spark"),
  href:
    props.kind === "detectie"
      ? "https://ai.meta.com/sam3/"
      : props.kind === "aanvulling"
        ? "https://dev.meta.ai/docs/models#muse-image"
        : "https://dev.meta.ai/docs/models#muse-spark",
}));
</script>
