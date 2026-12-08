<!-- Input bar and file information (functional design 10.4). -->
<template>
  <section class="cc-invoer">
    <form class="cc-invoer-form" @submit.prevent="submit">
      <cdx-field :hide-label="true">
        <cdx-text-input
          v-model="text"
          :start-icon="cdxIconSearch"
          :placeholder="t('input.placeholder')"
          :aria-label="t('input.label')"
          clearable :maxlength="LIMITS.url" /><char-count :text="text" :max="LIMITS.url" />
        <template #label>{{ t("input.label") }}</template>
      </cdx-field>
      <cdx-button action="progressive" weight="primary" type="submit" :disabled="loading || !text.trim()">
        {{ loading ? t("input.loading") : t("input.open") }}
      </cdx-button>
    </form>

    <!-- Calmer and tighter (wish Olaf 3-12-2026): the name with the tools for the whole file on one
         line, one grey line of facts, the licence and rights as chips, and the metadata in two groups
         (on Commons, the work on Wikidata) in one size, with grey labels as on a Commons file page. -->
    <!-- While a file loads: a skeleton in the shape of the header, not the previous file's name. -->
    <div v-if="loading" class="cc-bestand cc-bestand-skelet" aria-hidden="true">
      <div class="cc-bestand-miniatuur cc-skelet"></div>
      <div class="cc-bestand-gegevens">
        <div class="cc-skelet cc-skelet-regel cc-skelet-titel"></div>
        <div class="cc-skelet cc-skelet-regel"></div>
      </div>
    </div>
    <div v-else-if="file" class="cc-bestand">
      <img
        v-if="file.ondersteund"
        class="cc-bestand-miniatuur"
        :src="pageImage(file.mid, 160)"
        alt=""
      />
      <div class="cc-bestand-gegevens">
        <div class="cc-bestand-kop">
          <h2 class="cc-bestand-titel">
            <a :href="file.url" target="_blank" rel="noopener">{{ file.naam }}</a>
            <cdx-icon :icon="cdxIconLinkExternal" size="small" class="cc-bestand-buiten" />
          </h2>
          <!-- Tools for the whole file, outside this app (wish Olaf): CropTool (single images only),
               where the file is used, and the history of its page on Commons. Links that look like
               quiet Codex buttons. -->
          <nav class="cc-bestand-hulpmiddelen" :aria-label="t('file.tools')">
            <span v-if="cropTool" class="cc-bestand-hulpmiddel">
              <a :href="cropTool" target="_blank" rel="noopener" v-tooltip="t('file.croptool_help')" :class="FAKE_BUTTON"><cdx-icon :icon="cdxIconCut" size="small" />{{ t("file.croptool") }}</a>
              <info-dialog :title="t('file.croptool')" :paragraphs="[1, 2, 3].map((n) => t(`file.info_croptool_${n}`))" />
            </span>
            <a :href="usageLink" target="_blank" rel="noopener" v-tooltip="t('file.usage_help')" :class="FAKE_BUTTON"><cdx-icon :icon="cdxIconGlobe" size="small" />{{ t("file.usage") }}</a>
            <a :href="historyLink" target="_blank" rel="noopener" v-tooltip="plainText(t('file.history_help'))" :class="FAKE_BUTTON"><cdx-icon :icon="cdxIconHistory" size="small" />{{ t("file.history") }}</a>
          </nav>
        </div>
        <!-- One grey line with the ids: the M-id to the file's structured data on Commons, the work on
             Wikidata (wish Olaf). The maker, date and size are metadata, below (wish Olaf 3-12-2026). -->
        <!-- The ids, and on the same line the licence and rights as chips (wish Olaf 3-12-2026). -->
        <div class="cc-bestand-feitenrij">
        <p class="cc-bestand-feiten">
          <a :href="`https://commons.wikimedia.org/wiki/Special:EntityPage/${file.mid}`" target="_blank" rel="noopener" v-tooltip="t('file.mid_link')">{{ file.mid }}</a>
          <template v-if="file.werk?.wikidata"> · <a :href="wikidataUrl(file.werk.wikidata)" target="_blank" rel="noopener" v-tooltip="t('file.qid_link', { name: workName })"><wikidata-logo />{{ file.werk.wikidata }}</a></template>
          <template v-if="file.paginas > 1"> · {{ t("file.pages", { n: file.paginas }) }}</template>
        </p>
        <p class="cc-bestand-chips">
          <cdx-info-chip status="notice">{{ file.licentie.kort || t("file.licence_unknown") }}</cdx-info-chip>
          <rights-label v-for="label in file.rechten.labels" :key="label" :label="label" />
        </p>
        </div>
        <p v-if="file.tegels" class="cc-klein">{{ t("file.tiles", { mp: file.megapixels }) }}</p>
        <cdx-message v-if="file.ondersteund && !file.uitsnijden_mogelijk" type="warning" :inline="true">
          {{ t("file.too_large", { mp: file.megapixels }) }}
        </cdx-message>
        <cdx-message v-if="!file.rechten.upload_toegestaan" type="warning" :inline="true">
          {{ t("rights.upload_blocked") }}
        </cdx-message>
        <cdx-accordion class="cc-metadata">
          <template #title>{{ t("file.metadata") }}</template>
          <h3 class="cc-metadata-groep">{{ t("file.on_commons") }}</h3>
          <dl>
            <dt>{{ t("file.description") }}</dt>
            <dd>{{ file.beschrijving || "—" }}</dd>
            <template v-if="file.maker">
              <dt>{{ t("file.maker") }}</dt>
              <dd>{{ file.maker }}</dd>
            </template>
            <template v-if="file.datum">
              <dt>{{ t("file.date") }}</dt>
              <dd>{{ readableDate(file.datum, t, language) }}</dd>
            </template>
            <dt>{{ t("file.size_pixels") }}</dt>
            <dd>{{ file.breedte }} × {{ file.hoogte }} px</dd>
            <template v-if="Object.keys(file.sdc.captions).length">
              <dt>{{ t("file.captions") }}</dt>
              <dd v-for="(value, lang) in file.sdc.captions" :key="lang">{{ lang }}: {{ value }}</dd>
            </template>
            <dt>{{ t("file.categories") }}</dt>
            <!-- Each category linked to its page on Commons (wish Olaf). -->
            <dd>
              <template v-if="!file.categorieen.length">—</template>
              <template v-for="(name, i) in file.categorieen" :key="name"><template v-if="i"> · </template><a :href="commonsFileUrl(`Category:${name}`)" target="_blank" rel="noopener">{{ name }}</a></template>
            </dd>
            <dt>{{ t("file.depicts") }}</dt>
            <dd>
              <span v-if="!file.sdc.beeldt_af.length">—</span>
              <span v-for="(item, i) in file.sdc.beeldt_af" :key="i" class="cc-depicts">
                <!-- Linked to the Wikidata item (wish Olaf), named in the language of the interface (wish Olaf 3-12-2026). -->
                <a v-if="isQid(item.waarde)" :href="wikidataUrl(item.waarde)" target="_blank" rel="noopener">{{ statementName(item, language).text }}</a><template v-else>{{ item.label }}</template><language-mark v-if="item.soort === 'item'" :lang="statementName(item, language).lang" /><small v-if="item.positie"> ▭</small>
              </span>
            </dd>
            <dt>{{ t("file.rights_reasons") }}</dt>
            <template v-if="file.rechten.reden_codes">
              <dd v-for="(reason, i) in file.rechten.reden_codes" :key="`r${i}`">{{ t(`rights_reason.${reason.code}`, { detail: reason.detail }) }}</dd>
            </template>
            <dd v-for="(reason, i) in file.rechten.reden_codes ? [] : file.rechten.redenen" :key="`o${i}`">{{ reason }}</dd>
            <dd v-if="!file.rechten.redenen.length">{{ t("rights.in_orde") }}</dd>
            <dt>{{ t("file.licence_templates") }}</dt>
            <!-- Each template once, linked to its page on Commons (wish Olaf). -->
            <dd><a v-for="tpl in licenceTemplates" :key="tpl.text" :href="tpl.href" target="_blank" rel="noopener" class="cc-sjabloon-link">{{ tpl.text }}</a></dd>
          </dl>
          <!-- The work on Wikidata, as {{Artwork}} shows it on Commons (|wikidata= or the file's P6243):
               its name in the heading, how it was found on the right. -->
          <template v-if="file.werk">
            <h3 class="cc-metadata-groep">
              <span>
                {{ t("file.work") }}<wikidata-logo class="cc-wikidata-na" /> ·
                <a :href="wikidataUrl(file.werk.wikidata)" target="_blank" rel="noopener">{{ workName }}</a><language-mark :lang="workLanguage" />
                <small class="cc-qid"><qid-link :q="file.werk.wikidata" /></small>
              </span>
              <small class="cc-werk-via">{{ t(file.werk.via === "sdc" ? "file.work_via_sdc" : "file.work_via_template") }}</small>
            </h3>
            <dl v-if="workRows.length">
              <template v-for="row in workRows" :key="row.key">
                <dt>{{ t(`file.work_${row.key}`) }}</dt>
                <dd>
                  <template v-for="(part, i) in row.parts" :key="i">
                    <template v-if="i"> · </template>
                    <a v-if="part.href" :href="part.href" target="_blank" rel="noopener">{{ part.text }}</a>
                    <template v-else>{{ part.text }}</template>
                    <!-- The logo of a collection or location after its name (wish Olaf). -->
                    <img v-if="part.logo" :src="part.logo" alt="" class="cc-werk-logo" loading="lazy" />
                  </template>
                </dd>
              </template>
            </dl>
          </template>
        </cdx-accordion>
      </div>
    </div>
  </section>
</template>

<script setup>
import CharCount from "./CharCount.vue";
import { LIMITS } from "../limits.js";
import { pageImage } from "../api.js";
import { plainText } from "../emphasis.js";
import { computed, inject, ref, watch } from "vue";
import InfoDialog from "./InfoDialog.vue";
import WikidataLogo from "./WikidataLogo.vue";
import { CdxAccordion, CdxButton, CdxField, CdxIcon, CdxInfoChip, CdxMessage, CdxTextInput } from "@wikimedia/codex";
import { cdxIconCut, cdxIconGlobe, cdxIconHistory, cdxIconLinkExternal, cdxIconSearch } from "@wikimedia/codex-icons";
import { commonsFileUrl, cropToolLink } from "../state.js";
import { useT } from "../i18n.js";
import { inLanguage, isQid, itemLogo, pickLanguage, statementName, wikidataUrl } from "../wikidata.js";
import { readableDate } from "../text.js";
import LanguageMark from "./LanguageMark.vue";
import QidLink from "./QidLink.vue";
import RightsLabel from "./RightsLabel.vue";

const props = defineProps({
  file: { type: Object, default: null },
  loading: { type: Boolean, default: false },
  initial: { type: String, default: "" },
});
const emit = defineEmits(["open"]);
const t = useT();
const language = inject("language", "nl");
const text = ref(props.initial);
// A link that looks like a small quiet Codex button (Codex's CSS-only button on an <a>).
const FAKE_BUTTON = "cdx-button cdx-button--fake-button cdx-button--fake-button--enabled cdx-button--action-progressive cdx-button--weight-quiet cdx-button--size-small";

// The work's fields in the order of {{Artwork}} on Commons; empty ones are left out.
const cropTool = computed(() => cropToolLink(props.file));
// The file page on Commons as a title (spaces as underscores), for Global usage and the history.
const pageTitle = computed(() => `File:${props.file.naam || String(props.file.titel || "").replace(/^File:/, "")}`.replace(/ /g, "_"));
const usageLink = computed(() => `https://commons.wikimedia.org/wiki/Special:GlobalUsage/${encodeURIComponent(pageTitle.value.replace(/^File:/, ""))}`);
const historyLink = computed(() => `https://commons.wikimedia.org/w/index.php?${new URLSearchParams({ title: pageTitle.value, action: "history" })}`);
// The name of the work in the language of the interface, else the other one (with a mark, wish Olaf 19-11-2026).
const workPicked = computed(() => {
  const work = props.file?.werk || {};
  return pickLanguage(work.labels || { nl: work.label, en: work.label_en }, language);
});
const workName = computed(() => workPicked.value.text || props.file?.werk?.wikidata);
const workLanguage = computed(() => (workPicked.value.text ? workPicked.value.lang : ""));
function itemParts(items) {
  return (items || []).map((item) => ({
    text: inLanguage(item, language) || item.id,
    href: wikidataUrl(item.id),
    // The logo (P154) of a collection or location, through the server (wish Olaf).
    logo: item.logo ? itemLogo(item.id) : null,
  }));
}
// {{PD-art|PD-old-70-1923}} → Template:PD-art on Commons; the same template only once.
const licenceTemplates = computed(() =>
  [...new Set(props.file?.licentie?.sjablonen || [])].map((text) => {
    const name = text.replace(/^\{\{|\}\}$/g, "").split("|")[0].trim();
    return { text, href: commonsFileUrl(`Template:${name}`) };
  })
);
const workRows = computed(() => {
  const work = props.file?.werk;
  if (!work) return [];
  const description = inLanguage(work.beschrijving, language);
  const sizes = (work.afmetingen || []).map((s) => `${t(`file.work_${s.maat}`)} ${Number(s.waarde).toLocaleString(language)}${s.eenheid ? ` ${s.eenheid}` : ""}`);
  const inventory = [...(work.collectie || []).flatMap((c) => c.inventarisnummers || []), ...(work.inventarisnummers || [])];
  const host = (url) => {
    try {
      return new URL(url).hostname.replace(/^www\./, "");
    } catch {
      return url;
    }
  };
  const rows = [
    ["titel", work.titel && work.titel !== workName.value ? [{ text: work.titel }] : []],
    // Linked to their Wikidata items (wish Olaf); a file read before that has only the names.
    ["makers", work.maker_items?.length ? itemParts(work.maker_items) : (work.makers || []).map((text) => ({ text }))],
    ["datum", work.datum ? [{ text: readableDate(work.datum, t, language) }] : []],
    ["beschrijving", description ? [{ text: description }] : []],
    ["soort", itemParts(work.soort)],
    ["onderdeel_van", itemParts(work.onderdeel_van)],
    ["beeldt_af", itemParts(work.beeldt_af)],
    ["materiaal", itemParts(work.materiaal)],
    ["afmetingen", sizes.length ? [{ text: sizes.join(" × ") }] : []],
    ["collectie", itemParts(work.collectie)],
    ["inventarisnummer", inventory.map((text) => ({ text }))],
    ["locatie", itemParts(work.locatie)],
    ["plaats", itemParts(work.plaats)],
    ["links", (work.links || []).map((url) => ({ text: host(url), href: url }))],
  ];
  return rows.filter(([, parts]) => parts.length).map(([key, parts]) => ({ key, parts }));
});

watch(
  () => props.file,
  (file) => {
    if (file && !text.value) text.value = file.url;
  }
);


function submit() {
  if (text.value.trim()) emit("open", text.value.trim());
}
</script>
