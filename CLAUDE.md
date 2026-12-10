# CLAUDE.md – Commons Mineventory

## Wat is dit
Experimentele Flask-app om objecten in afbeeldingen van Wikimedia Commons te detecteren en uit te snijden met SAM 3.1 via de Meta Model API, ze te laten beschrijven met Muse Spark, en de uitsneden na bevestiging door de gebruiker weer op Commons te publiceren. Een verdieping op CropTool. Afgeleid van de Delpher Uitsnijder (`D:\KB-OPEN\github-repos\delpher-uitsnijder`). Geen officiële dienst van de KB of de Wikimedia Foundation.
Tot en met 0.31.0 heette de app Commons Cutter; daarom heet het Python-package `cutter/` en beginnen de CSS-klassen met `cc-` (blijft zo, backlog 12f). Repo, map en Toolforge-tool heten `commons-mineventory`.

## Bron van waarheid
- docs/functioneel-ontwerp.md: lees dit EERST, volledig, voor elke taak.
- Voor wat ongewijzigd uit de Delpher Uitsnijder komt: de docs daar (functioneel-ontwerp.md, api.md, commons-beschrijving.md, beeld-taalmodel.md, meta-sam-api.md). Pas in die repo niets aan.
- docs/overdracht.md: de stand van zaken, de interface in het kort, afspraken en valkuilen; lees het bij een nieuwe sessie.
- BACKLOG.md: werk de items in volgorde af, tenzij Olaf anders zegt.
- Werk na elke afgeronde taak CHANGELOG.md bij (Keep a Changelog, semver).

## Fasering (strikt)
- Fase 1 = lokaal, zonder kosten: Commons-adapter, Codex-UI, DummyDetector, opslaan/export, Commons-concept zonder upload, REST-API. Klaar (stand 0.66.0); zie BACKLOG.md voor wat nog open staat.
- GEEN live aanroepen naar de Meta Model API zonder expliciete opdracht van Olaf. MetaSamDetector en de beschrijving alleen testen met fixtures. Olaf draait zelf lokaal in live-modus (`DETECTIE_MODUS=live` in zijn .env); test in de browser dus nooit een knop die betaalt (Zoeken, Aanwijzen, Beschrijf deze afbeelding, Opnieuw vragen) zonder zijn opdracht.
- Commons alleen lezen (ook `action=parse` voor de proefweergave is een leesverzoek). Bewerkingen op Commons, ook SDC of regio's op het origineel, pas in fase 2 en alleen na een klik en bevestiging van de gebruiker.
- Uploaden naar Commons alleen na een klik en een bevestiging van de gebruiker. Eerst op een testwiki; de eerste echte upload doet Olaf zelf.
- Nooit het origineel op Commons overschrijven.

## Techniek
- Python 3.11+, Flask, requests, Pillow, numpy, python-dotenv, truststore, meta-sam-parser, pyvips[binary] (libvips, voor originelen boven MAX_MEGAPIXELS; besluit Olaf 4-11-2026). Geen zware ML-libs.
- Frontend: Flask rendert de pagina's (Jinja); daarin worden Vue 3-componenten gemount. Build-stap met Vite (Node.js alleen bij ontwikkelen en bouwen; op Toolforge draait alleen Python). Bronnen in frontend/, uitvoer in static/dist/ (niet in git).
- Stijl en componenten: Codex 2.x (Wikimedia-designsysteem) via npm. Geen externe CDN's (privacy op Toolforge).
- De viewer (canvas, zoom, pan, overlays, maskers) is een gewone JS-module zonder Vue, overgenomen uit de Delpher Uitsnijder. Niet herschrijven in Vue. Geen `:class` op zijn element in `ViewerPane.vue`: Vue wist dan de classes die de viewer zelf zet.
- Lettergroottes alleen als Codex-token (`var(--font-size-x-small, 0.75rem)`, `-small` 0.875rem, `-medium` 1rem, `-large`, `-x-large`, `-xx-large`); geen tussenmaten (besluit Olaf 6-12-2026). Zoekvelden en keuzelijsten zijn Codex-componenten (`CdxLookup`, `CdxSelect`, menu met groepen), geen eigen lijsten.
- Uitleg bij aanwijzen is de Codex-tooltip: `v-tooltip="tekst"` (`frontend/tooltip.js`, voor elke app geregistreerd), nooit `title` op een knop, link of ander element.
- CSS die Codex moet overschrijven, moet specifieker zijn dan de regel van Codex: op de dev-server laadt Codex na `app.css`, in de build ervoor.
- Inloggen: OAuth 2.0 van Wikimedia (patroon uit D:\KB-OPEN\github-repos\iiif-manifest-upload-workbench).
- Configuratie: geheimen alleen via omgevingsvariabelen (.env.example bijhouden). Nooit sleutels lezen of committen (MODEL_API_KEY, OAUTH_CLIENT_SECRET, tokens). Instellingen die een beheerder mag wijzigen (toegangslijst, limieten, bewaartermijnen) komen in fase 2 in de database van het beheerpaneel; de omgevingsvariabelen zijn dan alleen de beginwaarden.
- Alles RESTful onder /api/v1; houd docs/api.md en /api/v1/openapi.json synchroon met de code. Een GET kost nooit geld en verandert niets.
- Commons netjes gebruiken: eigen User-Agent, maxlag=5, caching, ongeveer één verzoek per seconde, één upload tegelijk.
- Uitsneden en uploads altijd in de volledige resolutie van het origineel.
- HTML die van Commons komt (proefweergave) gaat altijd door `cutter/weergave.py` (allowlist; geen afbeeldingen, stijlen of scripts), zodat de browser niets van Wikimedia laadt.

## Interface
- Kleuren in de afbeelding hebben één betekenis: een kader toont de status, een masker de soort, de rand van een masker is wit.
- Codex-knoppen zijn blauw (`action="progressive"`); verwijderen is `destructive`; per weergave hooguit één gevulde hoofdactie (`weight="primary"`).
- Meldingen: rood alleen bij een fout, geel om op te letten of ongedaan te maken (prullenbak, niets gevonden), groen als het lukte; grijs alleen voor vaste uitleg (FO 10.4).
- Uitleg is klein en grijs (`cc-uitleg`); wat de AI zei staat in een kader (`cc-ai-resultaat`); de uitkomst van een actie als melding onder de knop die erom vroeg. Een knop zonder iets te doen is uitgeschakeld, niet verborgen. Bedragen staan niet in knoppen, labels of uitleg, alleen in de tekst van het bevestigingsvenster dat elke betaalde actie eerst opent, vetgedrukt, ook daar niet op de knop (besluit Olaf 10-12-2026); verder alleen onder *Model, kosten en kwaliteit* en op de pagina *Verbruik*.
- Hulpteksten (besluit Olaf 8-12-2026, docs/hulpteksten.md): een tooltip noemt alleen wat een knop of icoontje doet, in één korte regel (hooguit 120 tekens); onder een veld staat wat je invult, onder een kop wat je hier doet, in één of twee zinnen (hooguit 200 tekens). Alles wat langer is, gaat achter een (i) aan het eind van die korte zin of achter het label (`FieldInfo.vue`, of `InfoDialog.vue` met links). Uitklappers alleen voor inhoud en instellingen, nooit voor uitleg. Een test bewaakt de lengtes.
- Laden (besluit Olaf 8-12-2026): inhoud die nog komt, toont een pulserend skelet in de vorm en maat van wat komt (`cc-skelet`; een beeld via `ZoomImage.vue`, dat het zelf doet, tekst via `SkeletonText.vue`), met hooguit een korte melding in een pil erop (`BusyNote.vue` met `overlay`). Een voortgangsbalk (`BusyNote.vue`) alleen bij wachten op een actie, onder de knop.
- Tekst die AI maakte (SAM, Muse Spark) krijgt een AI-merkje (`AiBadge.vue`) met uitleg; AI-teksten zijn met de hand aan te passen, met Ongedaan maken. De uitleg past bij de plek: elke plek heeft een eigen `kind` met eigen teksten (`ai.what_…`, `ai.check_…`; besluit Olaf 10-12-2026), geen algemene tekst voor alles. In het concept zegt de server welke tekst van de AI is (`door_ai`, `written_by_ai` in `concept.py`).
- Werk met de data van Olaf voorzichtig: maak testobjecten zelf aan en ruim ze op; zet zijn teksten na een test terug.
- Gedeelde bouwstenen, geen eigen varianten (wens Olaf 2-12-2026):
  - Eerdere versies van iets (beschrijving, onderwerp, prompt, AI-aangevulde versie, bijschrift, soort): server `cutter/versies.py` (`keep` bij elke nieuwe versie, `forget`, `restore`), app `removeVersions` (`undo.js`), `confirmDeleteAllVersions` (`confirm.js`) en `VersionCarousel.vue` (*Deze gebruiken*, *Deze verwijderen*, vanaf 5 *Alle n versies verwijderen*); wat een versie bevat `VersionValue.vue`. Eerdere versies van één tekst van een uitsnede (het onderwerp, en de tekst in en rond het beeld sinds 0.62.0): `TEXT_HISTORIES`/`keep_texts` (`beschrijving.py`); de Nederlandse en Engelse beschrijving per taal (sinds 0.63.0): `LANGUAGE_HISTORIES`/`keep_language_texts`, alleen bij een aanpassing met de hand, in de app `partHistory` (`Magnifier.vue`); van de tekst in en onder de hele afbeelding en van de Nederlandse en de Engelse beschrijving ervan (sinds 0.63.0): `PAGE_TEXT_PARTS` (`_keep_page_part`, `inventaris_<tekst|nl|en>_geschiedenis`), in de app de carrousel onder elke tekst (`PageDescription.vue`, `partHistory`); `inventaris_geschiedenis` houdt alleen hele AI-antwoorden. Zo'n tekst is geen deel van een versie van de beschrijving: een aanpassing ervan maakt geen nieuwe beschrijvingsversie, en een eerdere beschrijving terugzetten laat hem staan. Met de hand aangepast of gekozen: het handje `HandEdited.vue`, direct achter de tekst. Een versie van de AI blijft altijd bewaard (`keep`/`kept` in `versies.py`, `kept` bij `VersionCarousel.vue`). Elke verwijdering is ongedaan te maken; vraag en melding noemen welke versie (tijd, omschrijving).
  - De naam van een Commons-bestand: `CommonsFileLink.vue` (link naar de bestandspagina met het icoontje voor een externe link); de kop van een venster over één bestand: `FileDialogHeader.vue`.
  - Een reeks vinkjes in één keer zetten: `TickLinks.vue` (één vakje *Alle n aanvinken*, half gevuld bij een deel, *Omkeren*; de plaats geeft `count` en `checked`). Wat nog moet bij een object: `isUndescribed`, `hasNoPng`; hoe het aan zijn Wikidata-item kwam: `itemVia` (`state.js`, server `herkomst.item_via`).
  - Een link die naar een deel van de pagina springt: `pointTo` (`frontend/point-to.js`) klapt open, scrolt en zet even een blauw kader.
  - Twee beelden naast elkaar in het uitsnedevenster: `SidePanes.vue` (rechts in te schuiven, koppen op één rij).
  - Een tabblad van het uitsnedevenster heeft een eigen adres (`magnifierAddress` in `state.js`).
  - Ingeklapte eerdere versies: `VersionCarousel.vue` met `title` (en `v-model:open`).
  - Een Wikidata-item zoeken: `WikidataLookup.vue` (overal hetzelfde veld, zonder plaatjes; elke regel van het menu is `WikidataMenuItem.vue`, met het Q-nummer rechts als link). Voorstellen voor *Beeldt af*: `proposals.js`. Soorten afbeelding: `kinds.js` (`useKinds`, `kindName`, `kindDescription`, `matchKinds`, `isKind`, `kindKnownText`, `kindHasText`, `fixKind`/`fixedKind`: een soort vast per bestand), kiezen en toevoegen `KindPicker.vue`, venster `KindsInfo.vue`, server `cutter/soorten.py`. Zoeken tijdens het typen, op Wikidata en naar categorieën op Commons: `useSearch` (`wikidata-search.js`, met `useWikidataSearch` en `useCategorySearch`; tien per keer, onderaan *Meer laden* en daarna de zoekpagina, `moreItem`/`loadMoreInto`); het veld is `WikidataLookup.vue` (`source="categorie"` voor categorieën). Links en id's: `wikidataUrl`, `isQid`, `itemImage`, `itemLogo`, `hideImage`, `inLanguage`/`pickLanguage` (`wikidata.js`), `commonsFileUrl` (`state.js`), `pageImage` (`api.js`); server `cutter/ids.py` (`QID`, `require_qid`, `require_mid`).
  - Een (i) met langere uitleg: `FieldInfo.vue` (`topic`, teksten `<topic>.title`, `<topic>.p1`, `.p2`, …); met links of eigen inhoud `InfoDialog.vue` (slot met `close`).
  - Een link die iets terugzet naar de basis (voorstel, prompt of tekst van de app, standaardwaarden): `BackToDefault.vue` (herstel-icoontje van Codex).
  - Tekst met links: `LinkedText.vue`. Zoekwoorden markeren in een tekst: `MarkedText.vue` (`matchParts` in `highlight.js`). *Ongedaan maken*: `UndoMessage.vue`/`useUndoMessage`, als losse link `UndoLink.vue`; uitvoeren met `runUndo`, woorden `undoLabel` (`undo.js`).
  - Bedrag of gratis: `priceLabel`; datums: `formatDate`/`formatStamp`/`locale` (`i18n.js`). Een schuif met waarde: `DetailSlider.vue`. Bezig en fout: `withBusy` (`api.js`). Uitstellen tot de gebruiker stopt: `useDebounce` (`timing.js`). Een eigen prompt bewaren/gebruiken/verwijderen: `usePromptActions` (`prompt.js`).
  - Commons-concept (sinds 0.66.0): het onderwerp (`onderwerp`, `SUBJECT_SOURCES`) en de lengte van de beschrijving (`lengte`, `LENGTHS`) in `concept.py`; `patch_concept` (`api.py`) laat bestandsnaam, captions en beschrijving het nieuwe onderwerp of de nieuwe lengte volgen, behalve tekst met de hand. Een AI-tekst van caption-lengte gaat voor het onderwerp. Potloodjes in de weergave van Commons staan achter de tekst (`addPencils`, `endOfText` in `ConceptEditor.vue`, verborgen blokken overgeslagen); Vue-onderdelen in die weergave via een vaste plek en `teleport` (`addLengthSlot`, `addAiSlots`). Het concept slaat één keer tegelijk op (`save`), en *Gestructureerde gegevens* toont *Beeldt af* uit het concept in de browser (`shownSdc`).
  - Eerdere namen van een object: `naam_geschiedenis` (`set_name` in `dienst.py`), in de app één carrousel met de eerdere bijschriften (`wordHistory` in `Magnifier.vue`).
  - Server: tijden `cutter/tijd.py` (`now_iso`); een object wijzigen `editing()`/`editing_store()`, zoeken in één lijst `_find_listed`; AI-verbruik `verbruik.register_ai`; JSON uit een AI-antwoord `json_object`, kopiëren `copied` (`beschrijving.py`); routes voor eerdere versies van een object `_object_history_routes` (`api.py`).

## Taal
- Interface: tweetalig, Nederlands en Engels, via vertaalbestanden (frontend/i18n/nl.json en en.json); geen tekst hard in de code.
- Documentatie: Nederlands. Code, identifiers en commentaar: Engels. Python-package: cutter/.

## Commando's
- Eenmalig: pip install -r requirements.txt en npm install
- Lokaal draaien: flask --app app run --debug, en in een tweede terminal npm run dev
- Frontend bouwen: npm run build
- Tests: pytest en npm test
- Opruimen (bewaartermijnen): flask --app app opruimen (telt), met --echt (verwijdert)
- Deploy: Toolforge Build Service (zie docs/deploy-toolforge.md, nog te schrijven).

## Werkwijze
- Kleine, afgeronde stappen; na elke stap draaien de tests.
- Vraag Olaf bij twijfel over scope, kosten, rechten of bewerkingen op Commons.
- Commit alleen als Olaf erom vraagt; bij elke commit de versie ophogen (cutter/__init__.py, package.json, package-lock.json) en de Unreleased-sectie van CHANGELOG.md een versie geven.
- Git in deze map heeft `-c safe.directory=D:/KB-OPEN/github-repos/commons-mineventory` nodig; wijzig de globale git-config niet.
- Grote antwoorden (meer dan ongeveer 320 KB) worden op Olafs machine over loopback soms afgekapt; dat ligt niet aan de app.
- Betaalde stromen test je op een tweede server in dummy-modus met eigen mappen (poort 5055, zie docs/overdracht.md), nooit op Olafs server; ruim die daarna op.
- Nieuwe vertalingen ziet Olaf pas na herladen van de pagina (Vite werkt alleen de code live bij).
- Zet nieuwe ideeën in BACKLOG.md in plaats van ze meteen te bouwen.
