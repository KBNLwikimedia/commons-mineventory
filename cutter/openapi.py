"""OpenAPI 3.1 description of /api/v1 (functional design 11). Kept next to the
code: tests/test_api.py checks that every route is described here and that
nothing is described that does not exist."""

from . import __version__

MID = {"name": "mid", "in": "path", "required": True, "schema": {"type": "string", "pattern": "^M\\d+$"}, "description": "M-id, bijv. M28830642"}
N = {"name": "n", "in": "path", "required": True, "schema": {"type": "integer", "minimum": 1}, "description": "Paginanummer (1 bij een gewone afbeelding)"}
OID = {"name": "object_id", "in": "path", "required": True, "schema": {"type": "string"}, "description": "Object-id, bijv. obj-1a2b3c4d5e"}


def _q(name, description, kind="string"):
    return {"name": name, "in": "query", "required": False, "schema": {"type": kind}, "description": description}


PAGE = "/bestand/{mid}/pagina/{n}"
OBJECT = PAGE + "/objecten/{object_id}"
VERSIE = {"name": "versie", "in": "path", "required": True, "schema": {"type": "string"}, "description": "De versie uit de geschiedenis (een tijd, bijv. 2026-11-04T10:12:03.123+00:00)"}
DEEL = {"name": "deel", "in": "path", "required": True, "schema": {"type": "string", "enum": ["beschrijving", "zoektermen"]}, "description": "Het deel van het paginaoverzicht"}

# (method, path, summary, parameters, request body description, success status, kost geld?)
ENDPOINTS = [
    ("get", "/bestand", "Invoer normaliseren en het bestand ophalen: titel, M-id, afmetingen, MIME, SHA-1, licentie, maker, categorieën, SDC, rechtenlabels, pagina's",
     [_q("url", "Commons-URL (bestandspagina of upload.wikimedia.org)"), _q("titel", "Titel, met of zonder File:"), _q("mid", "M-id")], None, 200, False),
    ("get", "/bestand/{mid}", "Het bestand op M-id", [MID], None, 200, False),
    ("get", PAGE, "Pagina: afmetingen, objecten, aantal regio's uit Commons", [MID, N], None, 200, False),
    ("get", PAGE + "/afbeelding", "Verkleinde afbeelding (Commons-thumbnailstap, gecachet)", [MID, N, _q("w", "Gewenste breedte in pixels", "integer")], None, 200, False),
    ("post", "/bestand/{mid}/opnieuw-lezen", "Het bestand opnieuw van Commons lezen in plaats van uit de cache (gratis; alleen lezen)", [MID], None, 200, False),
    ("get", PAGE + "/origineel", "Beeldt af en captions voor de hele afbeelding: wat op Commons staat, de voorstellen en het concept (gratis)", [MID, N], None, 200, False),
    ("put", PAGE + "/origineel", "Het concept van beeldt af en captions bewaren (gratis; verandert niets op Commons)", [MID, N], '{"beeldt_af": [{"q", "label", "met_positie", "objecten", "bron", "term"}], "positie_bij_bestaande": [{"q", "objecten"}], "verborgen": ["Q…"], "captions": {"nl": {"keuze": "toevoegen|houden|vervangen|zelf", "tekst"}}}', 200, False),
    ("post", PAGE + "/detecties", "Detectie: zoekterm, modus (prompt, alles, commons), punt, rechthoek of masker_voor",
     [MID, N], '{"prompt", "modus", "minscore", "items": {zoekterm: Q-id}, "als": {zoekwoord: zoekterm}, "vers": false} | {"punt": {x, y}, "hint"?} | {"rechthoek": {x, y, w, h}, "hint"?} | {"masker_voor": id}', 201, True),
    ("get", PAGE + "/detecties/raming", "Kostenraming van een detectie; voert niets uit",
     [MID, N, _q("prompt", "Zoekterm"), _q("modus", "prompt, alles of commons"), _q("minscore", "Laagste score, 0-1"), _q("vers", "1: alle termen opnieuw aan SAM, niet uit de cache")], None, 200, False),
    ("get", PAGE + "/inventaris", "Paginaoverzicht (opgeslagen) en de kosten van een nieuw", [MID, N], None, 200, False),
    ("delete", PAGE + "/inventaris", "Het hele paginaoverzicht verwijderen (gratis)", [MID, N], None, 200, False),
    ("post", PAGE + "/inventaris", "Wat staat op deze pagina? (Muse Spark)", [MID, N], '{"model": "auto|standaard|contributor", "opnieuw": false, "detailniveau": "hoofdonderwerp|hoofdzaken|normaal|details", "beschrijvingsniveau": "kort|normaal|caption|uitgebreid"}', 200, True),
    ("delete", PAGE + "/inventaris/{deel}", "Eén deel van het paginaoverzicht verwijderen (gratis)", [MID, N, DEEL], None, 200, False),
    ("post", PAGE + "/inventaris/{deel}", "Eén deel van het paginaoverzicht opnieuw vragen (Muse Spark; altijd een nieuw antwoord)", [MID, N, DEEL], '{"model": "auto|standaard|contributor", "detailniveau": "hoofdonderwerp|hoofdzaken|normaal|details", "beschrijvingsniveau": "kort|normaal|caption|uitgebreid", "aanwijzing": "…", "redeneren": "low|medium|high"}', 200, True),
    ("patch", PAGE + "/inventaris", "De beschrijving van de afbeelding met de hand wijzigen (gratis)", [MID, N], '{"paginasoort", "paginasoort_en", "samenvatting", "samenvatting_en", "tekst", "beschrijvingsniveau": "kort|normaal|caption|uitgebreid"}', 200, False),
    ("get", PAGE + "/inventaris/geschiedenis", "Eerdere beschrijvingen van de afbeelding (hele antwoorden), nieuwste eerst, en de eerdere versies van de tekst in en onder de afbeelding (tekst_geschiedenis) en van de Nederlandse en Engelse beschrijving (nl_geschiedenis, en_geschiedenis)", [MID, N], None, 200, False),
    ("delete", PAGE + "/inventaris/tekst/geschiedenis", "Alle met de hand gemaakte eerdere versies van de tekst in en onder de afbeelding verwijderen; die van de AI blijft (gratis)", [MID, N], None, 200, False),
    ("delete", PAGE + "/inventaris/tekst/geschiedenis/{versie}", "Eén eerdere versie van de tekst in en onder de afbeelding verwijderen, met zijn bewaard_op (gratis)", [MID, N, VERSIE], None, 200, False),
    ("post", PAGE + "/inventaris/tekst/geschiedenis", "De laatst verwijderde eerdere versies van de tekst in en onder de afbeelding terugzetten (gratis)", [MID, N], '{"terugzetten": true}', 200, False),
    ("delete", PAGE + "/inventaris/nl/geschiedenis", "Alle met de hand gemaakte eerdere versies van de Nederlandse beschrijving van de afbeelding verwijderen; die van de AI blijft (gratis)", [MID, N], None, 200, False),
    ("delete", PAGE + "/inventaris/nl/geschiedenis/{versie}", "Eén eerdere versie van de Nederlandse beschrijving van de afbeelding verwijderen, met zijn bewaard_op (gratis)", [MID, N, VERSIE], None, 200, False),
    ("post", PAGE + "/inventaris/nl/geschiedenis", "De laatst verwijderde eerdere versies van de Nederlandse beschrijving terugzetten (gratis)", [MID, N], '{"terugzetten": true}', 200, False),
    ("delete", PAGE + "/inventaris/en/geschiedenis", "Alle met de hand gemaakte eerdere versies van de Engelse beschrijving van de afbeelding verwijderen; die van de AI blijft (gratis)", [MID, N], None, 200, False),
    ("delete", PAGE + "/inventaris/en/geschiedenis/{versie}", "Eén eerdere versie van de Engelse beschrijving van de afbeelding verwijderen, met zijn bewaard_op (gratis)", [MID, N, VERSIE], None, 200, False),
    ("post", PAGE + "/inventaris/en/geschiedenis", "De laatst verwijderde eerdere versies van de Engelse beschrijving terugzetten (gratis)", [MID, N], '{"terugzetten": true}', 200, False),
    ("post", PAGE + "/inventaris/geschiedenis", "De laatst verwijderde eerdere beschrijving van de afbeelding terugzetten (gratis)", [MID, N], '{"terugzetten": true}', 200, False),
    ("delete", PAGE + "/inventaris/geschiedenis/{versie}", "Eén eerdere beschrijving van de afbeelding verwijderen (gratis)", [MID, N, VERSIE], None, 200, False),
    ("get", PAGE + "/inventaris/{deel}/prompt", "De prompt die dit deel (beschrijving of zoektermen) opnieuw vragen zou sturen, met de eigen en de eerdere (gratis)", [MID, N, DEEL, _q("detailniveau", "Voor zoektermen: hoofdonderwerp, hoofdzaken, normaal of details")], None, 200, False),
    ("put", PAGE + "/inventaris/{deel}/prompt", "Een eigen prompt om dit deel opnieuw te vragen; de vorige gaat naar de geschiedenis (gratis)", [MID, N, DEEL], '{"prompt": "…", "label": "…"}', 200, False),
    ("delete", PAGE + "/inventaris/{deel}/prompt", "Terug naar de prompt van de app voor dit deel (gratis)", [MID, N, DEEL], None, 200, False),
    ("delete", PAGE + "/inventaris/{deel}/prompt/geschiedenis", "Alle eerdere eigen prompts voor dit deel verwijderen (gratis)", [MID, N, DEEL], None, 200, False),
    ("post", PAGE + "/inventaris/{deel}/prompt/geschiedenis", "De laatst gewiste eerdere prompts voor dit deel terugzetten (gratis)", [MID, N, DEEL], '{"terugzetten": true}', 200, False),
    ("delete", PAGE + "/inventaris/{deel}/prompt/geschiedenis/{versie}", "Eén eerdere eigen prompt voor dit deel verwijderen, met zijn bewaard_op (gratis)", [MID, N, DEEL, VERSIE], None, 200, False),
    ("put", PAGE + "/inventaris/{deel}", "Een eerdere beschrijving van de afbeelding weer de huidige maken (alleen deel = beschrijving; gratis)", [MID, N, DEEL], '{"versie": "…"}', 200, False),
    ("post", PAGE + "/samenvoegingen", "Ontdubbelen: objecten die hetzelfde tonen samenvoegen, alle of alleen de opgegeven (gratis)", [MID, N], '{"objecten": [id]}', 200, False),
    ("get", OBJECT + "/aanvulling", "De AI-aangevulde versie van de uitsnede en de kosten van een nieuwe (gratis)", [MID, N, OID], None, 200, False),
    ("post", OBJECT + "/aanvulling", "De uitsnede laten aanvullen door Muse Image (betaald; verzonnen, nooit een bron)", [MID, N, OID], '{"opnieuw": false, "prompt": "…"}', 201, True),
    ("delete", OBJECT + "/aanvulling", "De AI-aangevulde versie weghalen; ze gaat naar de eerdere versies (gratis)", [MID, N, OID], None, 200, False),
    ("put", OBJECT + "/aanvulling", "Een eerdere AI-aangevulde versie weer de huidige maken (gratis)", [MID, N, OID], '{"sleutel": "…"}', 200, False),
    ("delete", OBJECT + "/bijschrift/geschiedenis", "Alle eerdere bijschriften van dit object verwijderen (gratis)", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/bijschrift/geschiedenis/{versie}", "Eén eerder bijschrift verwijderen, met zijn bewaard_op (gratis)", [MID, N, OID, VERSIE], None, 200, False),
    ("post", OBJECT + "/bijschrift/geschiedenis", "De laatst verwijderde eerdere bijschriften terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    ("delete", OBJECT + "/naam/geschiedenis", "Alle eerdere eigen namen van dit object verwijderen (gratis)", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/naam/geschiedenis/{versie}", "Eén eerdere eigen naam verwijderen, met zijn bewaard_op (gratis)", [MID, N, OID, VERSIE], None, 200, False),
    ("post", OBJECT + "/naam/geschiedenis", "De laatst verwijderde eerdere namen terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    ("delete", OBJECT + "/aanvulling/geschiedenis", "Alle eerdere AI-aangevulde versies verwijderen (gratis)", [MID, N, OID], None, 200, False),
    ("get", "/soorten", "De soorten afbeelding waaruit de AI kiest: de vaste lijst met Wikidata-items en de eigen soorten (gratis)", [], None, 200, False),
    ("post", "/soorten", "Een Wikidata-item als eigen soort toevoegen, of de laatste verwijdering terugzetten (gratis)", [], '{"q": "Q…"} | {"terugzetten": true}', 201, False),
    ("get", "/bestand/{mid}/soort-vast", "De soort die voor dit bestand vaststaat (gratis)", [MID], None, 200, False),
    ("put", "/bestand/{mid}/soort-vast", "Een soort vastzetten voor dit bestand: elke uitsnede die daarna een beschrijving krijgt, heeft die soort (gratis)", [MID], '{"soort": "prent"}', 200, False),
    ("delete", "/bestand/{mid}/soort-vast", "De vaste soort van dit bestand losmaken (gratis)", [MID], None, 200, False),
    ("delete", "/soorten/{q}", "Een eigen soort verwijderen (gratis)", [{"name": "q", "in": "path", "required": True, "schema": {"type": "string", "pattern": "^Q\d+$"}}], None, 200, False),
    ("put", OBJECT + "/soort", "Zelf de soort van een beschreven uitsnede kiezen; de vorige gaat naar de eerdere soorten (gratis)", [MID, N, OID], '{"soort": "gravure"}', 200, False),
    ("delete", OBJECT + "/soort/geschiedenis", "Alle eerdere soorten van dit object verwijderen (gratis)", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/soort/geschiedenis/{versie}", "Eén eerdere soort verwijderen, met zijn bewaard_op (gratis)", [MID, N, OID, VERSIE], None, 200, False),
    ("post", OBJECT + "/soort/geschiedenis", "De laatst verwijderde eerdere soorten terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    ("delete", OBJECT + "/onderwerp/geschiedenis", "Alle eerdere onderwerpen van dit object verwijderen (gratis)", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/onderwerp/geschiedenis/{versie}", "Eén eerder onderwerp verwijderen, met zijn bewaard_op (gratis)", [MID, N, OID, VERSIE], None, 200, False),
    ("post", OBJECT + "/onderwerp/geschiedenis", "De laatst verwijderde eerdere onderwerpen terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    # The text read in and around the cut-out has earlier versions of its own too (wish Olaf 9-12-2026).
    ("delete", OBJECT + "/tekst_in_beeld/geschiedenis", "Alle met de hand gemaakte eerdere versies van de tekst in het beeld verwijderen (gratis)", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/tekst_in_beeld/geschiedenis/{versie}", "Eén eerdere versie van de tekst in het beeld verwijderen, met zijn bewaard_op (gratis)", [MID, N, OID, VERSIE], None, 200, False),
    ("post", OBJECT + "/tekst_in_beeld/geschiedenis", "De laatst verwijderde eerdere versies van de tekst in het beeld terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    ("delete", OBJECT + "/tekst_rond_beeld/geschiedenis", "Alle met de hand gemaakte eerdere versies van de tekst rond het beeld verwijderen (gratis)", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/tekst_rond_beeld/geschiedenis/{versie}", "Eén eerdere versie van de tekst rond het beeld verwijderen, met zijn bewaard_op (gratis)", [MID, N, OID, VERSIE], None, 200, False),
    ("post", OBJECT + "/tekst_rond_beeld/geschiedenis", "De laatst verwijderde eerdere versies van de tekst rond het beeld terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    ("delete", OBJECT + "/beschrijving_nl/geschiedenis", "Alle met de hand gemaakte eerdere versies van de Nederlandse beschrijving verwijderen; die van de AI blijft (gratis)", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/beschrijving_nl/geschiedenis/{versie}", "Eén eerdere versie van de Nederlandse beschrijving verwijderen, met zijn bewaard_op (gratis)", [MID, N, OID, VERSIE], None, 200, False),
    ("post", OBJECT + "/beschrijving_nl/geschiedenis", "De laatst verwijderde eerdere versies van de Nederlandse beschrijving terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    ("delete", OBJECT + "/beschrijving_en/geschiedenis", "Alle met de hand gemaakte eerdere versies van de Engelse beschrijving verwijderen; die van de AI blijft (gratis)", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/beschrijving_en/geschiedenis/{versie}", "Eén eerdere versie van de Engelse beschrijving verwijderen, met zijn bewaard_op (gratis)", [MID, N, OID, VERSIE], None, 200, False),
    ("post", OBJECT + "/beschrijving_en/geschiedenis", "De laatst verwijderde eerdere versies van de Engelse beschrijving terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    ("post", OBJECT + "/aanvulling/geschiedenis", "De laatst verwijderde AI-aangevulde versies terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    ("delete", OBJECT + "/aanvulling/geschiedenis/{sleutel}", "Een eerdere AI-aangevulde versie verwijderen (gratis)", [MID, N, OID, {"name": "sleutel", "in": "path", "required": True, "schema": {"type": "string"}}], None, 200, False),
    ("delete", OBJECT + "/vorm", "De vorm van SAM bij een rechthoek weghalen: terug naar de eigen rechthoek, bij een regio die van Commons (gratis; verandert niets op Commons)", [MID, N, OID], None, 200, False),
    ("post", OBJECT + "/vorm/terug", "Een weggehaalde vorm van SAM terugzetten (Ongedaan maken van het weghalen; gratis, geen nieuwe vraag aan SAM)", [MID, N, OID], None, 200, False),
    ("get", OBJECT + "/aangevuld.png", "De AI-aangevulde versie als PNG", [MID, N, OID], None, 200, False),
    ("get", OBJECT + "/aangevuld-ingevuld.png", "Wat de AI invulde, als doorzichtige laag over de AI-aangevulde versie (bij benadering)", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/ook/{woord}", "Een woord waarmee het object ook gevonden is weghalen (de detectie zat ernaast; gratis)", [MID, N, OID, {"name": "woord", "in": "path", "required": True, "schema": {"type": "string"}}], None, 200, False),
    ("post", OBJECT + "/ook", "Een weggehaald woord terugzetten (Ongedaan maken; gratis)", [MID, N, OID], '{"woord": "…"}', 201, False),
    ("post", PAGE + "/groepen", "Objecten groeperen tot één object (gratis)", [MID, N], '{"objecten": [ids], "naam": "…"} | {"zoekterm": "…", "naam": "…"}', 201, False),
    ("delete", PAGE + "/groepen/{object_id}", "Een groep opheffen: de leden komen terug (gratis)", [MID, N, OID], None, 200, False),
    ("get", OBJECT + "/beschrijving/geschiedenis", "Eerdere beschrijvingen van het object, nieuwste eerst", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/beschrijving/geschiedenis", "Alle eerdere versies van de beschrijving verwijderen; de huidige blijft (gratis)", [MID, N, OID], None, 200, False),
    ("post", OBJECT + "/beschrijving/geschiedenis", "De laatst gewiste eerdere versies terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    ("delete", OBJECT + "/beschrijving/geschiedenis/{versie}", "Eén eerdere versie verwijderen (gratis)", [MID, N, OID, VERSIE], None, 200, False),
    ("put", OBJECT + "/beschrijving", "Een eerdere versie (AI of met de hand) weer de huidige beschrijving maken (gratis)", [MID, N, OID], '{"versie": "…"}', 200, False),
    ("get", OBJECT + "/beschrijving/prompt", "De prompt die Wat staat hierop? voor dit object zou sturen, met deze instellingen (gratis)", [MID, N, OID, _q("beschrijvingsniveau", "kort, normaal, caption of uitgebreid"), _q("marge", "Ruimte rond het kader, 0-1"), _q("aanwijzing", "Aanwijzing voor de AI"), _q("alleen_groep", "true of false")], None, 200, False),
    ("put", OBJECT + "/beschrijving/prompt", "Een eigen prompt voor Wat staat hierop? bij dit object; de vorige gaat naar de geschiedenis (gratis)", [MID, N, OID], '{"prompt": "…", "label": "…"}', 200, False),
    ("delete", OBJECT + "/beschrijving/prompt", "Terug naar de prompt van de app; de eigen gaat naar de geschiedenis (gratis)", [MID, N, OID], None, 200, False),
    ("delete", OBJECT + "/beschrijving/prompt/geschiedenis", "Alle eerdere eigen prompts van dit object verwijderen (gratis)", [MID, N, OID], None, 200, False),
    ("post", OBJECT + "/beschrijving/prompt/geschiedenis", "De laatst gewiste eerdere prompts terugzetten (gratis)", [MID, N, OID], '{"terugzetten": true}', 200, False),
    ("delete", OBJECT + "/beschrijving/prompt/geschiedenis/{versie}", "Eén eerdere eigen prompt verwijderen, met zijn bewaard_op (gratis)", [MID, N, OID, VERSIE], None, 200, False),
    ("get", OBJECT + "/beschrijving/invoer.jpg", "Wat de AI-beeldbeschrijving zou zien, met ?marge= (0-1), het kader in rood; ?max= (tot 4000 px) voor een grotere versie", [MID, N, OID, _q("marge", "Ruimte rond het kader, 0-1"), _q("max", "Langste zijde in pixels, 1024-4000")], None, 200, False),
    ("patch", PAGE + "/objecten", "Selectie of status wijzigen", [MID, N], '{"geselecteerd": [ids]} | {"objecten": [{id, status}]}', 200, False),
    ("get", OBJECT, "Eén object (ook in de prullenbak)", [MID, N, OID], None, 200, False),
    ("patch", OBJECT, "Object wijzigen: bijschrift, naam, status, prullenbak, item", [MID, N, OID], '{"bijschrift": {"tekst"} | null, "naam", "status", "prullenbak": bool, "item": {"q", "label"} | null}', 200, False),
    ("delete", OBJECT, "Object naar de prullenbak", [MID, N, OID], None, 200, False),
    ("get", OBJECT + "/uitsnede.jpg", "De rechthoek als JPG, in volledige resolutie (of een voorbeeld met w)", [MID, N, OID, _q("w", "Breedte van een voorbeeld", "integer")], None, 200, False),
    ("get", OBJECT + "/uitsnede.png", "De vorm van het object als transparante PNG, in volledige resolutie", [MID, N, OID], None, 200, False),
    ("post", OBJECT + "/uitsnede/mapvenster", "De opgeslagen uitsnede tonen in de bestandsverkenner; alleen als de app op je eigen computer draait (anders 403 not_local). Gratis", [MID, N, OID], None, 204, False),
    ("get", OBJECT + "/masker.png", "Het masker (wit is het object)", [MID, N, OID], None, 200, False),
    ("get", OBJECT + "/beschrijving", "Opgeslagen beschrijving en de kosten van een nieuwe", [MID, N, OID], None, 200, False),
    ("post", OBJECT + "/beschrijving", "Wat staat hierop? (Muse Spark)", [MID, N, OID], '{"model": "auto|standaard|contributor", "opnieuw": false, "aanwijzing": "…", "marge": 0.25, "beschrijvingsniveau": "kort|normaal|caption|uitgebreid"}', 200, True),
    ("post", OBJECT + "/beschrijving/zoektermen", "Zoektermen voor beeldt af uit de bestaande beschrijving, zonder afbeelding (Muse Spark; gecachet)", [MID, N, OID], '{"detailniveau": "hoofdonderwerp|hoofdzaken|normaal|details", "redeneren": "low|medium|high", "opnieuw": false}', 200, True),
    ("patch", OBJECT + "/beschrijving", "De teksten van de beschrijving met de hand wijzigen, of een andere lengte tonen (gratis)", [MID, N, OID], '{"onderwerp", "onderwerp_en", "bedrijf_of_naam", "beschrijving", "beschrijving_en", "tekst_in_beeld", "tekst_rond_beeld", "beschrijvingsniveau": "kort|normaal|caption|uitgebreid"}', 200, False),
    ("delete", OBJECT + "/beschrijving", "Beschrijving vergeten (het antwoord blijft in de cache)", [MID, N, OID], None, 200, False),
    ("get", OBJECT + "/commons", "Het Commons-concept: naam, teksten, licentie, categorieën, beeldt af, rechtenlabel, wikitekst, SDC", [MID, N, OID], None, 200, False),
    ("get", OBJECT + "/commons/weergave", "De wikitekst van het concept zoals Commons hem weergeeft (opgeschoond HTML)", [MID, N, OID], None, 200, False),
    ("patch", OBJECT + "/commons", "Het Commons-concept wijzigen, of terug naar het voorstel", [MID, N, OID], '{"bestandsnaam", "formaat", "beschrijving", "caption", "datum", "maker", "categorieen", "beeldt_af", "image_extracted", "merk_bevestigd", "gekozen", "sdc_waarden", "onderwerp": {"en", "nl", "bron", "q"} | null, "lengte": "kort|normaal|caption|uitgebreid" | null} | {"herstel": true}', 200, False),
    ("get", PAGE + "/uitsneden", "Opgeslagen uitsneden van een pagina", [MID, N], None, 200, False),
    ("post", PAGE + "/uitsneden", "Uitsneden opslaan (volledige resolutie)", [MID, N], '{"ids": [...]} (standaard: de geselecteerde)', 201, False),
    ("get", "/bestand/{mid}/commons", "Het keuzemenu voor Commons", [MID], None, 200, False),
    ("get", "/bestand/{mid}/commons/controle", "Controle vooraf (alleen lezen op Commons)", [MID, _q("objecten", "pagina:id, gescheiden door komma's; zonder: de aangevinkte")], None, 200, False),
    ("post", "/bestand/{mid}/commons/uploads", "Uploaden (fase 2); vereist login, bevestiging en COMMONS_UPLOAD=aan", [MID], '{"bevestigd": true, "objecten": [...]}', 202, False),
    ("get", "/uploads/{task}", "Voortgang van een upload (fase 2)", [{"name": "task", "in": "path", "required": True, "schema": {"type": "string"}}], None, 200, False),
    ("get", "/bestand/{mid}/export", "Exporteren: zip (met wikitekst per uitsnede) of json", [MID, _q("formaat", "zip of json")], None, 200, False),
    ("get", "/prullenbak", "De prullenbak", [_q("bron", "Bronnen, komma-gescheiden"), _q("mid", "Eén bestand")], None, 200, False),
    ("get", "/bestand/{mid}/werk", "Wat er voor een bestand bewaard is (alle pagina's); alleen lezen", [MID], None, 200, False),
    ("delete", "/bestand/{mid}/werk", "Een afbeelding opnieuw beginnen: objecten, prullenbak, uitsneden, AI-suggesties en concepten weg (gratis)", [MID, _q("ai", "opnieuw: eerdere AI-antwoorden in de cache tellen niet meer voor deze afbeelding")], None, 200, False),
    ("delete", "/prullenbak", "Prullenbak legen (alles of een lijst)", [], '{"objecten": [{mid, pagina, id}]}', 200, False),
    ("delete", "/prullenbak/{mid}/{n}/{object_id}", "Eén object definitief verwijderen", [MID, N, OID], None, 200, False),
    ("get", "/objecten", "Alle objecten, met filters", [_q("bron", "Bronnen, komma-gescheiden"), _q("mid", "Eén bestand"), _q("opgeslagen", "1 of 0")], None, 200, False),
    ("get", "/wikidata/{q}/logo", "Het logo (P154) van een Wikidata-item, klein, via de server (gratis)", [{"name": "q", "in": "path", "required": True, "schema": {"type": "string", "pattern": "^Q\\d+$"}}, _q("w", "32, 64 of 120")], None, 200, False),
    ("get", "/wikidata/{q}/afbeelding", "Een kleine miniatuur van de afbeelding (P18) van een Wikidata-item, via de server (gratis)", [{"name": "q", "in": "path", "required": True, "schema": {"type": "string", "pattern": "^Q\\d+$"}}, _q("w", "60, 120 of 240")], None, 200, False),
    ("get", "/commons/categorieen", "Categorieën op Commons zoeken die met de tekst beginnen, tien per keer (gratis, leest alleen)", [_q("categorie", "Begin van de naam"), _q("vanaf", "Vanaf welke treffer (uit verder)")], None, 200, False),
    ("get", "/wikidata/zoek", "Wikidata-items zoeken voor beeldt af (gratis)", [_q("q", "Zoekterm"), _q("taal", "nl of en"), _q("vanaf", "Vanaf welke treffer (0, 10, 20, ...; uit verder)")], None, 200, False),
    ("get", "/wikidata/items", "Label en beschrijving (nl, en) van hooguit 50 items (gratis)", [_q("ids", "Q-id's, gescheiden door |")], None, 200, False),
    ("get", "/objecten/export", "Alle objecten als bestand", [_q("formaat", "json (standaard), csv of xlsx"), _q("bron", "Komma-gescheiden"), _q("mid", "Komma-gescheiden"), _q("opgeslagen", "1"), _q("aangevuld", "1"), _q("q", "Zoekwoorden")], None, 200, False),
    ("get", "/prullenbak/export", "De prullenbak als bestand", [_q("formaat", "json (standaard), csv of xlsx"), _q("bron", "Komma-gescheiden"), _q("mid", "Komma-gescheiden"), _q("opgeslagen", "1"), _q("aangevuld", "1"), _q("q", "Zoekwoorden")], None, 200, False),
    ("get", "/changelog", "De changelog als gegevens", [], None, 200, False),
    ("get", "/changelog/export", "De changelog als bestand", [_q("formaat", "json (standaard), csv of xlsx"), _q("soort", "Komma-gescheiden"), _q("reeks", "Komma-gescheiden"), _q("datum", "Komma-gescheiden"), _q("q", "Zoekwoorden")], None, 200, False),
    ("get", "/verbruik/export", "Het hele verbruikslog als bestand", [_q("formaat", "json (standaard), csv of xlsx"), _q("soort", "Komma-gescheiden"), _q("datum", "Komma-gescheiden"), _q("bestand", "Komma-gescheiden"), _q("model", "Komma-gescheiden"), _q("gebruiker", "Komma-gescheiden"), _q("q", "Zoekwoorden")], None, 200, False),
    ("get", "/verbruik", "Verbruikslog", [_q("van", "JJJJ-MM-DD"), _q("tot", "JJJJ-MM-DD")], None, 200, False),
    ("get", "/verbruik/{datum}", "Verbruik van één dag", [{"name": "datum", "in": "path", "required": True, "schema": {"type": "string", "format": "date"}}], None, 200, False),
    ("get", "/status", "Versie, modus, gebruiker, budgetten", [], None, 200, False),
    ("get", "/openapi.json", "Deze beschrijving", [], None, 200, False),
]

ERROR = {
    "type": "object",
    "properties": {"fout": {"type": "string", "description": "Melding in het Nederlands"}, "code": {"type": "string", "description": "Vaste code, door de UI vertaald"}},
    "required": ["fout", "code"],
}


def openapi_spec():
    paths = {}
    for method, path, summary, parameters, body, status, paid in ENDPOINTS:
        operation = {
            "summary": summary,
            "parameters": parameters,
            "responses": {
                str(status): {"description": "OK"},
                "4XX": {"description": "Fout", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Fout"}}}},
            },
        }
        if body:
            operation["requestBody"] = {"description": body, "content": {"application/json": {"schema": {"type": "object"}}}}
        if paid:
            operation["description"] = "Kost geld in live-modus (SAM of Muse Spark); vraag eerst de raming op. Gratis met de dummydetector."
        paths.setdefault(path, {})[method] = operation
    return {
        "openapi": "3.1.0",
        "info": {
            "title": "Commons Mineventory API",
            "version": __version__,
            "description": "Experiment. Geen officiële dienst van de KB of de Wikimedia Foundation. Een GET kost nooit geld en verandert niets.",
            "license": {"name": "MIT"},
        },
        "servers": [{"url": "/api/v1"}],
        "paths": paths,
        "components": {"schemas": {"Fout": ERROR}},
    }
