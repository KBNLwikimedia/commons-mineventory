<!--
  The magnifier (functional design 10.4): the cut-out, "Wat staat hierop?",
  the caption and the Commons concept, in tabs.
-->
<template>
  <cdx-dialog
    :open="open"
    class="cc-vergroter"
    :title="name"
    :use-close-button="true"
    :close-button-label="t('actions.close')"
    @update:open="emit('update:open', $event)"
  >
    <!-- Own header (the Codex classes), so the subtitle can link to the original on Commons, on every tab. -->
    <template #header>
      <div class="cdx-dialog__header__title-group">
        <h2 class="cdx-dialog__header__title">{{ listName || name }}</h2>
        <p class="cdx-dialog__header__subtitle">
          {{ subtitle }}
          <template v-if="file.url">
            · {{ t("objects.source_file") }}
            <commons-file-link :title="file.titel" :url="file.url" :text="file.naam || fileName(file.titel)" />
          </template>
        </p>
      </div>
      <!-- Previous and next object, in the order of the list "Gevonden objecten (uitsneden)" (also ← and →). -->
      <span v-if="position.total > 1" class="cc-vergroter-nav" role="group" :aria-label="t('magnifier.nav')">
        <cdx-button weight="quiet" type="button" :disabled="position.index <= 1" :aria-label="t('magnifier.previous')" v-tooltip="t('magnifier.previous')" @click="step(-1)">
          <cdx-icon :icon="cdxIconPrevious" />
        </cdx-button>
        <span class="cc-klein">{{ t("magnifier.position", { n: position.index, total: position.total }) }}</span>
        <cdx-button weight="quiet" type="button" :disabled="position.index >= position.total" :aria-label="t('magnifier.next')" v-tooltip="t('magnifier.next')" @click="step(1)">
          <cdx-icon :icon="cdxIconNext" />
        </cdx-button>
      </span>
      <cdx-button
        class="cdx-dialog__header__close-button"
        weight="quiet"
        type="button"
        :aria-label="t('actions.close')"
        @click="emit('update:open', false)"
      >
        <cdx-icon :icon="cdxIconClose" />
      </cdx-button>
    </template>
    <cdx-tabs v-model:active="tab" :framed="true">
      <cdx-tab name="uitsnede" :label="t('magnifier.cutout')">
        <!-- The cut-out left and, beside it, the whole image with this object's mask and outline, opened
             zoomed in on it; zoom out to see it in context (wish Olaf 2-12-2026). Under each other when narrow. -->
        <side-panes :side="Boolean(contextPage)" :main-title="t('magnifier.cutout_alone')" :side-title="t('magnifier.in_context')" :side-name="t('magnifier.in_context_short')" storage-key="cc-vergroter-context-dicht">
          <!-- Under each heading what belongs to that image (wish Olaf 2-12-2026): left the cut-out's size,
               right where its top left corner is on the whole image (the cross). -->
          <template #main-head>
            <p class="cc-klein cc-uitsnede-maat">{{ t("completion.resolution") }}: {{ Math.round(object.box.w) }} × {{ Math.round(object.box.h) }} px</p>
            <!-- PNG (the shape, transparent outside) or JPG: under the heading of the image it changes (wish Olaf 2-12-2026). -->
            <div v-if="object.masker && !inTrash" class="cc-weergave">
              <cdx-toggle-button-group :model-value="view" :buttons="views" :aria-label="t('magnifier.view')" @update:model-value="chooseView" />
              <span class="cc-klein">{{ t(`concept.format_${view}`) }}</span>
            </div>
          </template>
          <template #side-head>
            <p class="cc-klein cc-uitsnede-maat">{{ t("magnifier.corner", { x: Math.round(object.box.x), y: Math.round(object.box.y) }) }}</p>
          </template>
        <!-- While the cut-out is made (from a large original this can take a while): the viewer already
             shows a pulsing skeleton in the size and place of the cut-out, with a short text on it (wish
             Olaf 8-12-2026). -->
        <div class="cc-vergroter-beeld">
          <cdx-message v-if="imageState === 'error'" type="error" :inline="true">{{ t("magnifier.load_error") }}</cdx-message>
          <zoom-image
            v-show="imageState !== 'error'"
            :loading-text="t('magnifier.loading')"
            :src="imageUrl"
            :width="object.box.w"
            :height="object.box.h"
            :alt="name"
            @load="imageState = 'loaded'"
            @error="imageState = 'error'"
          />
        </div>
          <template #side>
          <div class="cc-vergroter-beeld cc-context-beeld">
            <zoom-image
              :src="contextPage.src"
              :src-width="contextPage.srcWidth"
              :src-large="contextPage.srcLarge"
              :width="contextPage.width"
              :height="contextPage.height"
              :alt="t('magnifier.in_context_alt', { name })"
              :objects="[object]"
              :focus="object.id"
              :marker="{ x: Math.round(object.box.x), y: Math.round(object.box.y), label: `${Math.round(object.box.x)}, ${Math.round(object.box.y)}` }"
            />
          </div>
          </template>
        </side-panes>
        <dl class="cc-gegevens">
          <dt>{{ t("magnifier.source") }}</dt>
          <dd>{{ sourceLabel(object, t) }}<template v-if="groupNames">: {{ groupNames }}</template> <ai-badge v-if="object.bron === 'sam'" kind="detectie" :model="object.herkomst?.model || config.sam_model" :score="object.score" /></dd>
          <!-- No Wikidata item here: this tab is about the cut-out; the item is in "Wat staat hierop?",
               with how it got linked (wish Olaf 10-12-2026). -->
          <!-- The name: your own or that of the detection, with the earlier names of your own (wish Olaf
               10-12-2026: child, boy, sailor, person), to use again or remove; Undo after each. -->
          <template v-if="!inTrash">
            <dt>{{ t("magnifier.name") }}</dt>
            <dd class="cc-naam-rij">
              {{ name }} <span class="cc-klein cc-uitleg">{{ t(`magnifier.name_from_${nameSource}`) }}</span>
              <back-to-default v-if="object.naam" @click="useName({ naam: '' })">{{ t("magnifier.name_back_auto") }}</back-to-default>
              <undo-message :note="nameNote" />
            </dd>
          </template>
          <!-- Also while Undo waits after the last word went (Olaf: the row and its Undo disappeared). -->
          <template v-if="(object.ook || []).length || alsoPending">
            <dt>{{ t("objects.also_found_as_title") }}</dt>
            <dd><also-found-as :object="object" :mid="file.mid" :n="n" undo :label="false" @changed="emit('changed', $event)" @pending="alsoPending = $event" /></dd>
          </template>
          <!-- Without the whole image beside it (a trashed object), position and size stay here. -->
          <template v-if="!contextPage">
            <dt>{{ t("magnifier.box") }}</dt>
            <dd>{{ object.box.x }}, {{ object.box.y }} · {{ object.box.w }} × {{ object.box.h }} px</dd>
          </template>
          <template v-if="savedInfo">
            <dt>{{ t("magnifier.saved") }}</dt>
            <dd><saved-label :object="object" /> <retention-info /><br /><span class="cc-klein">{{ savedInfo.title }}</span></dd>
          </template>
          <template v-if="object.herkomst?.p2677"><dt>P2677</dt><dd><code>{{ object.herkomst.p2677 }}</code></dd></template>
          <!-- A trashed object is only looked at (wish Olaf): no caption, downloads or actions. -->
          <template v-if="!inTrash">
          <dt>{{ t("magnifier.caption") }}</dt>
          <dd class="cc-bijschrift">
            <!-- The field, its bin and Save on one row; the message and the explanation under it. -->
            <div class="cc-bijschrift-rij">
            <span class="cc-invoer-met-knop" :class="{ 'met-tekstknop': removedCaption && !caption }">
              <cdx-text-input
                v-model="caption"
                :maxlength="LIMITS.caption"
                :aria-label="t('magnifier.caption')"
                :placeholder="removedCaption ? t('magnifier.caption_removed', { text: removedCaption }) : t('magnifier.caption_placeholder')"
              /><char-count :text="caption" :max="LIMITS.caption" />
              <cdx-button
                v-if="removedCaption && !caption"
                class="cc-invoer-knop cc-invoer-knop-tekst"
                weight="quiet"
                size="small"
                action="progressive"
                @click="undoRemoveCaption"
              >
                ↶ {{ t("magnifier.undo") }}
              </cdx-button>
              <cdx-button
                v-else-if="caption || object.bijschrift?.tekst"
                class="cc-invoer-knop"
                weight="quiet"
                size="small"
                action="destructive"
                :aria-label="t('magnifier.caption_remove')"
                v-tooltip="t('magnifier.caption_remove')"
                @click="removeCaption"
              >
                <cdx-icon :icon="cdxIconTrash" size="small" />
              </cdx-button>
            </span>
            <cdx-button action="progressive" size="small" :disabled="caption === (object.bijschrift?.tekst || '')" @click="saveCaption(true)">{{ t("actions.save_short") }}</cdx-button>
            </div>
            <undo-message :note="captionNote" />
            <!-- First the invitation to write it yourself, with examples (wish Olaf 2-12-2026); only then,
                 as a way out when you are not sure, the current name in one click (wish Olaf 9-12-2026).
                 Never filled in by itself: a caption counts as the user's word for the AI, the stored
                 answers and Commons, so the user takes it over and saves it. -->
            <p class="cc-uitleg cc-bijschrift-uitleg">
              <em-text :text="t('magnifier.caption_help')" /> <field-info topic="magnifier.caption_help_info" />
            </p>
            <p class="cc-uitleg cc-bijschrift-naam">
              {{ t("magnifier.caption_unsure") }}
              <button type="button" class="cc-link" :disabled="!name || cleanText(caption) === cleanText(name)" @click="caption = name">{{ t("magnifier.caption_take_name", { name: name || "…" }) }}</button>
            </p>
            <!-- Earlier captions, one at a time, as with the descriptions and prompts (wish Olaf 2-12-2026):
                 use one again, remove one, or all of them when there are more than five; Undo after each. -->
            <!-- Earlier names and captions in one carousel (wish Olaf 10-12-2026), newest first; each says
                 what it was, and "Deze gebruiken" puts it back in the same place (a name stays a name,
                 a caption a caption: they do different things). Stored apart on the server. -->
            <template v-if="wordHistory.length">
              <h5 class="cc-versie-kop">{{ t("magnifier.words_history", { n: wordHistory.length }) }}</h5>
              <version-carousel :items="wordHistory" item-key="sleutel" :label="t('magnifier.words_history_short')" :delete-all-from="5" @use="useWord" @delete="deleteWord" @delete-all="deleteAllWords">
                <template #default="{ item: entry }">
                  <div class="cc-bijschrift-versie">
                    <strong>{{ entry.soort === "naam" ? entry.naam : entry.tekst }}</strong>
                    <div class="cc-klein">{{ t(entry.soort === "naam" ? "magnifier.words_as_name" : "magnifier.words_as_caption") }} · {{ formatTime(entry.bewaard_op) }}</div>
                  </div>
                </template>
              </version-carousel>
            </template>
          </dd>
          </template>
        </dl>
        <p v-if="inTrash" class="cc-uitleg">{{ t("magnifier.in_trash") }}</p>
        <!-- What you can do with this cut-out, as a block of its own like the other blocks of the window
             (wish Olaf 2-12-2026): saving and viewing, each on a labelled row; asking the AI; and apart, at
             the bottom right, the trash. -->
        <section v-else class="cc-acties-kaart">
          <h4 class="cc-kaart-titel">{{ t("magnifier.actions_title") }}</h4>
          <div class="cc-uitsnede-actie" role="group" :aria-label="t('magnifier.download')">
            <span class="cc-uitsnede-actie-label">{{ t("magnifier.download") }}</span>
            <span class="cc-uitsnede-actie-knoppen">
            <cdx-button action="progressive" @click="download('jpg')"><cdx-icon :icon="cdxIconDownload" /> JPG</cdx-button>
            <!-- The PNG is the transparent one: without a shape (a drawn rectangle) it is not there yet (wish Olaf 9-12-2026). -->
            <cdx-button action="progressive" :disabled="!object.masker" @click="download('png')"><cdx-icon :icon="cdxIconDownload" /> PNG</cdx-button>
            </span>
          </div>
          <div class="cc-uitsnede-actie" role="group" :aria-label="t('magnifier.view_full')">
            <span class="cc-uitsnede-actie-label">{{ t("magnifier.view_full") }}</span>
            <span class="cc-uitsnede-actie-knoppen">
            <cdx-button action="progressive" weight="quiet" @click="viewFull('jpg')"><cdx-icon :icon="cdxIconLinkExternal" /> JPG</cdx-button>
            <cdx-button action="progressive" weight="quiet" :disabled="!object.masker" @click="viewFull('png')"><cdx-icon :icon="cdxIconLinkExternal" /> PNG</cdx-button>
            </span>
          </div>
          <div v-if="!object.masker || object.box_regio || (!object.aangevuld && !completionHistory.length)" class="cc-uitsnede-actie">
            <span class="cc-uitsnede-actie-label">{{ t("magnifier.actions_ai") }}</span>
            <span class="cc-uitsnede-actie-knoppen">
            <!-- No shape yet (a rectangle): the AI image detection finds the outline, for a transparent PNG. -->
            <cdx-button action="progressive" v-if="!object.masker" :disabled="refineBusy" @click="emit('refine', object)">
              <!-- Short, with the price apart, like the button beside it: a long label was cut off (wish Olaf 9-12-2026). -->
              {{ t("magnifier.refine_mask") }}
            </cdx-button>
            <!-- Its opposite, a button of its own and not hidden in the trash (wish Olaf 9-12-2026): the
                 rectangle again, only the JPG. Free, with Undo (the server keeps the shape). -->
            <cdx-button v-else-if="object.box_regio" action="destructive" :disabled="removingShape" @click="removeShape">
              {{ t("magnifier.remove_png") }}
            </cdx-button>
            <!-- Fill in what is missing (Muse Image): invented by AI, kept apart from the cut-out (7.7). -->
            <!-- Only the first time; asking again is on the AI-completed tab (wish Olaf). -->
            <!-- Without a shape (a drawn rectangle) there is nothing to fill in: the cut-out has no transparent part,
                 so the button waits for the transparent PNG (wish Olaf 9-12-2026). -->
            <cdx-button v-if="!object.aangevuld && !completionHistory.length" action="progressive" :disabled="completing || !object.masker" @click="complete">
              {{ t("completion.make") }}
            </cdx-button>
            </span>
            <!-- The blue bar right under the AI buttons that started it (wish Olaf 9-12 and 10-12-2026). -->
            <busy-note v-if="shapeBusy || completing" class="cc-uitsnede-actie-uitleg" :message="shapeBusy ? t('busy.shape') : t('completion.busy')" />
            <p v-else-if="!object.masker" class="cc-uitleg cc-uitsnede-actie-uitleg">{{ t("completion.needs_shape") }}</p>
            <undo-message class="cc-uitsnede-actie-uitleg" :note="shapeNote" />
          </div>
          <!-- The outcome of asking for the shape, here and not at the top of the page behind this window (wish Olaf). -->
          <notice-list v-if="notices.length" class="cc-vergroter-melding" :notices="notices" @dismiss="emit('dismiss-notice', $event)" />
          <div class="cc-acties-voet">
            <cdx-button action="destructive" @click="emit('trashed', object.id)"><cdx-icon :icon="cdxIconTrash" /> {{ t("objects.trash") }}</cdx-button>
          </div>
        </section>
        <cdx-message v-if="completionError" type="error" :inline="true">{{ completionError }}</cdx-message>
      </cdx-tab>

      <!-- The AI-completed version (7.7): its own tab, only when there is one. Never a source,
           never to Commons as a cut-out. A switch shows what the AI filled in. -->
      <cdx-tab v-if="!inTrash && (object.aangevuld || completionHistory.length)" name="aangevuld" :label="t('completion.tab')">
        <section class="cc-aanvulling">
          <template v-if="!object.aangevuld">
            <p class="cc-uitleg">{{ t("completion.none_current") }}</p>
            <cdx-button action="progressive" :disabled="completing" @click="complete">
              {{ t("completion.again") }}
            </cdx-button>
          </template>
          <template v-else>
          <!-- The AI-completed version beside the original cut-out, to compare; the original folds away
               to the right (wish Olaf 2-12-2026). -->
          <side-panes :main-title="t('completion.title')" :side-title="t('completion.original')" :side-name="t('completion.original_short')" storage-key="cc-vergroter-origineel-dicht">
            <!-- Under each heading what belongs to that image only (wish Olaf 2-12-2026): left the AI mark,
                 the warning, its resolution and the switch; right the cut-out's own size. -->
            <template #main-badge><ai-badge kind="aanvulling" :model="object.aangevuld.model" /></template>
            <template #main-head>
              <cdx-message type="warning" :inline="true">{{ t("completion.warning") }}</cdx-message>
              <p class="cc-klein cc-uitsnede-maat">{{ t("completion.resolution") }}: {{ (object.aangevuld.afmetingen || []).join(" × ") }} px</p>
              <cdx-toggle-switch v-model="showFilled" class="cc-aanvulling-schakelaar">{{ t("completion.show_filled") }}</cdx-toggle-switch>
            </template>
            <template #side-head>
              <p class="cc-klein cc-uitsnede-maat">{{ t("completion.resolution") }}: {{ Math.round(object.box.w) }} × {{ Math.round(object.box.h) }} px</p>
            </template>
          <div class="cc-vergroter-beeld">
            <zoom-image
              :src="`${base}/aangevuld.png?v=${object.aangevuld.sleutel}`"
              :width="object.aangevuld.afmetingen?.[0] || object.box.w"
              :height="object.aangevuld.afmetingen?.[1] || object.box.h"
              :alt="t('completion.title')"
              :overlay="showFilled ? `${base}/aangevuld-ingevuld.png?v=${object.aangevuld.sleutel}` : ''"
            />
          </div>
            <template #side>
              <div class="cc-vergroter-beeld">
                <zoom-image :src="originalCutoutUrl" :width="object.box.w" :height="object.box.h" :alt="name" />
              </div>
            </template>
          </side-panes>
          <p v-if="showFilled" class="cc-uitleg"><span class="cc-aanvulling-staal"></span> {{ t("completion.filled_help") }}</p>
          <dl class="cc-gegevens">
            <dt>{{ t("magnifier.source") }}</dt>
            <dd>{{ t("completion.source") }} <ai-badge kind="aanvulling" :model="object.aangevuld.model" /></dd>
          </dl>
          <p class="cc-uitleg">{{ t("completion.after") }}</p>
          <div class="cc-knoppen">
            <cdx-button action="progressive" @click="downloadCompletion"><cdx-icon :icon="cdxIconDownload" /> PNG</cdx-button>
            <cdx-button action="progressive" weight="quiet" @click="viewCompletion"><cdx-icon :icon="cdxIconLinkExternal" /> {{ t("completion.view") }}</cdx-button>
            <cdx-button action="destructive" weight="quiet" @click="forgetCompletion"><cdx-icon :icon="cdxIconTrash" /> {{ t("completion.remove") }}</cdx-button>
          </div>
          <!-- Asking again as a block of its own, as on "Wat staat hierop?" (wish Olaf 2-12-2026): the button
               first, under it the prompt to change, folded; it only matters for a new completion. -->
          <section class="cc-vraag-kaart">
            <h4 class="cc-kaart-titel">{{ t("completion.block_again") }}</h4>
            <div class="cc-vraag-knop">
              <cdx-button action="progressive" :disabled="completing" @click="complete">
                {{ t("completion.again") }}
              </cdx-button>
            </div>
            <cdx-accordion v-model="openCompletionPrompt" class="cc-beschrijving-blok cc-ai-bijsturing">
              <template #title>{{ t("pagedescribe.prompt_title") }}</template>
              <template #description>{{ completionDraftChanged ? t("completion.prompt_changed") : object.aangevuld.prompt_eigen ? t("completion.prompt_current_own") : t("completion.prompt_current") }}</template>
              <p class="cc-uitleg"><em-text :text="t('completion.prompt_edit_help')" /></p>
              <cdx-text-area v-model="completionDraft" :maxlength="LIMITS.long" :rows="6" class="cc-eigen-prompt-veld" :aria-label="t('pagedescribe.prompt_title')" /><char-count :text="completionDraft" :max="LIMITS.long" />
              <div class="cc-knoppen cc-pagina-prompt-acties">
                <!-- Back to the prompt of the current image; the app's own prompt is a second way back only when
                     the current image was made with a prompt of your own (otherwise both are the same; Olaf
                     2-12-2026). Nothing is saved here: the prompt goes along with the button. -->
                <button v-if="completionDraftChanged" type="button" class="cc-link" @click="completionDraft = currentCompletionPrompt">{{ t("pagedescribe.prompt_undo") }}</button>
                <template v-if="object.aangevuld.prompt_eigen">
                  <span v-if="completionDraftChanged" aria-hidden="true">·</span>
                  <back-to-default @click="resetPrompt">{{ t("completion.prompt_default") }}</back-to-default>
                </template>
              </div>
            </cdx-accordion>
          </section>
          </template>
          <busy-note v-if="completing" :message="t('completion.busy')" />
          <cdx-message v-if="completionError" type="error" :inline="true">{{ completionError }}</cdx-message>
          <!-- What removing or using a version did, with Undo (wish Olaf 13-11-2026). -->
          <undo-message :note="completionNote" />
          <!-- Earlier versions, one at a time, with their prompt: use one again (free, from
               the cache) or remove it, as with the descriptions (wish Olaf). -->
          <template v-if="completionHistory.length">
            <h4 class="cc-commons-kop">{{ t("completion.history", { n: completionHistory.length }) }}</h4>
            <version-carousel :items="completionHistory" item-key="sleutel" :label="t('completion.history_short')" :disabled="completing" :delete-all-from="5" @use="useCompletion" @delete="deleteCompletion" @delete-all="deleteAllCompletions">
              <template #default="{ item: entry }">
                <div class="cc-aanvulling-versie">
                  <img :src="`${base}/aangevuld.png?sleutel=${entry.sleutel}`" alt="" loading="lazy" @error="(e) => (e.target.style.visibility = 'hidden')" />
                  <div>
                    <em class="cc-klein">{{ entry.prompt }}</em>
                    <div class="cc-klein">{{ formatTime(entry.tijdstempel) }}<template v-if="entry.prompt_eigen"> · {{ t("completion.prompt_own") }}</template></div>
                  </div>
                </div>
              </template>
            </version-carousel>
          </template>
        </section>
      </cdx-tab>

      <!-- Not for a trashed object, which is only looked at (wish Olaf). -->
      <cdx-tab v-if="!inTrash" name="beschrijving" :label="t('describe.title')">
        <!-- Two sub-tabs (wish Olaf 13-11-2026): the description, and the suggestions for 'depicts'
             (P180), whose search words come from the description; searching is free. -->
        <cdx-tabs v-model:active="describeTab" class="cc-subtabs">
          <cdx-tab name="tekst" :label="t('describe.subtab_description')">
                <!--
                  One flow for the first and every later question:
                  1. the answer (or, before the first one, what you get), with its own actions;
                  2. the button that asks the AI, with the cost;
                  3. folded away: AI modifiers, earlier descriptions, model and cost.
                -->

                <!-- On the right the cut-out as the AI sees it (red frame, chosen space). On the left: with a
                     description, the description card and under both the ask block; without one, the ask block itself,
                     at the top, so the first step is the first thing you see (wish Olaf 2-12-2026). One ask block,
                     placed by the grid (cc-beschrijf-raster), not two copies. -->
                <div class="cc-concept-kop cc-beschrijf-raster" :class="{ 'cc-nog-geen-beschrijving': !description }">
                <div class="cc-concept-links">
                <!-- The answer. -->
                <!-- Block 1 of 3 (wish Olaf 1-12-2026): the answer as one card. Head: title and length
                     slider; body: the fields; foot: what you can do with it and what that did. -->
                <section v-if="description" class="cc-antwoord cc-beschrijving-kaart">
                  <!-- All four lengths come at once, as for the whole image: the slider (in the Beschrijving row)
                       shows another one, live and free (wish Olaf 17-11-2026). -->
                  <div class="cc-kaart-kop">
                    <!-- Which version this is, with its time (wish Olaf 2-12-2026): it is not in the earlier
                         descriptions until another one replaces it. -->
                    <div class="cc-kaart-titelblok">
                      <h4 class="cc-kaart-titel">{{ t("describe.subtab_description") }}</h4>
                      <p v-if="currentStamp" class="cc-klein cc-uitleg cc-huidige-versie">{{ currentStamp }}</p>
                    </div>
                  </div>
                  <dl class="cc-gegevens">
                    <dt>{{ t("describe.kind") }} <ai-badge v-if="!['gebruiker', 'vast'].includes(description.soort_door)" kind="soort" :model="description.model" /></dt>
                    <!-- The kind: chosen by the AI from the list, or by you (wish Olaf 5-12-2026): the pencil
                         opens the list of all kinds (also your own); the kinds before stay to go back to. -->
                    <dd class="cc-soort-veld">
                      <!-- The line stays while the picker is open below it: its pencil closes the picker again,
                           without choosing (wish Olaf 7-12-2026, as at Gegevens van deze afbeelding). -->
                      <span class="cc-soort-regel">
                        {{ kindLabel(description.soort).text }}<language-mark v-if="kindLabel(description.soort).lang" :lang="kindLabel(description.soort).lang" />
                        <!-- Chosen by hand: the same small hand as after a text changed by hand (wish Olaf 6-12-2026). -->
                        <hand-edited v-if="description.soort_door === 'gebruiker'" :what="t('describe.kind').toLocaleLowerCase(language)" words="describe.chosen_what" />
                        <!-- Fixed for the whole file in the list of kinds (wish Olaf 8-12-2026): a pin, not the AI's choice. -->
                        <span v-else-if="description.soort_door === 'vast'" v-tooltip="t('describe.kind_fixed')" class="cc-soort-vast-teken" tabindex="0" role="img" :aria-label="t('describe.kind_fixed')"><cdx-icon :icon="cdxIconPushPin" size="small" /></span>
                        <qid-link v-if="kindItem(description.soort)" class="cc-soort-q" :q="kindItem(description.soort)" />
                        <edit-pencil :label="t('describe.kind')" :disabled="busy" :open="kindEditing" @click="kindEditing = !kindEditing" />
                        <!-- In words, not an (i): the kind comes from the list of kinds (wish Olaf 6-12-2026). -->
                        {{ " · " }}<kinds-info :ref="keepKindsWindow" :mid="file.mid" :text="t('kinds.from_list')" />
                        <template v-if="!['gebruiker', 'vast'].includes(description.soort_door)"> · {{ t("describe.certainty") }}: {{ fixedValue("certainty", description.zekerheid) }}</template>
                      </span>
                      <div v-if="kindEditing" class="cc-soort-bewerken">
                        <!-- One field to search the list and to add a Wikidata item to it (wish Olaf 6-12-2026). -->
                        <kind-picker :selected="description.soort" :disabled="busy" @choose="chooseKind" @add="addAndChooseKind" />
                      </div>
                      <undo-message :note="kindNote" />
                      <!-- Folded (wish Olaf 6-12-2026); open right after you chose another kind. -->
                      <template v-if="kindHistory.length">
                        <version-carousel v-model:open="kindHistoryOpen" :title="t('kinds.history', { n: kindHistory.length })" :items="kindHistory" item-key="bewaard_op" :label="t('kinds.history_short')" :delete-all-from="5" :disabled="busy" @use="(entry) => chooseKind(entry.soort)" :kept="keptText" @delete="(entry) => partHistory.deleteOne(kindPart, entry)" @delete-all="partHistory.deleteAll(kindPart)">
                          <template #default="{ item }">
                            <version-value :text="kindLabel(item.soort).text" :meta="replacedMeta(item, 'kinds.by_user', 'kinds.by_ai')" />
                          </template>
                        </version-carousel>
                      </template>
                    </dd>
                    <!-- Each text has its own pencil: edit it in place, with Opslaan and Annuleren. -->
                    <template v-for="group in TEXT_GROUPS" :key="group.key">
                      <template v-if="group.always || group.fields.some((f) => description[f]) || editingGroup === group.key">
                        <dt>
                          {{ t(group.label) }}
                          <ai-badge v-if="group.ai" :kind="group.key" :model="description.model" :edited="group.fields.some((f) => aiEdited(f))" />
                        </dt>
                        <dd v-if="editingGroup === group.key" ref="editBox" class="cc-veld-bewerken">
                          <template v-for="field in group.fields" :key="field">
                            <!-- A label only for the NL/EN pairs; a single field has its label on the left. -->
                            <cdx-field :hide-label="group.fields.length === 1">
                              <template #label>{{ t(`describe.field_${field}`) }}</template>
                              <cdx-text-area v-if="group.long" v-model="fieldDraft[field]" :maxlength="LIMITS.long" :autosize="true" @keydown.esc.stop.prevent="cancelEditing" />
                              <cdx-text-input v-else v-model="fieldDraft[field]" :maxlength="LIMITS.long" @keydown.esc.stop.prevent="cancelEditing" @keydown.enter="saveEditing" /><char-count :text="fieldDraft[field]" :max="LIMITS.long" />
                            </cdx-field>
                          </template>
                          <div class="cc-knoppen">
                            <cdx-button action="progressive" weight="primary" :disabled="!fieldChanged" @click="saveEditing">{{ t("actions.save_short") }}</cdx-button>
                            <cdx-button @click="cancelEditing">{{ t("actions.cancel") }}</cdx-button>
                          </div>
                        </dd>
                        <dd v-else :class="{ 'cc-gelezen-tekst': group.read }">
                          <!-- The length slider right above the text it changes, not in the card's head (wish Olaf 6-12-2026). -->
                          <div v-if="group.key === 'beschrijving'" class="cc-termen-bron cc-object-lengte cc-lengte-bij-tekst">
                            <description-length v-model="descLevel" :disabled="busy || Boolean(editingGroup) || oneLength" prefix="objdetail" />
                          </div>
                          <!-- The description, all of it: no scroll bar, the box grows with the length (wish Olaf 1-12-2026). -->
                          <div v-if="group.key === 'beschrijving'" class="cc-lengte-tekst"><!-- A length that is not
                               there: said inside the box, so nothing moves (wish Olaf 17-11-2026). --><span v-if="lengthMissing" class="cc-uitleg cc-lengte-ontbreekt"><linked-text :text="lengthMissingText" :links="{ again: againLink(false) }" /><br /></span><!--
                               All lengths at once in one grid cell, only the chosen one visible: the box is as high as the
                               longest, so moving the slider changes the text at once, without jumping (wish Olaf 2-12-2026). --><span class="cc-lengtes"><span v-for="item in lengthTexts" :key="item.level" class="cc-lengte" :class="{ 'cc-lengte-verborgen': item.level !== shownLevel }" :aria-hidden="item.level !== shownLevel ? 'true' : undefined">{{ item.nl }}<br /><i>{{ item.en }}</i><!--
                               The pencil and the hand right after the text shown, as with the subject (wish Olaf 6-12-2026). --><template v-if="item.level === shownLevel"><edit-pencil :label="t(group.label)" :disabled="busy" @click="startEditing(group)" /><hand-edited v-if="groupEdited(group)" :what="editedWhat(group)" /></template></span></span></div>
                          <template v-else-if="group.fields.length === 2">{{ description[group.fields[0]] }}<br /><i>{{ description[group.fields[1]] }}</i></template>
                          <template v-else>{{ description[group.fields[0]] }}</template>
                          <!-- The pencil after the text: edit this field in place (the description has it inside its text). -->
                          <edit-pencil v-if="group.key !== 'beschrijving'" :label="t(group.label)" :disabled="busy" @click="startEditing(group)" />
                          <!-- Legible text read by the AI can also be removed with the bin. -->
                          <cdx-button
                            v-if="group.read"
                            weight="quiet"
                            size="small"
                            action="destructive"
                            :disabled="busy"
                            :aria-label="t('describe.remove_text')"
                            v-tooltip="t('describe.remove_text')"
                            @click="saveTexts({ [group.fields[0]]: '' }, group.key)"
                          >
                            <cdx-icon :icon="cdxIconTrash" size="small" />
                          </cdx-button>
                          <!-- Changed by hand: a small hand right after the text, its tooltip says what (wish Olaf 6-12-2026);
                               going back to the AI text is in the earlier versions under it. -->
                          <hand-edited v-if="group.key !== 'beschrijving' && groupEdited(group)" :what="editedWhat(group)" />
                          <!-- What the last change of this text did, with Undo, under it (wish Olaf 6-12-2026). -->
                          <undo-message :note="textNote(group.key)" />
                          <!-- Earlier descriptions, folded, right under the description (wish Olaf 6-12-2026: each history
                               under the text it is about); what deleting did, with Undo, right above the versions. -->
                          <!-- The Dutch and the English description each keep their own earlier versions (wish Olaf
                               9-12-2026), at the length they belong to; Eerdere beschrijvingen keeps the whole AI answers. -->
                          <template v-if="group.key === 'beschrijving'">
                            <template v-for="lang in LANGUAGE_PARTS" :key="lang">
                              <version-carousel v-if="textParts[lang].list().length" v-model:open="textHistoryOpen[lang]" :title="t(textParts[lang].texts, { n: textParts[lang].list().length })" :items="textParts[lang].list()" item-key="bewaard_op" :label="t(`${textParts[lang].texts}_short`)" :delete-all-from="5" :disabled="busy" @use="(entry) => useLanguageText(lang, entry)" :kept="textParts[lang].kept" @delete="(entry) => partHistory.deleteOne(textParts[lang], entry)" @delete-all="partHistory.deleteAll(textParts[lang])">
                                <template #default="{ item }">
                                  <version-value :text="item[textParts[lang].field]" :meta="languageMeta(item)" full />
                                </template>
                              </version-carousel>
                            </template>
                          </template>
                          <template v-if="group.key === 'beschrijving'">
                            <undo-message :note="historyNote" />
                            <version-carousel v-model:open="openHistory" :title="t('describe.history', { n: history.length })" :items="history" item-key="versie" :label="t('describe.history_short')" :disabled="busy" :delete-all-from="5" :kept="keptAnswer" @use="restoreDescription" @delete="deleteVersion" @delete-all="deleteAllVersions">
                          <template #default="{ item: entry }">
                            <version-entry v-model:open="expanded[entry.versie]" :title="fullText(entry)" :meta="historyMeta(entry)">
                              <!-- The description as under the subject and the kind (VersionValue.vue): Dutch, English in
                                   italics; without the subject, which has earlier versions of its own (wish Olaf 6-12-2026).
                                   The text read in the image keeps its label: it is another field. -->
                              <!-- Without the text read in and around the image: it has earlier versions of its own,
                                   under that text (wish Olaf 9-12-2026). -->
                              <version-value :text="entryText(entry, 'nl')" :second="entryText(entry, 'en')" />
                            </version-entry>
                          </template>
                            </version-carousel>
                          </template>
                          <!-- Earlier versions of this text, folded, right under it, like the earlier kinds (wish Olaf 6-12-2026). -->
                          <version-carousel v-if="textParts[group.key]?.list().length" v-model:open="textHistoryOpen[group.key]" :title="t(`${textParts[group.key].texts}`, { n: textParts[group.key].list().length })" :items="textParts[group.key].list()" item-key="bewaard_op" :label="t(`${textParts[group.key].texts}_short`)" :delete-all-from="5" :disabled="busy" @use="(entry) => useText(group, entry)" :kept="textParts[group.key].kept" @delete="(entry) => partHistory.deleteOne(textParts[group.key], entry)" @delete-all="partHistory.deleteAll(textParts[group.key])">
                            <template #default="{ item }">
                              <version-value :text="item[group.fields[0]]" :second="item[group.fields[1]]" :meta="replacedMeta(item, 'describe.text_by_hand', 'describe.text_by_ai')" full />
                            </template>
                          </version-carousel>
                        </dd>
                      </template>
                    </template>
                  </dl>

                  <!-- The foot: what you can do with this answer (remove it; going back to the AI text is under each text), and
                     under it what the last change did, with Undo (wish Olaf 13-11-2026). -->
                  <div class="cc-kaart-voet">
                    <div class="cc-knoppen cc-tekst-acties">
                      <cdx-button class="cc-rechts-uitlijnen" size="small" weight="quiet" action="destructive" :disabled="busy" @click="removeDescription">
                        <cdx-icon :icon="cdxIconTrash" size="small" /> {{ t("describe.remove") }}
                      </cdx-button>
                    </div>
                    <undo-message :note="describeNote" />
                  </div>
                </section>
                <!-- With no description (e.g. just removed): the message, with Undo, under the intro. -->
                <undo-message v-if="!description" :note="describeNote" />
                </div>
                <!-- The image moves to the AI modifiers while they are open, beside the slider (see glidePreview). -->
                <cutout-preview v-if="!previewInModifiers" class="cc-ai-voorbeeld" :src="modelInputUrl" :caption="t('describe.model_sees')" :large="largeInputUrl" :lightbox-title="name" :texts="readTexts" @save-text="saveTexts({ [$event.key]: $event.value })" />


                <!-- Block 2 of 3: the next question to the AI, with its steering and the button. -->
                <section ref="askCard" class="cc-vraag-kaart">
                <h4 class="cc-kaart-titel">{{ t(description ? "describe.block_again" : "describe.block_first") }}</h4>
                <!-- What this is for, depending on the moment (wish Olaf 2-12-2026): the first time what the AI
                     will do (and the caption that goes along); after an answer, how to get a better one. -->
                <template v-if="!description">
                  <!-- What you get, one bullet each (wish Olaf 3-12-2026). -->
                  <div class="cc-uitleg">
                    {{ t("describe.intro") }}
                    <ul class="cc-uitleg-lijst">
                      <li v-for="key in INTRO_ITEMS" :key="key">
                        <!-- "list of kinds" itself opens the list of all kinds (wish Olaf 5-12-2026). -->
                        <linked-text :text="t(key)" :links="{ list: true }"><template #link><kinds-info :ref="keepKindsWindow" :mid="file.mid" :text="t('kinds.link')" /></template></linked-text>
                        <!-- The kind fixed for this file wins over the AI (wish Olaf 8-12-2026): said right under
                             the bullet for the kind, before you pay. -->
                        <span v-if="key === 'describe.intro_kind' && fixedKindName" class="cc-soort-vast-melding"><cdx-icon :icon="cdxIconPushPin" size="small" /><span><linked-text :text="t('describe.intro_fixed', { name: fixedKindName })" :links="{ list: { href: '#', label: t('kinds.link'), onClick: () => kindsWindow?.show() } }" /></span></span>
                      </li>
                    </ul>
                    {{ t("describe.intro_after") }}
                  </div>
                  <p v-if="object.bijschrift?.tekst" class="cc-uitleg">
                    {{ t("magnifier.caption") }}: <strong>{{ object.bijschrift.tekst }}</strong> — {{ t("describe.caption_goes_along") }}
                  </p>
                </template>
                <!-- The names in it are links: they point at that setting or at the button (wish Olaf 6-12-2026). -->
                <p v-else class="cc-uitleg"><linked-text :text="t('describe.intro_modifiers')" :links="{ hint: steerLink('hint'), margin: steerLink('margin'), again: againLink(true) }" /></p>
                <!-- Ask the AI first, with its steering folded under the button (wish Olaf 1-12-2026); the first time it is the main action. -->
                <!-- The button and, beside it, what the question goes with (two columns, wish Olaf 2-12-2026). -->
                <div class="cc-vraag-rij">
                <div ref="askButton" class="cc-vraag-knop">
                  <cdx-button action="progressive" :weight="description ? 'normal' : 'primary'" :disabled="busy || promptChanged" @click="describe(Boolean(description))">
                    {{ description ? t("describe.again") : t("describe.ask") }}
                  </cdx-button>
                </div>
                <!-- What the next question goes with, one setting per line (wish Olaf 2-12-2026); each name is
                     a link that opens AI steering at that setting (goToSteer). -->
                <div class="cc-klein cc-stuur-samenvatting">
                  {{ t("describe.steer_list_intro") }}
                  <!-- A table of two columns: the setting (a link) and its value (wish Olaf 2-12-2026). -->
                  <table class="cc-stuur-tabel">
                    <tbody>
                      <tr v-for="item in steerList" :key="item.key">
                        <th scope="row"><button type="button" class="cc-link" v-tooltip="t('describe.steer_go')" @click="goToSteer(item.key)"><em-text :text="item.label" /></button></th>
                        <td>{{ item.value }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                </div>
                <div v-if="busy" class="cc-bezig" role="status">
                  <cdx-progress-bar :inline="true" :aria-label="t('describe.busy', { seconds })" />
                  <p class="cc-klein">{{ t("describe.busy", { seconds }) }}</p>
                </div>
                <!-- 2. AI steering of the next question: hint, length, the space around the cut-out, and at
                     the bottom (folded) the prompt itself (wish Olaf 13-11-2026). -->
                <cdx-accordion v-model="openModifiers" class="cc-beschrijving-blok cc-ai-bijsturing" @cc-closing="previewInModifiers = false">
                  <template #title>{{ t("describe.modifiers") }}</template>
                  <!-- The five ways to steer, numbered in the sentence, each a link to its part (wish Olaf 8-12-2026). -->
                  <p class="cc-klein"><linked-text :text="t(description ? 'describe.modifiers_help' : 'describe.modifiers_help_first')" :links="modifierLinks()" /></p>
                  <!-- The other words SAM found it with go along in the prompt (wish Olaf 13-11-2026). -->
                  <p v-if="alsoFoundText && !promptInfo?.eigen" class="cc-klein cc-ook-mee">{{ t("describe.also_found_goes", { words: alsoFoundText }) }}</p>
                  <div class="cc-concept-kop cc-ai-sturing">
                    <div class="cc-concept-links">
                      <!-- An optional hint, e.g. "only the boy"; not the caption, not for Commons. -->
                      <cdx-field class="cc-aanwijzing" data-steer="hint">
                        <template #label>{{ t("describe.hint") }} <field-info topic="hint_info" :values="{ max: LIMITS.hint }" /></template>
                        <!-- The explanation under the heading, as Codex does with a description (wish Olaf 2-12-2026). -->
                        <template #description>{{ t("describe.hint_help") }}</template>
                        <cdx-text-input clearable v-model="hint" :placeholder="t('describe.hint_placeholder')" :maxlength="LIMITS.hint" @keydown.enter="describe(Boolean(description))" /><char-count :text="hint" :max="LIMITS.hint" />
                      </cdx-field>
                      <!-- How many search terms for 'depicts', and how hard the AI thinks: as for the whole
                           image (wish Olaf 17-11-2026). -->
                      <detail-slider v-model="termLevel" :disabled="busy" :levels="TERM_LEVELS" prefix="objterms" data-steer="terms" />
                      <cdx-field class="cc-denkniveau" :is-fieldset="true" data-steer="effort">
                        <template #label>{{ t("pagedescribe.effort_label") }} <field-info topic="effort_info" /></template>
                        <template #description>{{ t("pagedescribe.effort_help") }}</template>
                        <cdx-radio v-for="level in EFFORTS" :key="level" v-model="effort" name="cc-object-redeneren" :input-value="level" :disabled="busy">
                          {{ t(`pagedescribe.effort_${level}`) }}
                        </cdx-radio>
                      </cdx-field>
                      <label class="cc-marge" data-steer="margin">
                        <span>{{ t("describe.margin", { pct: Math.round(margin * 100) }) }}</span>
                        <input v-model.number="margin" type="range" min="0" max="1" step="0.05" :aria-label="t('describe.margin_label')" />
                        <span class="cc-klein"><em-text :text="t(description ? 'describe.margin_help' : 'describe.margin_help_first')" /></span>
                      </label>
                    </div>
                    <cutout-preview v-if="previewInModifiers" class="cc-ai-voorbeeld" :src="modelInputUrl" :caption="t('describe.model_sees')" :large="largeInputUrl" :lightbox-title="name" :texts="readTexts" @save-text="saveTexts({ [$event.key]: $event.value })" />
                  </div>
                  <!-- The prompt of the next question, inside AI steering and folded itself (wish Olaf 13-11-2026):
                       a pencil to write your own, Save, back to the app's prompt, your earlier prompts. -->
                  <cdx-accordion v-model="openPrompt" class="cc-beschrijving-blok cc-prompt-uitklap cc-ai-bijsturing-deel" data-steer="prompt">
                    <template #title>{{ t("pagedescribe.prompt_title") }}</template>
                    <template #description>{{ promptLine(t, promptInfo, formatTime) }}</template>
                  <!-- As for the whole image (wish Olaf 2-12-2026): the prompt that goes, straight in a field to
                       edit; Save when changed, Undo the change, or back to the app's prompt. -->
                  <p class="cc-uitleg"><em-text :text="t('describe.prompt_help')" /> <field-info topic="describe.prompt_help_info" /></p>
                  <cdx-text-area v-model="ownDraft" :maxlength="LIMITS.long" :rows="12" class="cc-eigen-prompt-veld" :disabled="!promptInfo" :aria-label="t('pagedescribe.prompt_title')" /><char-count :text="ownDraft" :max="LIMITS.long" />
                  <!-- Your short description of it, kept with it and shown in the earlier prompts (wish Olaf 2-12-2026). -->
                  <prompt-label-field v-model="ownLabel" :disabled="!labelEditable" />
                  <div class="cc-knoppen cc-pagina-prompt-acties">
                    <cdx-button action="progressive" :disabled="!promptChanged || !ownDraft.trim()" @click="saveOwnPrompt">{{ t("describe.prompt_save") }}</cdx-button>
                    <button v-if="promptChanged" type="button" class="cc-link" @click="undoPromptChange">{{ t("pagedescribe.prompt_undo") }}</button>
                    <back-to-default v-else-if="promptInfo?.eigen" @click="resetOwnPrompt">{{ t("describe.prompt_back") }}</back-to-default>
                  </div>
                  <p v-if="promptChanged" class="cc-klein cc-pagina-prompt-let-op">{{ t("describe.prompt_unsaved") }}</p>
                  <!-- A group: the part the app adds itself to its prompt (7.4), inside the one AI prompt row
                       (wish Olaf, 8-11-2026); greyed out while your own prompt replaces it. -->
                  <div v-if="groupNames" class="cc-groep-deel" data-steer="group" :class="{ 'cc-groep-deel-uit': promptInfo?.eigen }">
                    <p class="cc-klein"><strong>{{ t("describe.group_part") }}</strong></p>
                    <!-- On: the AI looks at the members only (with space around: the surroundings as context). -->
                    <cdx-toggle-switch v-model="groupOnly" class="cc-groep-schakelaar" :disabled="promptInfo?.eigen">{{ t("describe.group_only") }}</cdx-toggle-switch>
                    <template v-if="groupOnly">
                    <em>{{ groupFocus[0] }}<span class="cc-groep-pillen"><cdx-info-chip v-for="(member, i) in groupMemberNames" :key="i">{{ member }}</cdx-info-chip></span>{{ groupFocus[1] }}</em>
                    <!-- What the members were described as before, alone: goes along as context. -->
                    <template v-if="groupContext.length">
                      <br /><em>{{ t("describe.group_context") }}</em>
                      <ul class="cc-groep-context">
                        <li v-for="(member, i) in groupContext" :key="i">
                          <cdx-info-chip>{{ member.name }}</cdx-info-chip> <em>{{ member.text }}</em>
                          <em v-if="member.inText"> {{ t("describe.group_context_in") }}: “{{ member.inText }}”.</em>
                          <em v-if="member.around"> {{ t("describe.group_context_around") }}: “{{ member.around }}”.</em>
                        </li>
                      </ul>
                    </template>
                    </template>
                    <span v-else class="cc-uitleg">{{ t("describe.group_off") }}</span>
                    <p class="cc-uitleg">{{ promptInfo?.eigen ? t("describe.prompt_own_group") : t("describe.group_prompt_help") }}</p>
                  </div>
                  <cdx-message v-if="ownPromptError" type="error" :inline="true">{{ ownPromptError }}</cdx-message>
                  <undo-message :note="promptNote" />
                  <!-- Your earlier prompts, one at a time: use one again or remove it (free). -->
                  <template v-if="promptInfo?.geschiedenis?.length">
                    <h4 class="cc-commons-kop">{{ t("describe.prompt_history", { n: promptInfo.geschiedenis.length }) }}</h4>
                    <version-carousel :items="promptInfo.geschiedenis" item-key="bewaard_op" :label="t('describe.prompt_history_short')" :delete-all-from="5" @use="useOwnPrompt" @delete="deleteOwnPrompt" @delete-all="deleteAllOwnPrompts">
                      <template #default="{ item: entry }">
                        <div>
                          <strong v-if="entry.label" class="cc-prompt-label-tekst">{{ entry.label }}</strong>
                          <pre class="cc-prompt-tekst cc-prompt-kort">{{ entry.tekst }}</pre>
                          <div class="cc-klein">{{ formatTime(entry.bewaard_op) }}</div>
                        </div>
                      </template>
                    </version-carousel>
                  </template>
                  </cdx-accordion>
                </cdx-accordion>

                </section>

                  <!-- Block 3 of 3 (in the grid, as wide as the ask block, wish Olaf 8-12-2026): background, folded: the current description's model and cost (the earlier descriptions are under the description). -->
                  <section v-if="plan || description" class="cc-achtergrond">
                  <h4 class="cc-kaart-titel">{{ t("describe.block_background") }}</h4>
                  <!-- 3b. The current description first (wish Olaf 2-12-2026): which model, why, what its AI answer
                       cost, and how far to trust it; the earlier ones come after it. -->
                  <cdx-accordion v-if="plan || description" class="cc-beschrijving-blok">
                    <template #title>{{ t(description ? "describe.model_block_current" : "describe.model_block") }}</template>
                    <template #description>{{ (description || plan).model }}</template>
                    <!-- One line each (no empty first line): the question's group and hint, when and what the AI
                         answer cost, and after that why this model (wish Olaf 2-12-2026). -->
                    <div class="cc-klein cc-model-regels">
                      <span v-if="description?.alleen_naar">{{ t("describe.group_used", { members: description.alleen_naar }) }}</span>
                      <span v-if="description?.aanwijzing">{{ t("describe.hint_used", { hint: description.aanwijzing }) }}</span>
                      <span v-for="(line, k) in costLines" :key="k">
                        <linked-text :text="line" :links="costLinks" />
                      </span>
                      <span v-if="modelReason">
                        <linked-text :text="modelReason" :links="reasonLinks" />
                      </span>
                    </div>
                    <p class="cc-klein cc-waarschuwing">{{ t("describe.caution") }}</p>
                  </cdx-accordion>

                  </section>
                </div>

          </cdx-tab>
          <cdx-tab name="beeldtaf" :label="t('describe.suggestions_tab')">
                <!-- Three functional blocks, each in its own box with its own head (wish Olaf 6-12-2026):
                     the proposals (the main thing), asking for search terms again, and adding an item yourself. -->
                <section class="cc-blok">
                  <!-- The cut-out itself on the right of the head, as in the Commons concept (wish Olaf 10-12-2026):
                       a picture to look at while choosing items. -->
                  <div class="cc-concept-kop cc-beeldtaf-kop">
                  <div>
                  <h3 class="cc-blok-kop">
                    <!-- "Beeldt af (P180)" in italic with a capital, as everywhere (wish Olaf 2-12-2026). -->
                    <em-text :text="t('describe.suggestions')" /> <em>(<a :href="wikidataUrl('P180')" target="_blank" rel="noopener">P180</a>)</em>
                    <!-- One AI mark for all proposals, not one per row (wish Olaf 17-11-2026). -->
                    <ai-badge kind="beeldtaf" />
                  </h3>
                  <!-- Without a description yet only the name of the cut-out gives proposals, so the text says only
                       that, with a link to have it described (wish Olaf 6-12-2026). With one,
                       "the extensive description" leads to it: the Description tab, the slider on its longest
                       length (free: all lengths came in one answer), the text pointed at (wish Olaf 6-12-2026). -->
                  <p class="cc-uitleg">
                    <linked-text :text="t(description ? 'describe.suggestions_help' : 'describe.suggestions_help_undescribed')" :links="{ long: { href: describeTabUrl, label: t(description ? 'describe.long_description' : 'describe.describe_first'), onClick: showLongDescription } }" />
                    <field-info topic="describe.suggestions_help_info" />
                  </p>
                  </div>
                  <cutout-preview :src="cutoutPreviewUrl" :caption="t('describe.cutout_here')" :large="`${base}/uitsnede.${object.masker ? 'png' : 'jpg'}`" :lightbox-title="name" />
                  </div>
                  <!-- Ready-made proposals, as for the whole image (wish Olaf 17-11-2026): from the name of
                       the cut-out, an item it has, and the AI description (also what its longest length
                       names), each already looked up on Wikidata, with the item's image. A tick puts the
                       item in 'depicts' of the Commons concept at once; untick takes it out. -->
                  <busy-note v-if="resolvingProposals" :message="t('original.resolving')" />
                  <p v-else-if="!shownProposals.length" class="cc-uitleg">{{ t("describe.proposals_none") }}</p>
                  <template v-if="shownProposals.length">
                    <div class="cc-sdc-rij cc-sdc-rij-nieuw cc-sdc-tabelkop cc-klein cc-met-herkomst">
                      <span></span><span></span>
                      <span>{{ t("original.col_item") }}</span>
                      <span>{{ t("original.col_q") }}</span>
                      <span>{{ t("original.col_description") }}</span>
                      <span>{{ t("describe.col_origin") }} <field-info topic="describe.origin_info" /></span>
                      <span></span>
                    </div>
                    <!-- Under the column heads, right above the tick boxes (wish Olaf 6-12-2026). -->
                    <tick-links
                      class="cc-klein cc-sdc-selectie"
                      :count="shownProposals.length"
                      :checked="shownProposals.filter((row) => row.checked).length"
                      @all="shownProposals.forEach((row) => (row.checked = true))"
                      @none="shownProposals.forEach((row) => (row.checked = false))"
                      @invert="shownProposals.forEach((row) => (row.checked = !row.checked))"
                    />
                    <ul class="cc-sdc-items cc-met-herkomst">
                      <original-row v-for="row in shownProposals" :key="row.key" v-bind="proposalProps(row)" :ai="row.ai" changeable v-on="proposalEvents(row)">
                        <!-- Where it comes from, in a column on the right, one line per source; "Beeldt af" and
                             "Commons" are links (wish Olaf 10-12-2026). -->
                        <template #origin>
                          <span v-for="b in row.bronnen" :key="b" class="cc-origineel-bron cc-herkomst-regel">
                            <linked-text :text="originText(row, b)" :links="originLinks" />
                          </span>
                        </template>
                      </original-row>
                    </ul>
                  </template>
                  <undo-message :note="proposalNote" />
                </section>
                <section v-if="description" class="cc-blok cc-blok-klein">
                  <h4 class="cc-blok-kop">{{ t("describe.terms_box") }}</h4>
                  <!-- Search terms from the description that is there, without the image (paid, cheaper than
                       describing anew), with the same level of detail as in AI steering (wish Olaf 17-11-2026). -->
                  <div class="cc-termen-bron cc-object-termen">
                    <detail-slider v-model="termLevel" :disabled="busy || termsBusy" :levels="TERM_LEVELS" prefix="objterms" compact />
                    <div class="cc-termen-knoppen">
                      <cdx-button action="progressive" weight="normal" size="small" :disabled="busy || termsBusy" @click="termsFromDescription">
                        {{ t("describe.terms_from_text") }}
                      </cdx-button>
                    </div>
                    <busy-note v-if="termsBusy" :message="t('describe.terms_busy')" />
                    <p class="cc-uitleg cc-termen-uitleg"><em-text :text="t('describe.terms_from_text_help')" /></p>
                  </div>
                </section>
                <section class="cc-blok cc-blok-klein">
                  <h4 class="cc-blok-kop">{{ t("describe.own_item_box") }}</h4>
                  <p class="cc-uitleg"><em-text :text="t('describe.own_item_help')" /></p>
                  <!-- Search Wikidata yourself (free, only reading), with the shared search field: choosing
                       an item adds it to 'beeldt af' and to the proposals. A new one per object, so nothing of
                       the previous stays. No images: they load too slowly here (wish Olaf 6-12-2026). -->
                  <wikidata-lookup :key="object.id" class="cc-wikidata-zoek" :placeholder="t('describe.search_placeholder')" :label="plainText(t('describe.search_label'))" @select="addDepicts" />
                </section>
                <item-zoom :zoom="zoom" />
          </cdx-tab>
        </cdx-tabs>
      </cdx-tab>

      <cdx-tab v-if="!inTrash" name="commons" :label="t('concept.tab')">
        <concept-editor ref="editor" :mid="file.mid" :n="n" :object-id="object.id" :object="object" :file-title="file.titel" @texts-changed="emit('changed', $event)" @format="(format) => (view = format)" />
      </cdx-tab>
    </cdx-tabs>
    <cdx-message v-if="error" type="error" :inline="true">{{ error }}</cdx-message>
  </cdx-dialog>
</template>

<script setup>
import CommonsFileLink from "./CommonsFileLink.vue";
import BackToDefault from "./BackToDefault.vue";
import { usePromptActions } from "../prompt.js";
import { useDebounce } from "../timing.js";
import { wikidataUrl } from "../wikidata.js";
import LinkedText from "./LinkedText.vue";
import HandEdited from "./HandEdited.vue";
import VersionValue from "./VersionValue.vue";
import { plainText } from "../emphasis.js";
import { pointTo } from "../point-to.js";
import SidePanes from "./SidePanes.vue";
import EmText from "./EmText.vue";
import FieldInfo from "./FieldInfo.vue";
import { LIMITS } from "../limits.js";
import CharCount from "./CharCount.vue";
import { isPlaceholderTerm } from "../class-colors.js";
import { computed, inject, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";
import { CdxAccordion, CdxButton, CdxDialog, CdxField, CdxIcon, CdxInfoChip, CdxMessage, CdxProgressBar, CdxRadio, CdxTab, CdxTabs, CdxTextArea, CdxTextInput, CdxToggleButtonGroup, CdxToggleSwitch } from "@wikimedia/codex";
import { cdxIconClose, cdxIconDownload, cdxIconLinkExternal, cdxIconNext, cdxIconPrevious, cdxIconPushPin, cdxIconTrash } from "@wikimedia/codex-icons";
import { API, del, errorText, get, objectPath, patch, post, put, withBusy } from "../api.js";
import { answerConfirm, askConfirm, askRemoval, confirmDeleteAllVersions, confirmDeleteVersion } from "../confirm.js";
import { formatStamp, money, useT } from "../i18n.js";
import { cleanText } from "../text.js";
import VersionCarousel from "./VersionCarousel.vue";
import VersionEntry from "./VersionEntry.vue";
import EditPencil from "./EditPencil.vue";
import DescriptionLength from "./DescriptionLength.vue";
import { readStored, writeStored } from "../storage.js";
import BusyNote from "./BusyNote.vue";
import ZoomImage from "./ZoomImage.vue";
import SavedLabel from "./SavedLabel.vue";
import AlsoFoundAs from "./AlsoFoundAs.vue";
import NoticeList from "./NoticeList.vue";
import UndoMessage from "./UndoMessage.vue";
import { descriptionVersion, promptLine, removeVersions, useUndoMessage, versionDeleteQuestion, versionWhen, versionBack } from "../undo.js";
import PromptLabelField from "./PromptLabelField.vue";
import { movableDialog } from "../movable.js";
import { commonsFileUrl, fileName, itemVia, magnifierTabUrl, objectName, savedLabel, sourceLabel } from "../state.js";
import QidLink from "./QidLink.vue";
import KindsInfo from "./KindsInfo.vue";
import KindPicker from "./KindPicker.vue";
import LanguageMark from "./LanguageMark.vue";
import { addKind, fixedKind, kindItem, kindName, loadFixedKind, removeKind, useKinds } from "../kinds.js";
import { describeRows, mergeByItem, resolveTerms } from "../proposals.js";
import WikidataLookup from "./WikidataLookup.vue";
import DetailSlider from "./DetailSlider.vue";
import { useItemZoom } from "../zoom.js";
import ItemZoom from "./ItemZoom.vue";
import OriginalRow from "./OriginalRow.vue";
import TickLinks from "./TickLinks.vue";
import { fitToText } from "../autosize.js";
import AiBadge from "./AiBadge.vue";
import ConceptEditor from "./ConceptEditor.vue";
import CutoutPreview from "./CutoutPreview.vue";
import RetentionInfo from "./RetentionInfo.vue";

const props = defineProps({
  // Notices about actions asked here (the shape from SAM), shown in the magnifier.
  notices: { type: Array, default: () => [] },
  open: { type: Boolean, default: false },
  file: { type: Object, required: true },
  n: { type: Number, required: true },
  object: { type: Object, required: true },
  // Where this object is in the list: {index (1-based), total}.
  position: { type: Object, default: () => ({ index: 1, total: 1 }) },
  // The name as the list shows it ("boom 2"), for the title only.
  listName: { type: String, default: "" },
  // The page the object is on ({breedte, hoogte, afbeelding_url}, as for the main viewer): the
  // cut-out tab shows the whole image beside the cut-out. Without it, only the cut-out.
  page: { type: Object, default: null },
  // The tab to open on (its name here: aangevuld, beschrijving, commons; from the address or the
  // eye on the Objects page), and for "Wat staat hierop?" the sub-tab (tekst, beeldtaf); "" for the first.
  startTab: { type: String, default: "" },
  startSubtab: { type: String, default: "" },
  // The object is in the trash (opened from the trash on the Objects page): no trash button.
  inTrash: { type: Boolean, default: false },
  // A new shape is being asked (paid): its button waits, so a second click asks nothing.
  refineBusy: { type: Boolean, default: false },
  // The AI is making the transparent PNG of this rectangle: the blue bar under the button.
  shapeBusy: { type: Boolean, default: false },
  // The page can show "Uit Commons > Beeldt af" (the image page): the link there closes this window
  // and goes to it; elsewhere it opens Depicts on Commons.
  canShowDepicts: { type: Boolean, default: false },
});
const emit = defineEmits(["update:open", "changed", "trashed", "refine", "step", "dismiss-notice", "tabs", "show-depicts"]);

// ← and → go to the previous and next object, except while typing or on a slider.
function onStepKey(event) {
  if (!props.open || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
  if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
  const target = event.target;
  if (target?.closest?.("input, textarea, select, [contenteditable='true'], [role='slider'], [role='tab'], [role='tablist']")) return;
  event.preventDefault();
  step(event.key === "ArrowLeft" ? -1 : 1);
}
onMounted(() => window.addEventListener("keydown", onStepKey));
const t = useT();
// What the AI description gives you, shown as a list before the first description.
const INTRO_ITEMS = ["describe.intro_kind", "describe.intro_subject", "describe.intro_text", "describe.intro_terms"];
const language = inject("language", "nl");
const config = inject("config");
// The tab asked for, when this object has it (a trashed object only has the cut-out).
function startingTab() {
  const asked = props.startTab;
  if (asked === "aangevuld" && props.object.aangevuld) return "aangevuld";
  if ((asked === "beschrijving" || asked === "commons") && !props.inTrash) return asked;
  return "uitsnede";
}
const tab = ref(startingTab());
// The sub-tab of "Wat staat hierop?": the description first, also for every next object.
const describeTab = ref(props.startSubtab === "beeldtaf" ? "beeldtaf" : "tekst");
watch(() => [props.startTab, props.startSubtab, props.open], () => {
  if (props.open && props.startTab) tab.value = startingTab();
  if (props.open && props.startSubtab) describeTab.value = props.startSubtab === "beeldtaf" ? "beeldtaf" : "tekst";
});
// The page keeps the open tab in its address (wish Olaf 2-12-2026: every tab its own URL).
watch([tab, describeTab], ([now, sub]) => emit("tabs", { tab: now, subtab: sub }), { immediate: true });
// The link "Wat staat hierop?" in the explanation under the caption: a real link to that tab (its
// address), which inside the window just switches to it.
const describeTabUrl = computed(() => magnifierTabUrl(props.object.id, "beschrijving"));
function showDescribeTab() {
  tab.value = "beschrijving";
  describeTab.value = "tekst";
}
// From "Beeldt af": the extensive description itself (the longest length, free), pointed at; without
// a description yet, the card to have it described.
async function showLongDescription() {
  showDescribeTab();
  if (description.value && !oneLength.value) descLevel.value = "uitgebreid";
  await nextTick();
  const text = askCard.value?.closest(".cdx-tab")?.querySelector(".cc-lengte-tekst")?.closest("dd");
  pointTo(description.value && text ? text : askCard.value);
}
const caption = ref(props.object.bijschrift?.tekst || "");
const savedInfo = computed(() => savedLabel(props.object, t, language));
const plan = ref(null);
const busy = ref(false);
const seconds = ref(0);
let ticker = null;
const error = ref("");
// The hint for the next "Ask again" (sent once, then cleared).
const hint = ref("");
// Folded away until wanted: the AI modifiers and the earlier descriptions.
const openModifiers = ref(false);
const openPrompt = ref(false);
// The words "Also found as" (as the server puts them in the prompt, also_found in beschrijving.py):
// the English word searched, with its highest certainty, not its own term, no clicks or boxes.
const alsoFoundText = computed(() => {
  const obj = props.object || {};
  if (obj.bron === "groep" || obj.groep) return "";
  const own = new Set([obj.zoekterm, obj.label].map((w) => String(w || "").trim().toLowerCase()));
  const words = new Map();
  for (const entry of obj.ook || []) {
    const word = String(entry.label || entry.zoekterm || "").split(/\s+/).filter(Boolean).join(" ");
    const key = word.toLowerCase();
    if (!word || own.has(key) || isPlaceholderTerm(key) || key === "regio") continue;
    const score = entry.score;
    if (!words.has(key) || (score != null && (words.get(key).score == null || score > words.get(key).score))) words.set(key, { word, score });
  }
  return [...words.values()].map(({ word, score }) => (score != null ? `${word} (${Math.round(score * 100)}%)` : word)).join(", ");
});
const openHistory = ref(false);

// Where the preview sits: beside the slider while the AI modifiers are open.
// It moves as soon as they start to open or close (the fold itself is
// animated by accordion-motion.js), and glides there: a copy flies from the
// old place to the new one, above everything, so the folding content does not
// clip it (FLIP: measure before and after, animate the difference).
const previewInModifiers = ref(false);
watch(openModifiers, (open) => {
  previewInModifiers.value = open;
});
function visiblePreview() {
  return [...document.querySelectorAll(".cc-vergroter .cc-ai-voorbeeld")].find((el) => el.offsetParent);
}
let previewBefore = null;
watch(previewInModifiers, () => (previewBefore = visiblePreview()?.getBoundingClientRect() || null), { flush: "pre" });
watch(previewInModifiers, async () => {
  await nextTick();
  const el = visiblePreview();
  if (!el || !previewBefore || window.matchMedia?.("(prefers-reduced-motion: reduce)").matches) return;
  // Measured after the accordion has started to open, so the target is known.
  await new Promise((resolve) => requestAnimationFrame(resolve));
  const after = el.getBoundingClientRect();
  const flyer = el.cloneNode(true);
  Object.assign(flyer.style, {
    position: "fixed", left: `${previewBefore.left}px`, top: `${previewBefore.top}px`, width: `${after.width}px`,
    margin: "0", zIndex: "1000", pointerEvents: "none",
  });
  document.body.appendChild(flyer);
  el.style.visibility = "hidden";
  const move = flyer.animate(
    [{ transform: "translate(0, 0)" }, { transform: `translate(${after.left - previewBefore.left}px, ${after.top - previewBefore.top}px)` }],
    { duration: 600, easing: "cubic-bezier(0.65, 0, 0.35, 1)" } // speeds up, then slows down
  );
  move.onfinish = move.oncancel = () => {
    el.style.visibility = "";
    flyer.remove();
  };
});
// A group (7.4): its members by the names of the list, e.g. "cardboard box and Boy in white sailor suit with box".
const groupMemberNames = computed(() => (props.object.groep?.leden || []).map((m) => objectName(m, language, t)));
// The members' earlier descriptions that go along with the question (in English, as sent).
const groupContext = computed(() =>
  (props.object.groep?.leden || [])
    .filter((m) => m.beschrijving?.beschrijving_en)
    .map((m) => ({ name: objectName(m, language, t), text: m.beschrijving.beschrijving_en, inText: m.beschrijving.tekst_in_beeld, around: m.beschrijving.tekst_rond_beeld }))
);
// The text around the members, which are shown as pills in between.
// With space around the cut-out, the sentence lets the AI use the surroundings as context (as the server does).
const groupFocus = computed(() =>
  [...t(margin.value > 0 ? "describe.group_focus_context" : "describe.group_focus", { names: "@@names@@" }).split("@@names@@"), ""].slice(0, 2)
);
// "Only these objects": switched off, the group is described as a plain cut-out.
const groupOnly = ref(true);
const groupNames = computed(() => {
  const names = groupMemberNames.value;
  if (!names.length) return "";
  return names.length === 1 ? names[0] : `${names.slice(0, -1).join(", ")} ${t("describe.and")} ${names[names.length - 1]}`;
});
// How much of the surroundings the AI sees, as a share of the box on every
// side (0-1): what the last description used, else 25 %.
const DEFAULT_MARGIN = 0.25;
const margin = ref(props.object.beschrijving?.marge ?? DEFAULT_MARGIN);
// Which length of the description is shown (the same stops as for the whole image): that of the
// description, else the last one chosen in this browser. The AI makes all four at once.
const OBJ_DESC_KEY = "cc-object-beschrijvingsniveau";
const descLevel = ref(props.object.beschrijving?.beschrijvingsniveau || readStored(OBJ_DESC_KEY, "normaal"));
// How many search terms for 'depicts' the AI gives (as for the whole image) and how hard it thinks:
// what the last answer used, else "normaal"; the effort the app's setting, else low.
const TERM_LEVELS = ["hoofdonderwerp", "hoofdzaken", "normaal", "details"];
const EFFORTS = ["low", "medium", "high"];
const termLevel = ref(props.object.beschrijving?.detailniveau || "normaal");
const chosenEffort = ref(null);
const effort = computed({
  get: () => chosenEffort.value || (EFFORTS.includes(plan.value?.redeneren) ? plan.value.redeneren : "low"),
  set: (value) => (chosenEffort.value = value),
});
// The settings of the next question, one per line under the button (wish Olaf 2-12-2026).
const steerList = computed(() => [
  { key: "hint", label: t("describe.steer_hint"), value: hint.value.trim() ? `"${hint.value.trim()}"` : t("describe.steer_none") },
  { key: "terms", label: t("objterms.label"), value: t(`objterms.${termLevel.value}`) },
  { key: "effort", label: t("pagedescribe.effort_label"), value: t(`pagedescribe.effort_${effort.value}`) },
  { key: "margin", label: t("describe.steer_margin"), value: `${Math.round(margin.value * 100)}%` },
  ...(props.object.groep ? [{ key: "group", label: t("describe.steer_group"), value: t(groupOnly.value ? "describe.group_only" : "describe.history_group_off") }] : []),
  { key: "prompt", label: t("describe.steer_prompt"), value: promptChanged.value ? t("describe.steer_prompt_unsaved") : promptInfo.value?.eigen ? (promptInfo.value.eigen_prompt?.label ? t("describe.steer_prompt_own_label", { label: promptInfo.value.eigen_prompt.label }) : t("describe.steer_prompt_own")) : t("describe.steer_prompt_app") },
]);
// A setting in the list under the button, clicked: open AI steering (and the prompt, for the prompt
// or the group part), bring that block into view and mark it a moment (wish Olaf 2-12-2026).
const askCard = ref(null);
async function goToSteer(key) {
  openModifiers.value = true;
  if (key === "prompt" || key === "group") openPrompt.value = true;
  await nextTick();
  pointTo(askCard.value?.querySelector(`[data-steer="${key}"]`));
}
// A name in a text that is a link (LinkedText): a setting of AI steering, or the button to have the
// image described again. The button points at the whole card (from the text above it) or, from inside
// the card, at the button itself (wish Olaf 6-12-2026: a link points with a blue frame).
const askButton = ref(null);
function steerLink(key) {
  return { href: "#", label: steerList.value.find((one) => one.key === key)?.label || key, em: true, onClick: () => goToSteer(key) };
}
// The links in the question before describing (wish Olaf 6-12-2026): each closes the question (nothing
// is paid) and goes there: the list of kinds in its window, or the block to steer the AI first.
let kindsWindow = null;
const keepKindsWindow = (component) => component && (kindsWindow = component);
function describeLinks() {
  const leave = (then) => (event) => {
    answerConfirm(false);
    then(event);
  };
  return {
    list: { href: "#", label: t("confirm.kinds_list"), onClick: leave(() => kindsWindow?.show()) },
    again: { href: "#", label: t("describe.block_again"), em: true, onClick: leave(() => pointTo(askCard.value, { focus: false })) },
  };
}
// The links in the explanation of AI steering: the five ways, in the words of the sentence.
function modifierLinks() {
  const way = (key, words) => ({ ...steerLink(key), label: t(words), em: false });
  return {
    hint: way("hint", "describe.way_hint"),
    terms: way("terms", "describe.way_terms"),
    effort: way("effort", "describe.way_effort"),
    margin: way("margin", "describe.way_margin"),
    prompt: way("prompt", "describe.way_prompt"),
    // The button as it is called now: the first time without "opnieuw" (wish Olaf 8-12-2026).
    again: description.value ? againLink(true) : { ...againLink(true), label: t("describe.ask") },
  };
}
function againLink(button) {
  return { href: "#", label: t("describe.again"), em: true, onClick: () => pointTo(button ? askButton.value : askCard.value, { focus: false }) };
}
// The preview follows the slider a moment after it stops moving.
const shownMargin = ref(margin.value);
const marginLater = useDebounce(250);
watch(margin, (value) => marginLater(() => (shownMargin.value = value)));
const editor = ref(null);
// The messages after a change, with Undo (undo.js): per place in the magnifier, one at a time.
const captionNote = useUndoMessage(t);
const nameNote = useUndoMessage(t);
const describeNote = useUndoMessage(t);
const historyNote = useUndoMessage(t); // deleting earlier versions, shown under them
const completionNote = useUndoMessage(t);
const shapeNote = useUndoMessage(t);
const promptNote = useUndoMessage(t);
const clearNotes = () => [captionNote, nameNote, describeNote, historyNote, completionNote, promptNote, shapeNote, ...Object.values(textNotes)].forEach((note) => note.clear());

// Move by the title bar, resize at the edges; double-click the title bar to
// centre it again. Codex renders the dialog elsewhere in the page (teleport).
const mover = movableDialog(".cc-vergroter", {
  storageKey: "cc-vergroter-plaats",
  labels: { move: t("magnifier.move"), resize: t("magnifier.resize") },
  min: { width: 360, height: 240 },
});

watch(
  () => props.open,
  async (open) => {
    if (!open) {
      saveCaptionIfChanged();
      mover.disable();
      return;
    }
    await nextTick();
    mover.enable();
  },
  { immediate: true }
);
// Closing: no timer, interval or search keeps running.
onBeforeUnmount(() => {
  window.removeEventListener("keydown", onStepKey);
  mover.disable();
  clearInterval(ticker);
});

const base = computed(() => objectPath(props.file.mid, props.n, props.object.id));
// The cut-out beside the head of "Beeldt af": the transparent PNG when there is one, else the JPG.
const cutoutPreviewUrl = computed(() => (props.object.masker ? `${base.value}/uitsnede.png` : `${base.value}/uitsnede.jpg?w=480`));
// Undo waits after removing an "also found as" word: its row stays until then.
const alsoPending = ref(false);
watch(() => props.object.id, () => (alsoPending.value = false));
const name = computed(() => objectName(props.object, language, t));
const subtitle = computed(() => `${sourceLabel(props.object, t)} · ${t(`status.${props.object.status}`)}`);
const description = computed(() => props.object.beschrijving || null);

// The kind of the cut-out, chosen by you (wish Olaf 5-12-2026): kinds.js holds the list (fixed and
// your own); the kinds before are in soort_geschiedenis (versies.py; removeVersions as everywhere).
useKinds(config); // fills the list of kinds for the whole page (kinds.js)
const kindEditing = ref(false);
// The kind fixed for this file in the list of kinds (wish Olaf 8-12-2026), said before describing.
watch(() => props.file.mid, (mid) => loadFixedKind(mid), { immediate: true });
const fixedKindName = computed(() => {
  const kind = fixedKind(props.file.mid);
  return kind ? kindLabel(kind).text : "";
});
// The pencil opens KindPicker (a search field on the list, with Wikidata below it) and closes it again.
const kindNote = useUndoMessage(t);
const kindLabel = (kind) => kindName(kind, t, language);
const kindHistory = computed(() => props.object.soort_geschiedenis || []);
const showKindObject = (changed) => changed?.id === props.object.id && emit("changed", changed);
const kindHistoryOpen = ref(false);
watch(() => props.object.id, () => (kindHistoryOpen.value = false));
async function chooseKind(kind) {
  kindEditing.value = false;
  const before = description.value?.soort;
  if (!kind || kind === before) return;
  const path = `${base.value}/soort`;
  try {
    showKindObject((await put(path, { soort: kind })).object);
    kindHistoryOpen.value = true;
    kindNote.show("success", t("kinds.chosen", { name: kindLabel(kind).text }), before ? async () => showKindObject((await put(path, { soort: before })).object) : null);
  } catch (e) {
    kindNote.show("error", errorText(t, e));
  }
}
// A Wikidata item that is not a kind yet: added to the list (for everyone) and chosen, in one click
// (wish Olaf 6-12-2026, no extra question); Undo puts the kind before back and removes it again.
async function addAndChooseKind(hit) {
  kindEditing.value = false;
  const before = description.value?.soort;
  const path = `${base.value}/soort`;
  try {
    await addKind(hit.q);
  } catch (e) {
    kindNote.show("error", errorText(t, e));
    return;
  }
  try {
    showKindObject((await put(path, { soort: hit.q })).object);
    kindHistoryOpen.value = true;
    kindNote.show("success", t("kinds.added_chosen", { name: hit.label, q: hit.q }), async () => {
      if (before) showKindObject((await put(path, { soort: before })).object);
      await removeKind(hit.q);
    });
  } catch (e) {
    kindNote.show("error", errorText(t, e));
  }
}
// Earlier versions of one part of a cut-out (its kind, its subject), each with a list on the object
// ("<part>_geschiedenis", keyed by "bewaard_op") and the same routes (wish Olaf 6-12-2026: shared code).
// A part: {path, list, name(entry), note, texts: prefix of its i18n keys}.
const partHistory = {
  async deleteOne(part, entry) {
    const name = part.name(entry);
    await removeVersions({
      ask: () => confirmDeleteVersion(t(`${part.texts}_delete`, { time: formatTime(entry.bewaard_op) }), t, name),
      path: `${base.value}/${part.path}/geschiedenis`, version: entry.bewaard_op,
      show: (answer) => showKindObject(answer.object), note: part.note,
      done: t(`${part.texts}_deleted`, { name }), onError: (e) => part.note.show("error", errorText(t, e)),
    });
  },
  async deleteAll(part) {
    const n = part.list().filter((entry) => !part.kept?.(entry)).length;
    const kept = part.list().length - n;
    await removeVersions({
      ask: () => confirmDeleteAllVersions(t(`${part.texts}_delete_all`, { n }), t, n, kept),
      path: `${base.value}/${part.path}/geschiedenis`,
      show: (answer) => showKindObject(answer.object), note: part.note,
      done: t(`${part.texts}_deleted_all`, { n }), onError: (e) => part.note.show("error", errorText(t, e)),
    });
  },
};
// The grey line under an earlier kind or subject: who made it and when it was replaced.
const replacedMeta = (item, byUser, byAi) => `${t(item.door === "gebruiker" ? byUser : item.door === "vast" ? "kinds.by_fixed" : byAi)} · ${t("kinds.replaced_at", { time: formatTime(item.bewaard_op) })}`;
const kindPart = { path: "soort", list: () => kindHistory.value, name: (entry) => kindLabel(entry.soort).text, note: kindNote, texts: "kinds.history", kept: (entry) => keptText(entry) };
// The subject of a cut-out keeps earlier versions too (server: TEXT_HISTORIES in beschrijving.py), folded
// under it; the description has its earlier versions as a whole (Eerdere beschrijvingen).
// One message per text (TEXT_GROUPS), under that text; made when first asked for.
const textNotes = {};
const textNote = (key) => (textNotes[key] ||= useUndoMessage(t));
const textParts = {
  onderwerp: { path: "onderwerp", list: () => withAiText(props.object.onderwerp_geschiedenis || [], ["onderwerp", "onderwerp_en"]), name: (entry) => entry.onderwerp, note: textNote("onderwerp"), texts: "describe.subject_history", kept: (entry) => keptSubject(entry) },
  // The text read in and around the image, a transcription, has versions of its own (wish Olaf 9-12-2026).
  ...Object.fromEntries(["tekst_in_beeld", "tekst_rond_beeld"].map((key) => [key, {
    path: key, list: () => withAiText(props.object[`${key}_geschiedenis`] || [], [key]), name: (entry) => entry[key], note: textNote(key),
    texts: `describe.${key}_history`, kept: (entry) => keptText(entry, [key]),
  }])),
  // The Dutch and the English description, each with its own versions (wish Olaf 9-12-2026).
  ...Object.fromEntries([["beschrijving_nl", "beschrijving", "nl"], ["beschrijving_en", "beschrijving_en", "en"]].map(([key, field, lang]) => [key, {
    path: key, field, lang, note: textNote("beschrijving"), texts: `describe.lang_${lang}_history`, name: (entry) => entry[field],
    list: () => withAiText(props.object[`${key}_geschiedenis`] || [], [field], { beschrijvingsniveau: description.value?.beschrijvingsniveau || "normaal" }),
    kept: (entry) => keptText(entry, [field]),
  }])),
};
const LANGUAGE_PARTS = ["beschrijving_nl", "beschrijving_en"];
const languageMeta = (item) => [
  t(item.door === "gebruiker" ? "describe.text_by_hand" : "describe.text_by_ai"),
  item.beschrijvingsniveau ? t(`objdetail.${item.beschrijvingsniveau}`) : "",
  t("kinds.replaced_at", { time: formatTime(item.bewaard_op) }),
].filter(Boolean).join(" · ");
// "Deze gebruiken" for one language: its text at its length (the slider goes there); Undo puts back the
// text that was at that length and the length that was shown.
async function useLanguageText(key, entry) {
  const { field, lang, note } = textParts[key];
  const now = description.value || {};
  const shown = now.beschrijvingsniveau;
  const level = entry.beschrijvingsniveau && now.beschrijvingen?.[entry.beschrijvingsniveau] ? entry.beschrijvingsniveau : null;
  const atLevel = level ? { beschrijvingsniveau: level } : {};
  const before = !level || level === shown ? now[field] || "" : now.beschrijvingen[level]?.[lang] || "";
  const path = `${base.value}/beschrijving`;
  try {
    showDescription(await patch(path, { ...atLevel, [field]: entry[field] || "" }));
    note.show("success", t("feedback.version_used"), async () => {
      let answer = await patch(path, { ...atLevel, [field]: before });
      if (level && shown && shown !== level) answer = await patch(path, { beschrijvingsniveau: shown });
      showDescription(answer);
    });
  } catch (e) {
    note.show("error", errorText(t, e));
  }
}
// The text of the AI is always among the earlier versions while the text is changed by hand (wish Olaf
// 6-12-2026), also for an edit from before the earlier subjects were kept: then it comes from ai_origineel.
function withAiText(list, fields, extra = {}) {
  const original = description.value?.ai_origineel || {};
  if (!fields.some((f) => f in original)) return list;
  const ai = Object.fromEntries(fields.map((f) => [f, f in original ? original[f] : description.value[f] || ""]));
  if (fields.every((f) => !ai[f])) return list; // the AI read nothing here: no empty version to go back to
  if (list.some((entry) => fields.every((f) => (entry[f] || "") === (ai[f] || "")))) return list;
  return [...list, { ...ai, ...extra, door: "ai", bewaard_op: description.value.tijdstempel || "ai", tijdstempel: description.value.tijdstempel }];
}
// Earlier versions that always stay (wish Olaf 6-12-2026): a text of the AI, an answer of the AI.
// Only the version of the AI answer the current description is based on (wish Olaf 6-12-2026): older AI
// answers (asked again since) can go, like versions made by hand. The same rule as current_ai and
// _ai_answer in beschrijving.py.
function isCurrentAi(entry, fields = []) {
  if ((entry.door || "ai") !== "ai") return false;
  const now = description.value || {};
  if ("tijdstempel" in entry) return entry.tijdstempel === now.tijdstempel;
  const original = now.ai_origineel || {};
  return fields.every((f) => (entry[f] || "") === ((f in original ? original[f] : now[f]) || ""));
}
const keptText = (entry, fields = []) => (isCurrentAi(entry, fields) ? t("version.kept_ai") : "");
const keptSubject = (entry) => keptText(entry, ["onderwerp", "onderwerp_en"]);
// The description itself changed by hand (a subject or kind changed by hand does not count): as
// description_edited in beschrijving.py.
const OWN_PARTS = ["onderwerp", "onderwerp_en", "soort", "soort_door", "tekst_in_beeld", "tekst_rond_beeld"];
const descriptionEdited = (entry) =>
  Object.keys(entry.ai_origineel || {}).some((k) => !OWN_PARTS.includes(k)) || Object.values(entry.beschrijvingen || {}).some((length) => length?.ai_origineel);
const keptAnswer = (entry) => (entry.tijdstempel && entry.tijdstempel === description.value?.tijdstempel && !descriptionEdited(entry) ? t("version.kept_ai") : "");
const textHistoryOpen = reactive({});
watch(() => props.object.id, () => Object.keys(textHistoryOpen).forEach((key) => (textHistoryOpen[key] = false)));
// "Deze gebruiken": the text of then becomes the text (a hand edit; the one now goes in the list).
const useText = (group, entry) => saveTexts(Object.fromEntries(group.fields.map((f) => [f, entry[f] || ""])), group.key);
// Whether the user changed this AI text (NL or EN) by hand.
function aiEdited(field) {
  const original = description.value?.ai_origineel || {};
  return field in original || `${field}_en` in original;
}

// Kind and certainty come from a fixed Dutch list (the model's answer schema);
// shown in the interface language, or as given when not in the list.
function fixedValue(group, value) {
  const text = t(`${group}.${value}`);
  return text === `${group}.${value}` ? value : text;
}
// Why this model, in plain words. Descriptions stored before the reason had a
// code fall back to the current choice for the file (the same rules).
const modelReason = computed(() => {
  const d = description.value;
  const code = d ? d.model_reden_code || plan.value?.reden_code : plan.value?.reden_code;
  if (!code) return d?.model_reden || plan.value?.reden || "";
  const labels = (d?.model_reden_labels || plan.value?.labels || []).map((label) => t(`rights.${label}`)).join(", ");
  return t(`describe.reason_${code}`, { labels });
});
// "Contributor" links to Meta's explanation of that mode (cheaper; Meta may train on the input).
const META_PRICING = "https://dev.meta.ai/docs/pricing-rate-limits";
const reasonLinks = {
  contributor: { href: `${META_PRICING}#contributor-mode`, label: t("describe.contributor_link") },
  // "the standard version" links to Meta's prices and terms as well (wish Olaf 2-12-2026).
  standard: { href: META_PRICING, label: t("describe.standard_link") },
};
// When the description was made and what it cost; "Verbruik" links to the usage log (/verbruik),
// "tokens" to Meta's prices, which are per token (wish Olaf 2-12-2026).
const costLines = computed(() => {
  const d = description.value;
  if (!d) return [];
  const lines = [];
  if (d.tijdstempel) lines.push(t(d.kosten_usd != null ? "describe.made_paid" : "describe.made", { time: formatTime(d.tijdstempel), amount: money(d.kosten_usd ?? 0, language) }));
  else if (d.kosten_usd != null) lines.push(t("describe.paid", { amount: money(d.kosten_usd, language) }));
  if (d.tokens?.invoer != null) lines.push(t("describe.tokens", { input: d.tokens.invoer, output: d.tokens.uitvoer }));
  // The time and cost are those of the AI answer; an edit by hand afterwards is named apart (wish Olaf 2-12-2026).
  if (editedByHand(d)) lines.push(t("describe.made_edited", { time: formatTime(d.bewerkt_op) }));
  return lines;
});
// The usage page opens filtered on this file (wish Olaf 2-12-2026).
const usageUrl = computed(() => `/verbruik?bestand=${encodeURIComponent(props.file.mid)}`);
const costLinks = computed(() => ({
  usage: { href: usageUrl.value, label: t("describe.usage_link") },
  tokens: { href: META_PRICING, label: t("describe.tokens_link") },
}));
// The cost on the buttons: an estimate in live mode, free with the dummy.
// The price of the next question at the chosen reasoning effort.
const describeAmount = computed(() => plan.value?.kosten_per_redeneren?.[effort.value] ?? plan.value?.kosten_schatting_usd ?? 0);
const termsAmount = computed(() => plan.value?.kosten_zoektermen_per_redeneren?.[effort.value] ?? 0);
// What the image description would see with the chosen margin (free; nothing goes to the model).
const modelInputUrl = computed(() => `${base.value}/beschrijving/invoer.jpg?marge=${shownMargin.value}`);
// The same, large (up to 3000 px), for the lightbox: to read and check the text in the image.
const largeInputUrl = computed(() => `${modelInputUrl.value}&max=3000`);
// The texts the AI read, beside the large image in the lightbox, to compare.
// Beside the large view (wish Olaf 1-12-2026): first the extensive description, to read along with
// the image (read only; without the four lengths, the one there is), then the text the AI read.
const longDescription = (lang) => {
  const long = description.value?.beschrijvingen?.uitgebreid;
  return long ? long[lang] || "" : description.value?.[lang === "en" ? "beschrijving_en" : "beschrijving"] || "";
};
const readTexts = computed(() =>
  description.value
    ? [
        ...["nl", "en"].map((lang) => ({
          label: t(`describe.long_${lang}`),
          text: longDescription(lang),
          ai: true,
          kind: "beschrijving",
          model: description.value.model,
        })),
        ...READ_TEXTS.map((key) => ({
          key,
          label: t(`describe.field_${key}`),
          text: description.value[key],
          ai: true,
          kind: "tekst",
          model: description.value.model,
          edited: key in (description.value.ai_origineel || {}),
        })),
      ]
    : []
);
// View on the Cut-out tab: the shape (PNG, transparent) or the rectangle (JPG). The same choice as
// the format in the Commons concept (wish Olaf 8-12-2026): the concept tells it (@format) and a
// change here goes to the concept (not for a trashed object, which is read-only).
const views = [
  { value: "png", label: "PNG" },
  { value: "jpg", label: "JPG" },
];
const view = ref(props.object.masker ? "png" : "jpg");
// Only a click on PNG or JPG here changes the concept, not switching to another cut-out.
function chooseView(format) {
  view.value = format;
  if (!props.inTrash) editor.value?.setFormat(format);
}
// A trashed object is read-only (wish Olaf): only the cut-out tab, the shape when it has one.
watch(() => props.inTrash, (trashed) => {
  if (!trashed) return;
  tab.value = "uitsnede";
  view.value = props.object.masker ? "png" : "jpg";
}, { immediate: true });
// "loading" until the browser has the cut-out; again after switching between PNG and JPG.
const imageState = ref("loading");
// The whole image beside the cut-out, with the same sizes as the main viewer (ViewerPane.vue).
const CONTEXT_SMALL = 1280;
const CONTEXT_LARGE = 3840;
const contextPage = computed(() => {
  const page = props.page;
  if (!page?.afbeelding_url || !page.breedte || !page.hoogte || props.inTrash) return null;
  return {
    src: `${page.afbeelding_url}?w=${CONTEXT_SMALL}`,
    srcWidth: Math.min(CONTEXT_SMALL, page.breedte),
    srcLarge: page.breedte > CONTEXT_SMALL ? `${page.afbeelding_url}?w=${Math.min(CONTEXT_LARGE, page.breedte)}` : "",
    width: page.breedte,
    height: page.hoogte,
  };
});
// The original cut-out beside the AI-completed version: with its shape when it has one (as the
// AI got it), else the rectangle.
const originalCutoutUrl = computed(() => (props.object.masker ? `${base.value}/uitsnede.png` : `${base.value}/uitsnede.jpg?w=1200`));
const imageUrl = computed(() => (props.object.masker && view.value === "png" ? `${base.value}/uitsnede.png` : `${base.value}/uitsnede.jpg?w=1200`));
watch(imageUrl, () => {
  imageState.value = "loading";
});

watch(
  () => props.object.id,
  () => {
    caption.value = props.object.bijschrift?.tekst || "";
    view.value = props.object.masker ? "png" : "jpg";
    removedCaption.value = "";
    hint.value = "";
    margin.value = props.object.beschrijving?.marge ?? DEFAULT_MARGIN;
    descLevel.value = props.object.beschrijving?.beschrijvingsniveau || descLevel.value;
    termLevel.value = props.object.beschrijving?.detailniveau || "normaal";
    chosenEffort.value = null;
    shownMargin.value = margin.value;
    loadHistory();
    cancelEditing();
    clearNotes();
    // Nothing of the previous object's errors stays in view (the search field is new per object).
    error.value = "";
    loadPlan();
  }
);

// Both only for the object still shown: an answer about the previous one (← → quickly) is dropped.
async function loadPlan() {
  const id = props.object.id;
  try {
    const answer = await get(`${base.value}/beschrijving`);
    if (id === props.object.id) plan.value = answer;
  } catch (e) {
    if (id === props.object.id) error.value = errorText(t, e);
  }
}
loadPlan();

async function describe(again) {
  // Asking again always costs money; a first question may still come from the
  // cache (free), but the estimate is asked to confirm all the same.
  if (busy.value) return; // a second click while the first question runs: never asked (or paid) twice
  const paid = again || !description.value;
  if (paid && config.betaald && plan.value?.betaald && !(await askConfirm(`${t("confirm.action_describe", { name: name.value })}\n\n${t("describe.confirm", { amount: money(describeAmount.value, language) })}`, { title: t("confirm.cost_title"), links: describeLinks() }))) return;
  busy.value = true;
  seconds.value = 0;
  ticker = setInterval(() => seconds.value++, 1000);
  error.value = "";
  const path = `${base.value}/beschrijving`;
  const id = props.object.id;
  const previous = descriptionVersion(description.value); // to put back from the message
  try {
    const body = { opnieuw: again, marge: margin.value, beschrijvingsniveau: descLevel.value, detailniveau: termLevel.value, redeneren: effort.value };
    if (props.object.groep && !groupOnly.value) body.alleen_groep = false;
    if (hint.value.trim()) body.aanwijzing = hint.value.trim();
    const result = await post(path, body);
    // Gone to another object meanwhile: the list learns the answer, this window stays on the new one.
    if (id !== props.object.id) return emit("changed", result.object);
    hint.value = "";
    showDescription(result.object);
    // Green; with an earlier description, a way back to it (a new answer is not "undone": it was paid).
    if (previous && previous !== descriptionVersion(result.object.beschrijving)) {
      describeNote.show("success", t("feedback.described"), async () => showDescription(await versionBack(path, "versie", previous)()), { label: t("feedback.previous_back"), done: t("feedback.previous_restored") });
    } else {
      describeNote.show("success", t("feedback.described"));
    }
  } catch (e) {
    if (id === props.object.id) error.value = errorText(t, e);
  } finally {
    busy.value = false;
    clearInterval(ticker);
  }
}

// Another length that was made with the others: show it (free, no new version). Each length
// keeps its own hand edits, as for the whole image.
// The text of each length, with its hand edits: the shown one from the description fields, the
// others from "beschrijvingen" (the server keeps them there). The slider shows them at once; the
// server hears of the chosen length a moment after the slider stops (wish Olaf 2-12-2026: no
// flicker from one save per step, answering out of order).
const lengthTexts = computed(() => {
  const shown = description.value;
  if (!shown) return [];
  const lengths = shown.beschrijvingen || {};
  const levels = Object.keys(lengths).length ? Object.keys(lengths) : [shown.beschrijvingsniveau || "normaal"];
  return levels.map((level) =>
    level === shown.beschrijvingsniveau || !lengths[level]
      ? { level, nl: shown.beschrijving || "", en: shown.beschrijving_en || "" }
      : { level, nl: lengths[level].nl || "", en: lengths[level].en || "" },
  );
});
const shownLevel = computed(() => (lengthTexts.value.some((item) => item.level === descLevel.value) ? descLevel.value : description.value?.beschrijvingsniveau || "normaal"));
let lengthTimer = null;
watch(() => props.object.beschrijving?.beschrijvingsniveau, (level) => level && !lengthTimer && (descLevel.value = level));
watch(descLevel, (level) => {
  writeStored(OBJ_DESC_KEY, level);
  clearTimeout(lengthTimer);
  lengthTimer = setTimeout(() => {
    lengthTimer = null;
    const shown = description.value;
    if (shown && descLevel.value !== shown.beschrijvingsniveau && shown.beschrijvingen?.[descLevel.value]) showLength(descLevel.value);
  }, 400);
});
async function showLength(level) {
  const id = props.object.id;
  error.value = "";
  try {
    const changed = await patch(`${base.value}/beschrijving`, { beschrijvingsniveau: level });
    // Moved on meanwhile (another object, or the slider again): this answer is old news.
    if (id !== props.object.id || level !== descLevel.value || lengthTimer) return;
    describeNote.clear();
    emit("changed", changed);
  } catch (e) {
    error.value = errorText(t, e);
  }
}
// The slider on a length this description does not have: made before the four lengths, or
// the AI left this one empty. Asking anew brings all four.
// Made before the four lengths: the slider is disabled and stays on the one length there is (wish Olaf 1-12-2026).
const oneLength = computed(() => Boolean(description.value) && !Object.keys(description.value.beschrijvingen || {}).length);
watch(oneLength, (one) => one && (descLevel.value = description.value.beschrijvingsniveau || "normaal"), { immediate: true });
const lengthMissing = computed(() => oneLength.value || (Boolean(description.value) && descLevel.value !== description.value.beschrijvingsniveau && !description.value.beschrijvingen?.[descLevel.value]));
const lengthMissingText = computed(() =>
  oneLength.value
    ? t("describe.length_not_made", { level: t(`objdetail.${description.value?.beschrijvingsniveau || "normaal"}`) })
    : t("describe.length_empty", { level: t(`objdetail.${descLevel.value}`) }),
);
// The text of an earlier version at the length on the slider (since 0.42.0 a version holds all four).
function entryText(entry, lang) {
  const length = entry.beschrijvingen?.[descLevel.value];
  if (length) return length[lang] || "";
  return lang === "en" ? entry.beschrijving_en : entry.beschrijving;
}

// Search terms for 'depicts' from the description that is there, without the image (paid, with
// a confirmation); they become the proposals in this tab.
const termsBusy = ref(false);
async function termsFromDescription() {
  if (termsBusy.value || !description.value) return;
  if (config.betaald && plan.value?.betaald && !(await askConfirm(`${t("confirm.action_terms", { name: name.value })}\n\n${t("describe.confirm_terms", { amount: money(termsAmount.value, language) })}`, { title: t("confirm.cost_title") }))) return;
  const id = props.object.id;
  termsBusy.value = true;
  error.value = "";
  try {
    const result = await post(`${base.value}/beschrijving/zoektermen`, { detailniveau: termLevel.value, redeneren: effort.value });
    if (id !== props.object.id) return emit("changed", result.object);
    emit("changed", result.object);
    loadPlan();
    proposalNote.show("success", t("describe.terms_done", { n: result.object.beschrijving?.wikidata_suggesties?.length || 0 }));
  } catch (e) {
    if (id === props.object.id) error.value = errorText(t, e);
  } finally {
    termsBusy.value = false;
  }
}

// Earlier descriptions (kept history plus answers still in the cache), newest first.
const history = ref([]);

async function loadHistory() {
  const id = props.object.id;
  try {
    const answer = (await get(`${base.value}/beschrijving/geschiedenis`)).geschiedenis;
    if (id === props.object.id) history.value = answer || [];
  } catch {
    if (id === props.object.id) history.value = [];
  }
}
loadHistory();

// The caption feeds the proposal of the Commons concept (file name, title, captions, description;
// wish Olaf 8-12-2026): a saved, undone or reused caption shows there at once. Another object
// reloads the concept by itself.
watch(
  () => [props.object.id, props.object.bijschrift?.tekst || ""],
  ([id, text], [before, textBefore]) => id === before && text !== textBefore && editor.value?.reload(),
);

// A description changed on the server (asked, used again, removed, put back): show it everywhere.
function showDescription(changed) {
  if (changed.id !== props.object.id) return; // an Undo after going to another object: only the server changes
  emit("changed", changed);
  cancelEditing();
  margin.value = changed.beschrijving?.marge ?? margin.value;
  editor.value?.reload();
  loadPlan();
  loadHistory();
}

// Earlier versions: unfolded ones (by versie), and the whole text for the hover popup.
const expanded = reactive({});
function fullText(entry) {
  return [
    [entry.onderwerp, entry.beschrijving].filter(Boolean).join(" — "),
    [entry.onderwerp_en, entry.beschrijving_en].filter(Boolean).join(" — "),
  ].filter(Boolean).join("\n\n");
}

// Edited by hand: a time of the edit, and not (all) back to the AI text ("bewerkt" false then;
// a version from before that mark counts by its time alone).
const editedByHand = (d) => Boolean(d?.bewerkt_op) && d.bewerkt !== false;
// The current description: when its AI answer was made, and when it was edited by hand.
const currentStamp = computed(() => {
  const d = description.value;
  if (!d?.tijdstempel && !d?.bewerkt_op) return "";
  // Back to the AI text keeps the time of that change as the version id, but is no edit any more.
  const time = (value) => formatTime(value);
  if (editedByHand(d)) return t(d.tijdstempel ? "describe.current_edited_from" : "describe.current_edited", { edited: time(d.bewerkt_op), made: d.tijdstempel ? time(d.tijdstempel) : "" });
  return t("describe.current_made", { made: time(d.tijdstempel) });
});
// When and how a version was made: by hand (the time of the edit) or by the AI (time, model, question).
// Each version also says what its AI answer cost (wish Olaf 2-12-2026); a version edited by hand
// names the AI answer it started from, with its time and cost.
function historyMeta(entry) {
  const time = (value) => formatStamp(value, language, "short");
  const cost = entry.kosten_usd != null ? money(entry.kosten_usd, language) : "";
  // Only a description changed by hand says so; a subject or kind has versions of its own (wish Olaf 6-12-2026).
  if (entry.tijdstempel ? descriptionEdited(entry) : editedByHand(entry)) {
    const from = entry.tijdstempel ? t("describe.history_from_ai", { when: time(entry.tijdstempel) }) : "";
    return [t("describe.history_by_hand", { when: time(entry.bewerkt_op) }), from, entry.model].filter(Boolean).join(" · ");
  }
  const when = time(entry.tijdstempel);
  const parts = [when, entry.model];
  if (entry.aanwijzing) parts.push(t("describe.history_hint", { hint: entry.aanwijzing }));
  parts.push(t("describe.history_margin", { pct: Math.round((entry.marge ?? DEFAULT_MARGIN) * 100) }));
  return parts.filter(Boolean).join(" · ");
}

// Delete one earlier version (after a confirmation); the list follows the server.
async function deleteVersion(entry) {
  error.value = "";
  const subject = language === "en" ? entry.onderwerp_en || entry.onderwerp : entry.onderwerp || entry.onderwerp_en;
  await removeVersions({
    ask: () => confirmDeleteVersion(versionDeleteQuestion(t, entry, formatTime), t, descriptionQuote(entry)),
    path: `${base.value}/beschrijving/geschiedenis`, version: entry.versie,
    show: (answer) => (history.value = answer.geschiedenis), note: historyNote,
    done: t(subject ? "feedback.version_deleted_which" : "feedback.version_deleted_when", { subject, when: versionWhen(t, entry, formatTime) }),
    onError: (e) => (error.value = errorText(t, e)),
  });
}

// Delete all earlier versions at once (more than five; wish Olaf 2-12-2026), after a question;
// the message keeps Undo, which brings them all back.
async function deleteAllVersions() {
  const n = history.value.filter((entry) => !keptAnswer(entry)).length;
  const kept = history.value.length - n;
  error.value = "";
  await removeVersions({
    ask: () => confirmDeleteAllVersions(t("describe.history_delete_all_confirm", { n }), t, n, kept),
    path: `${base.value}/beschrijving/geschiedenis`,
    show: (answer) => (history.value = answer.geschiedenis), note: historyNote,
    done: t("feedback.versions_deleted", { n }), onError: (e) => (error.value = errorText(t, e)),
  });
}

// Make an earlier description current again; the current one goes into the history.
async function restoreDescription(entry) {
  error.value = "";
  const path = `${base.value}/beschrijving`;
  const replaced = descriptionVersion(description.value); // the current one, back with Undo
  try {
    showDescription(await put(path, { versie: entry.versie }));
    describeNote.show("success", t("feedback.version_used"), async () => showDescription(await versionBack(path, "versie", replaced)()));
  } catch (e) {
    error.value = errorText(t, e);
  }
}

// A description as it shows in a question about removing it: subject and description, in the
// language of the interface (the other one when that is empty).
function descriptionQuote(entry) {
  if (!entry) return "";
  const pick = (nl, en) => (language === "en" ? en || nl : nl || en) || "";
  return [pick(entry.onderwerp, entry.onderwerp_en), pick(entry.beschrijving, entry.beschrijving_en)].filter(Boolean).join("\n");
}

// Forget the description; the answer stays in the cache, so asking again is free.
// The question says what goes, all together, with what each holds now (wish Olaf 6-12-2026): the kind,
// the subject, the description and whatever else the answer has.
function removalFields(entry) {
  const both = (nl, en) => [nl, en].filter(Boolean).join(" / ");
  return [
    { label: t("describe.kind"), value: entry.soort ? kindLabel(entry.soort).text : "" },
    { label: t("describe.subject"), value: both(entry.onderwerp, entry.onderwerp_en) },
    { label: t("describe.description"), value: both(entry.beschrijving, entry.beschrijving_en) },
    ...(entry.bedrijf_of_naam ? [{ label: t("describe.name"), value: entry.bedrijf_of_naam }] : []),
    ...READ_TEXTS.filter((key) => entry[key]).map((key) => ({ label: t(`describe.field_${key}`), value: entry[key] })),
  ];
}
async function removeDescription() {
  const [question, ...rest] = t("describe.remove_confirm").split(/\n\s*\n/);
  const asked = { title: t("describe.remove_title"), go: t("describe.remove"), destructive: true, fields: removalFields(description.value), fieldsTitle: t("describe.remove_goes"), note: rest.join("\n\n") };
  if (!(await askConfirm(question, asked))) return;
  const path = `${base.value}/beschrijving`;
  const removed = descriptionVersion(description.value); // it goes into the history: Undo puts it back
  try {
    showDescription(await del(path));
    describeNote.show("warning", t("feedback.description_removed"), removed ? async () => showDescription(await versionBack(path, "versie", removed)()) : null);
  } catch (e) {
    error.value = errorText(t, e);
  }
}

// Editing the AI texts by hand, one field (or NL/EN pair) at a time with its own
// pencil. The server keeps the original AI text, for "Terug naar de AI-tekst";
// "Ongedaan maken" puts back what was there before the last change.
const READ_TEXTS = ["tekst_in_beeld", "tekst_rond_beeld"];
const EDITABLE = ["onderwerp", "onderwerp_en", "bedrijf_of_naam", "beschrijving", "beschrijving_en", ...READ_TEXTS];
const TEXT_GROUPS = [
  { key: "onderwerp", label: "describe.subject", fields: ["onderwerp", "onderwerp_en"], ai: true, always: true },
  { key: "naam", label: "describe.name", fields: ["bedrijf_of_naam"] },
  { key: "beschrijving", label: "describe.description", fields: ["beschrijving", "beschrijving_en"], ai: true, always: true, long: true },
  { key: "tekst_in_beeld", label: "describe.field_tekst_in_beeld", fields: ["tekst_in_beeld"], read: true, long: true },
  { key: "tekst_rond_beeld", label: "describe.field_tekst_rond_beeld", fields: ["tekst_rond_beeld"], read: true, long: true },
];
const editingGroup = ref(null);
const fieldDraft = ref({});

function currentTexts() {
  return Object.fromEntries(EDITABLE.map((field) => [field, description.value?.[field] || ""]));
}

const fieldChanged = computed(() => Object.entries(fieldDraft.value).some(([field, value]) => value.trim() !== (description.value?.[field] || "")));

const editBox = ref(null);
async function startEditing(group) {
  editingGroup.value = group.key;
  fieldDraft.value = Object.fromEntries(group.fields.map((field) => [field, description.value?.[field] || ""]));
  // As high as the text itself right away (autosize only reacts once you type).
  await nextTick();
  const box = Array.isArray(editBox.value) ? editBox.value[0] : editBox.value;
  box?.querySelectorAll("textarea").forEach(fitToText);
  box?.querySelector("textarea, input")?.focus();
}

function cancelEditing() {
  editingGroup.value = null;
  fieldDraft.value = {};
}

function saveEditing() {
  if (fieldChanged.value) saveTexts({ ...fieldDraft.value }, editingGroup.value);
}

// Saved texts: a green message with Undo, which puts back the texts as they were before
// (the version before the edit is in Eerdere beschrijvingen as well). `key`: the text it is about,
// whose message shows under it (else under the card).
async function saveTexts(texts, key = "") {
  const before = currentTexts();
  const path = `${base.value}/beschrijving`;
  const note = key ? textNote(key) : describeNote;
  try {
    showDescription(await patch(path, texts));
    note.show("success", t("describe.saved_edit"), async () => showDescription(await patch(path, before)));
  } catch (e) {
    error.value = errorText(t, e);
  }
}

// Changed by hand, per text (wish Olaf 6-12-2026). The description: the length on the slider, which
// keeps its own edits; going back works on the length the server shows (the slider saves a moment later).
function groupEdited(group) {
  // A description from before the four lengths has only the one it shows: its own edits count.
  if (group.key !== "beschrijving" || oneLength.value || shownLevel.value === description.value?.beschrijvingsniveau) return group.fields.some((f) => aiEdited(f));
  return Boolean(description.value?.beschrijvingen?.[shownLevel.value]?.ai_origineel);
}
function editedWhat(group) {
  const what = t(group.label).toLocaleLowerCase(language);
  return group.key === "beschrijving" && lengthTexts.value.length > 1 ? t("describe.edited_length", { what, level: t(`objdetail.${shownLevel.value}`) }) : what;
}

// Empty the caption and remove it from the object at once (no Opslaan needed);
// what was there can be put back with "Ongedaan maken".
const removedCaption = ref("");

async function removeCaption() {
  const previous = (props.object.bijschrift?.tekst || caption.value).trim();
  caption.value = "";
  await saveCaption();
  removedCaption.value = previous;
}

async function undoRemoveCaption() {
  caption.value = removedCaption.value;
  removedCaption.value = "";
  await saveCaption();
}

// A caption typed but not saved is saved anyway when you leave the tab
// "Uitsnede", go to another object or close the magnifier: "Wat staat hierop?"
// then sees it at once.
const captionDirty = computed(() => cleanText(caption.value) !== cleanText(props.object.bijschrift?.tekst));
async function saveCaptionIfChanged() {
  if (captionDirty.value) await saveCaption();
}
watch(tab, (now, before) => {
  if (before === "uitsnede" && now !== "uitsnede") saveCaptionIfChanged();
});
async function step(direction) {
  await saveCaptionIfChanged();
  emit("step", direction);
}

// `announce` (the Save button): a green message with Undo when the text really changed; saving
// by itself on leaving the tab or the object says nothing.
async function saveCaption(announce = false) {
  const path = base.value;
  const before = props.object.bijschrift?.tekst || "";
  try {
    const text = cleanText(caption.value); // only spaces or invisible characters: no caption
    const result = await patch(path, { bijschrift: text ? { tekst: text } : null });
    emit("changed", result);
    if (announce === true && text !== before) {
      captionNote.show("success", t("feedback.caption_saved"), async () => {
        const back = await patch(path, { bijschrift: before ? { tekst: before } : null });
        if (back.id !== props.object.id) return;
        emit("changed", back);
        caption.value = before;
      });
    }
  } catch (e) {
    error.value = errorText(t, e);
  }
}

// Earlier captions (versies.py on the server; removeVersions here, as for every history).
const captionHistory = computed(() => props.object.bijschrift_geschiedenis || []);
const showCaptionObject = (changed) => changed?.id === props.object.id && emit("changed", changed);

// Where a proposal comes from, as one sentence each (wish Olaf 10-12-2026): with the word that was
// searched, or the name you gave, so it says how the app got to this item.
function originText(row, source) {
  const obj = props.object;
  const quoted = (list) => list.map((word) => `‘${word}’`).join(", ");
  const params = {
    term: obj.herkomst?.prompt || obj.zoekterm || row.label,
    name: obj.naam || obj.label_item || row.label,
    hint: obj.zoekterm || obj.label || row.label,
    words: quoted(row.terms.length ? row.terms : [titleTerm(obj)].filter(Boolean)),
  };
  return t(`describe.proposal_source_${source}`, params);
}
// The links in the column Herkomst of the proposals: "Beeldt af" goes to "Uit Commons > Beeldt af" on
// the page (the image page asks first when that block is locked shut, DetectionPanel.openForJump),
// "Commons" opens the depicts of the file there.
const originLinks = computed(() => {
  const onCommons = commonsFileUrl(props.file.titel, "P180");
  return {
    // The address says where the click goes (wish Olaf 10-12-2026): the block in the app, not Commons.
    depicts: props.canShowDepicts
      ? { href: "#cc-commons-beeldt-af", label: t("describe.origin_depicts"), em: true, onClick: (event) => { event.preventDefault(); emit("show-depicts"); } }
      : { href: onCommons, label: t("describe.origin_depicts"), em: true },
    commons: { href: onCommons, label: "Commons" },
  };
});

// Remove the transparent PNG the AI made of a rectangle (a drawn one or a region from Commons):
// the object is its rectangle again, only the JPG. Free; Undo puts the same shape back without
// asking the AI again (wish Olaf 9-12-2026).
const removingShape = ref(false);
async function removeShape() {
  const path = base.value;
  await withBusy(removingShape, async () => {
    showCaptionObject((await del(`${path}/vorm`)).object);
    shapeNote.show("success", t("feedback.shape_back"), async () => {
      showCaptionObject((await post(`${path}/vorm/terug`, {})).object);
    }, { done: t("feedback.shape_restored") });
  }, (e) => shapeNote.show("error", errorText(t, e)));
}
async function useCaption(entry) {
  const path = base.value;
  const before = props.object.bijschrift?.tekst || "";
  try {
    showCaptionObject(await patch(path, { bijschrift: { tekst: entry.tekst } }));
    caption.value = entry.tekst;
    captionNote.show("success", t("feedback.caption_used", { text: entry.tekst }), async () => {
      showCaptionObject(await patch(path, { bijschrift: before ? { tekst: before } : null }));
      caption.value = before;
    });
  } catch (e) {
    error.value = errorText(t, e);
  }
}
async function deleteCaption(entry) {
  await removeVersions({
    ask: () => confirmDeleteVersion(t("magnifier.caption_history_delete", { time: formatTime(entry.bewaard_op) }), t, entry.tekst),
    path: `${base.value}/bijschrift/geschiedenis`, version: entry.bewaard_op,
    show: (answer) => showCaptionObject(answer.object), note: captionNote,
    done: t("feedback.caption_deleted_which", { text: entry.tekst }), onError: (e) => (error.value = errorText(t, e)),
  });
}
// Where the shown name comes from, in the order of objectName (state.js): your own name, the subject of
// the AI description, your caption, else the word of the detection (wish Olaf 10-12-2026: a caption was
// called "the name from the AI image detection").
const nameSource = computed(() => {
  const obj = props.object;
  if (obj.naam) return "own";
  const subject = language === "en" ? obj.beschrijving?.onderwerp_en : obj.beschrijving?.onderwerp;
  if (subject) return "ai";
  if (obj.bijschrift?.tekst) return "caption";
  return obj.bron === "handmatig" ? "drawn" : "detection";
});
// Earlier names of your own (server naam_geschiedenis, versies.py), as with the captions.
const nameHistory = computed(() => props.object.naam_geschiedenis || []);
async function useName(entry, note = nameNote) {
  const path = base.value;
  const before = props.object.naam || "";
  try {
    showCaptionObject(await patch(path, { naam: entry.naam || null }));
    note.show("success", entry.naam ? t("feedback.name_used", { text: entry.naam }) : t("feedback.name_auto"), async () => {
      showCaptionObject(await patch(path, { naam: before || null }));
    });
  } catch (e) {
    error.value = errorText(t, e);
  }
}
async function deleteName(entry, note = nameNote) {
  await removeVersions({
    ask: () => confirmDeleteVersion(t("magnifier.name_history_delete", { time: formatTime(entry.bewaard_op) }), t, entry.naam),
    path: `${base.value}/naam/geschiedenis`, version: entry.bewaard_op,
    show: (answer) => showCaptionObject(answer.object), note,
    done: t("feedback.name_deleted_which", { text: entry.naam }), onError: (e) => (error.value = errorText(t, e)),
  });
}
// Earlier names and captions together, newest first (wish Olaf 10-12-2026).
const wordHistory = computed(() =>
  [
    ...nameHistory.value.map((entry) => ({ ...entry, soort: "naam", sleutel: `naam:${entry.bewaard_op}` })),
    ...captionHistory.value.map((entry) => ({ ...entry, soort: "bijschrift", sleutel: `bijschrift:${entry.bewaard_op}` })),
  ].sort((a, b) => String(b.bewaard_op || "").localeCompare(String(a.bewaard_op || ""))),
);
const useWord = (entry) => (entry.soort === "naam" ? useName(entry, captionNote) : useCaption(entry));
const deleteWord = (entry) => (entry.soort === "naam" ? deleteName(entry, captionNote) : deleteCaption(entry));
// All of them: both lists, with one Undo that brings both back.
async function deleteAllWords() {
  const n = wordHistory.value.length;
  if (!(await confirmDeleteAllVersions(t("magnifier.words_history_delete_all", { n }), t, n))) return;
  const paths = [
    ...(nameHistory.value.length ? [`${base.value}/naam/geschiedenis`] : []),
    ...(captionHistory.value.length ? [`${base.value}/bijschrift/geschiedenis`] : []),
  ];
  try {
    for (const path of paths) showCaptionObject((await del(path)).object);
    captionNote.show("success", t("feedback.words_deleted", { n }), async () => {
      for (const path of paths) showCaptionObject((await post(path, { terugzetten: true })).object);
    });
  } catch (e) {
    error.value = errorText(t, e);
  }
}

// An item from your own search: into 'depicts' of the concept and onto the list of proposals,
// ticked; this tab stays, with a message and Undo (wish Olaf 17-11-2026).
async function addDepicts(hit) {
  await editor.value?.addDepicts({ q: hit.q, label: hit.label });
  if (!proposals.value.some((row) => row.q === hit.q)) {
    proposals.value.push(proposalRow({ key: `e:${hit.q}`, q: hit.q, label: hit.label, beschrijving: hit.beschrijving || "", bronnen: ["eigen"] }));
  }
  proposalNote.show("success", t("describe.depicts_added", { item: hit.label }), () => editor.value?.removeDepicts(hit.q, true));
}

// -- Ready-made proposals for 'depicts' (P180) ------------------------------------------------

const { zoom, showZoom, hideZoom } = useItemZoom();
const proposals = ref([]);
// Thrown away with the bin: kept with the Commons concept, so they stay away after a reload (Olaf 6-12-2026).
const hiddenProposals = computed(() => editor.value?.hiddenProposals || []);
const resolvingProposals = ref(false);
const proposalNote = useUndoMessage(t);
// The proposals, plus every item that is in 'depicts' of the Commons concept but not among them (added
// yourself earlier, or in the concept tab), so the list shows all of 'depicts' (bug found 6-12-2026).
const shownProposals = computed(() => {
  const rows = proposals.value.filter((row) => !hiddenProposals.value.includes(row.q));
  const have = new Set(rows.map((row) => row.q));
  const extra = (editor.value?.depicts || []).filter((d) => d.q && !have.has(d.q)).map((d) => proposalRow({ key: `e:${d.q}`, q: d.q, label: d.label || d.q, bronnen: ["eigen"], ...extraInfo[d.q] }));
  return [...rows, ...extra];
});
// Those items get their Wikidata description and label in the language of the interface too, like
// the other rows (describeRows, free and cached; Olaf 6-12-2026: "zon" and "wolk" had none).
const extraInfo = reactive({});
watch(
  () => (editor.value?.depicts || []).map((d) => d.q).filter((q) => q && !(q in extraInfo) && !proposals.value.some((row) => row.q === q)),
  async (missing) => {
    if (!missing.length) return;
    const rows = missing.map((q) => ({ q }));
    for (const q of missing) extraInfo[q] = {}; // asked once
    await describeRows(rows, language);
    for (const row of rows) extraInfo[row.q] = Object.fromEntries(Object.entries(row).filter(([key]) => key !== "q"));
  },
  { immediate: true },
);
// A row's tick box is whether its item is in 'depicts' of the Commons concept: ticking adds it,
// unticking removes it, both saved at once.
function proposalRow(fields) {
  const row = { key: "", q: null, label: "", beschrijving: "", bronnen: [], terms: [], ai: false, ...fields };
  Object.defineProperty(row, "checked", {
    enumerable: true,
    get: () => Boolean(editor.value?.depicts?.some((d) => d.q === row.q)),
    set: (on) => {
      if (on) return editor.value?.addDepicts({ q: row.q, label: row.label });
      editor.value?.removeDepicts(row.q, true);
      // An item that is only here because it is in 'depicts' (searched yourself, or added in the concept)
      // disappears from the list when it is unticked: say so, with Undo (Olaf 8-12-2026).
      if (row.bronnen.length === 1 && row.bronnen[0] === "eigen") {
        proposalNote.show("warning", t("describe.depicts_removed", { name: row.label }), () => editor.value?.addDepicts({ q: row.q, label: row.label }));
      }
    },
  });
  return row;
}
// The name of the cut-out as a search term: your own name, else the word the image detection found
// it with, else its English label (not "rechthoek" or "klik": those are no names).
function titleTerm(obj) {
  // A drawn rectangle with a hint keeps the hint as typed (often Dutch) in zoekterm and its English word
  // in label: Wikidata is searched in English, so the English word goes first (wish Olaf 10-12-2026).
  const english = obj.bron === "handmatig" ? obj.label : obj.zoekterm;
  for (const value of [obj.naam, english, obj.zoekterm, obj.label_en]) {
    const term = String(value || "").trim();
    if (term && !isPlaceholderTerm(term) && term.toLowerCase() !== "groep") return term;
  }
  return "";
}
async function buildProposals() {
  const obj = props.object;
  const id = obj.id;
  const list = [];
  // The object's own item, with how it got linked (wish Olaf 10-12-2026), not just "already chosen".
  if (obj.wikidata) list.push({ key: `q:${obj.wikidata}`, q: obj.wikidata, label: obj.label_item || obj.label_nl || obj.label, bronnen: [`gekoppeld_${itemVia(obj)}`], terms: [] });
  // The name of the cut-out, looked up on Wikidata, unless the object is linked to an item it got that
  // name from (a search term, a hint, a name of your own, a region): then it would only find the same
  // item again, or worse a namesake (wish Olaf 10-12-2026: 'pijp' found the family name Pijpers).
  const title = obj.wikidata && itemVia(obj) !== "hand" ? "" : titleTerm(obj);
  if (title) list.push({ key: `n:${title}`, bronnen: ["titel"], terms: [title], search: title });
  for (const term of obj.beschrijving?.wikidata_suggesties || []) list.push({ key: `s:${term}`, bronnen: ["suggestie"], terms: [term], search: term, ai: true });
  resolvingProposals.value = Boolean(list.length);
  // Shared with the whole image (proposals.js): the terms looked up on Wikidata (free, cached), one
  // row per item with all the places it comes from, label and description in the interface language.
  if (!(await resolveTerms(list, () => id === props.object.id))) return; // another object meanwhile
  const merged = mergeByItem(list);
  // The object's own item found once more through the name of the cut-out: that name came from the same
  // item (its search term, or the name you gave), so it is no second origin (wish Olaf 10-12-2026).
  for (const row of merged) {
    if (!row.bronnen.some((b) => b.startsWith("gekoppeld_")) || !row.bronnen.includes("titel")) continue;
    row.bronnen = row.bronnen.filter((b) => b !== "titel");
    if (!row.bronnen.includes("suggestie")) row.terms = [];
  }
  await describeRows(merged, language);
  if (id !== props.object.id) return;
  // Items you added while this was running stay (they are not among the looked-up terms).
  const have = new Set(merged.map((row) => row.q));
  const own = proposals.value.filter((row) => row.key.startsWith("e:") && !have.has(row.q));
  proposals.value = [...merged.map((row) => proposalRow(row)), ...own];
  resolvingProposals.value = false;
}
// Another item for a row: search Wikidata (free) and pick; a ticked row swaps the item in the concept.
const otherFor = ref(null);
async function chooseOther(row, hit) {
  const wasIn = row.checked;
  if (wasIn) await editor.value?.removeDepicts(row.q, true);
  Object.assign(row, { q: hit.q, label: hit.label, beschrijving: hit.beschrijving || "" });
  if (wasIn) await editor.value?.addDepicts({ q: hit.q, label: hit.label });
  otherFor.value = null;
}
// Away from the list (the bin): also out of 'depicts' of the concept; Undo puts both back.
async function hideProposal(row) {
  const wasIn = row.checked;
  if (wasIn) await editor.value?.removeDepicts(row.q, true);
  await editor.value?.hideProposal(row.q);
  proposalNote.show("warning", t("describe.proposal_hidden", { item: row.label }), async () => {
    await editor.value?.hideProposal(row.q, false);
    if (wasIn) await editor.value?.addDepicts({ q: row.q, label: row.label });
  });
}
const proposalProps = (row) => ({ row, searching: otherFor.value === row.key });
const proposalEvents = (row) => ({
  other: () => (otherFor.value = row.key),
  choose: (hit) => chooseOther(row, hit),
  cancel: () => (otherFor.value = null),
  hide: () => hideProposal(row),
  zoom: showZoom,
  unzoom: hideZoom,
});
watch(
  () => [props.object.id, props.object.naam, props.object.wikidata, (props.object.beschrijving?.wikidata_suggesties || []).join("|")],
  ([id], [before] = []) => {
    if (id !== before) {
      proposals.value = []; // nothing of the previous object's rows stays
      otherFor.value = null;
      proposalNote.clear();
    }
    buildProposals();
  },
  { immediate: true }
);

// Download saves the file (named after the Commons concept); view opens it in a new tab.
function download(kind) {
  window.location.href = `${base.value}/uitsnede.${kind}?download=1`;
}

function viewFull(kind) {
  window.open(`${base.value}/uitsnede.${kind}`, "_blank", "noopener");
}

// -- AI-completed version (Muse Image, 7.7) --------------------------------------------------

const completing = ref(false);
// The overlay with what the AI filled in, switched on and off (remembered while the magnifier is open).
const showFilled = ref(false);
// Another object without an AI-completed version: back to the cut-out tab.
watch(
  () => props.object.aangevuld,
  (note) => {
    if (!note && !completionHistory.value.length && tab.value === "aangevuld") tab.value = "uitsnede";
  }
);
const completionError = ref("");

// Paid in live mode: first a confirmation with the amount and what it is (invented, not a source).
async function complete() {
  if (completing.value) return; // never two paid completions from one double click
  completionError.value = "";
  const again = Boolean(props.object.aangevuld);
  if (config.betaald) {
    const text = t("completion.confirm", { amount: money(config.aanvulling_usd, language) });
    if (!(await askConfirm(text, { title: t("confirm.cost_title") }))) return;
  }
  await withBusy(completing, async () => {
    // The prompt in the field, when it differs from the one of the current image.
    const own = completionDraftChanged.value && completionDraft.value.trim() ? { prompt: completionDraft.value.trim() } : {};
    const result = await post(`${base.value}/aanvulling`, { opnieuw: again, ...own });
    emit("changed", result.object);
    // Show the result in its own tab, once it is there.
    await nextTick();
    tab.value = "aangevuld";
  }, (failure) => {
    completionError.value = errorText(t, failure);
  });
}

async function forgetCompletion() {
  const image = { image: `${base.value}/aangevuld.png?v=${props.object.aangevuld?.sleutel || ""}`, name: t("completion.tab") };
  if (!(await askRemoval(t("completion.remove_confirm", { days: config.bewaren?.uitsneden ?? 30 }), { title: t("completion.remove"), go: t("completion.remove"), destructive: true }, { objects: [image] }))) return;
  const path = `${base.value}/aanvulling`;
  const removed = props.object.aangevuld?.sleutel; // it goes to the earlier versions: Undo uses it again
  try {
    showCompletion((await del(path)).object);
    completionNote.show("warning", t("feedback.completion_removed"), removed ? async () => showCompletion((await versionBack(path, "sleutel", removed)()).object) : null);
  } catch (failure) {
    completionError.value = errorText(t, failure);
  }
}

// The prompt for the next "Complete again", straight in a field: it starts as the prompt of the current
// image; changed, it goes along with the button (wish Olaf 2-12-2026). The app's own is one click away.
const openCompletionPrompt = ref(false);
const currentCompletionPrompt = computed(() => props.object.aangevuld?.prompt || "");
const completionDraft = ref(currentCompletionPrompt.value);
const completionDraftChanged = computed(() => completionDraft.value !== currentCompletionPrompt.value);
watch(currentCompletionPrompt, (text) => (completionDraft.value = text)); // another object, or a new image
async function resetPrompt() {
  try {
    completionDraft.value = (await get(`${base.value}/aanvulling`)).standaard_prompt || completionDraft.value;
  } catch (failure) {
    completionError.value = errorText(t, failure);
  }
}
const completionHistory = computed(() => props.object.aangevuld_geschiedenis || []);
// An AI-completed version from the server: shown, unless an Undo came after going to another object.
function showCompletion(changed) {
  if (changed.id === props.object.id) emit("changed", changed);
}
async function useCompletion(entry) {
  completionError.value = "";
  const path = `${base.value}/aanvulling`;
  const replaced = props.object.aangevuld?.sleutel;
  try {
    showCompletion((await put(path, { sleutel: entry.sleutel })).object);
    // Undo: the version that was current (410 when its image is no longer kept: the message says so).
    completionNote.show("success", t("feedback.completion_used"), async () => showCompletion((await versionBack(path, "sleutel", replaced)()).object));
  } catch (failure) {
    completionError.value = errorText(t, failure);
  }
}
async function deleteCompletion(entry) {
  const image = { image: `${base.value}/aangevuld.png?sleutel=${entry.sleutel}`, name: formatTime(entry.tijdstempel) };
  await removeVersions({
    ask: () => confirmDeleteVersion(t("completion.history_delete_which", { time: formatTime(entry.tijdstempel) }), t, { objects: [image] }),
    path: `${base.value}/aanvulling/geschiedenis`, version: entry.sleutel,
    show: (answer) => showCompletion(answer.object), note: completionNote,
    done: t("feedback.completion_deleted_which", { time: formatTime(entry.tijdstempel) }),
    onError: (e) => (completionError.value = errorText(t, e)),
  });
}
// All earlier AI-completed versions at once (more than five; wish Olaf 2-12-2026), with Undo.
async function deleteAllCompletions() {
  const n = completionHistory.value.length;
  await removeVersions({
    ask: () => confirmDeleteAllVersions(t("completion.history_delete_all_confirm", { n }), t, n),
    path: `${base.value}/aanvulling/geschiedenis`,
    show: (answer) => showCompletion(answer.object), note: completionNote,
    done: t("feedback.completions_deleted", { n }), onError: (e) => (completionError.value = errorText(t, e)),
  });
}
// The prompt of "What is this?" (wish Olaf): the app's or your own, with its history. Fetched
// with the settings (length, space, group) but without the hint, which comes on top.
const promptInfo = ref(null);
// The field holds the prompt that goes (your own, else the app's); changed and not saved, the ask
// button waits (as for the whole image).
const ownDraft = ref("");
const ownPromptError = ref("");
const promptQuery = () => `?${new URLSearchParams({ beschrijvingsniveau: descLevel.value, detailniveau: termLevel.value, marge: String(margin.value), alleen_groep: String(groupOnly.value) })}`;
const currentPromptText = computed(() => (promptInfo.value?.eigen ? promptInfo.value.eigen_prompt?.tekst : "") || "");
const promptBase = computed(() => currentPromptText.value || promptInfo.value?.standaard_prompt || "");
// Your description of your own prompt (wish Olaf 2-12-2026): it can be given once the text differs
// from the app's, or to a prompt of your own already saved.
const ownLabel = ref("");
const labelBase = computed(() => (promptInfo.value?.eigen && promptInfo.value.eigen_prompt?.label) || "");
const textChanged = computed(() => Boolean(promptInfo.value) && ownDraft.value !== promptBase.value);
const labelEditable = computed(() => Boolean(promptInfo.value) && (promptInfo.value.eigen || textChanged.value));
const promptChanged = computed(() => textChanged.value || (labelEditable.value && ownLabel.value.trim() !== labelBase.value));
// A new prompt from the server (other settings, saved, Undo) fills the fields, unless you are typing a change.
let draftFollows = true;
watch([promptBase, labelBase], ([text, label], [textBefore, labelBefore]) => {
  if (draftFollows || ownDraft.value === textBefore) ownDraft.value = text;
  if (draftFollows || ownLabel.value === labelBefore) ownLabel.value = label;
  draftFollows = false;
});
const undoPromptChange = () => {
  ownDraft.value = promptBase.value;
  ownLabel.value = labelBase.value;
};
const promptLater = useDebounce(300);
async function loadPromptInfo() {
  const id = props.object.id;
  try {
    const info = await get(`${base.value}/beschrijving/prompt${promptQuery()}`);
    if (id === props.object.id) {
      promptInfo.value = info;
      ownPromptError.value = "";
    }
  } catch (failure) {
    if (id === props.object.id) ownPromptError.value = errorText(t, failure);
  }
}
watch(
  () => props.object.id,
  () => {
    promptInfo.value = null;
    ownDraft.value = "";
    ownLabel.value = "";
    draftFollows = true;
    loadPromptInfo();
  },
  { immediate: true }
);
watch([descLevel, termLevel, margin, groupOnly], () => {
  promptLater(loadPromptInfo);
});
function showPromptInfo(info, id) {
  if (id !== props.object.id) return; // an Undo after going to another object: only the server changes
  promptInfo.value = info;
  // The object in the app knows it too, so e.g. "Describe selected" says "own prompt" at once
  // (bug found by Olaf 13-11-2026: it still said "from the app" until the page was reloaded).
  const { prompt_eigen: _old, ...rest } = props.object;
  emit("changed", info.eigen ? { ...rest, prompt_eigen: info.eigen_prompt } : rest);
}
// Saving, back to the app's prompt, using or deleting earlier prompts: shared with the whole image
// (prompt.js). The field shows what is saved after a change; the answer counts only for the object
// it was about.
const promptActions = usePromptActions({
  t, path: () => `${base.value}/beschrijving/prompt`, query: promptQuery, info: promptInfo, draft: ownDraft, label: ownLabel,
  show: showPromptInfo, before: () => ((draftFollows = true), props.object.id), note: promptNote, error: ownPromptError, formatTime: (stamp) => formatTime(stamp),
});
const { save: saveOwnPrompt, backToApp: resetOwnPrompt, useEarlier: useOwnPrompt, deleteEarlier: deleteOwnPrompt, deleteAllEarlier: deleteAllOwnPrompts } = promptActions;

const formatTime = (stamp) => formatStamp(stamp, language);

function downloadCompletion() {
  window.location.href = `${base.value}/aangevuld.png?download=1`;
}

function viewCompletion() {
  window.open(`${base.value}/aangevuld.png`, "_blank", "noopener");
}
</script>
