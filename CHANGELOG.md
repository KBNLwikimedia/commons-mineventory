# Changelog

Alle noemenswaardige wijzigingen in dit project staan in dit bestand.
De opmaak volgt [Keep a Changelog](https://keepachangelog.com/nl/1.1.0/) en het project gebruikt [Semantic Versioning](https://semver.org/lang/nl/).

## [Unreleased]

## [0.66.1] - 2026-12-13

### Verwijderd
- De **Contributor-variant van Muse Spark** (opdracht Olaf 13-12-2026): Meta haalt `muse-spark-1.3-contributor` op 16 december 2026 uit de Model API. Elke beschrijving, elk paginaoverzicht en elke vraag om zoektermen gaat nu naar `muse-spark-1.3`, ook bij het publiek domein. Dat kost per beschrijving ongeveer een dollarcent in plaats van een twintigste cent; de bevestigingsvensters tonen het nieuwe bedrag. Meta gebruikt de invoer van dit model niet om te trainen.
- De instellingen `BEELDMODEL_RECHTENVRIJ` en `BEELDMODEL_CONTRIBUTOR` (staan ze nog in `.env`, dan doen ze niets; een Contributor-model in `BEELDMODEL` wordt de standaardversie), `model: "contributor"` in de API (nu een 400), de foutcode `contributor_not_allowed` en de velden `rechtenvrij`, `labels` en `kosten_standaard_usd` in het plan van een beschrijving.

### Gewijzigd
- Oude beschrijvingen en het verbruikslog blijven kloppen: ze noemen het Contributor-model waarmee ze gemaakt zijn, en de uitleg zegt dat het niet meer bestaat. Eerdere antwoorden blijven gratis te kiezen.

## [0.66.0] - 2026-12-10

### Toegevoegd
- **Eerdere namen** (Olaf 10-12-2026): elke nieuwe eigen naam zet de vorige in `naam_geschiedenis` (`versies.py`, routes `…/naam/geschiedenis`). In het tabblad *Uitsnede* staat een regel *Naam* met de huidige naam, waar die vandaan komt (je eigen naam, uit je bijschrift, het onderwerp van de AI-beschrijving of het woord van de AI-beelddetectie), *Terug naar de automatische naam*. Eerdere namen en eerdere bijschriften staan samen in één carrousel *Eerdere namen en bijschriften*, nieuwste eerst, elk met *naam* of *bijschrift* erbij; *Deze gebruiken* zet hem terug op zijn eigen plek, met *Ongedaan maken*. Op de server blijven het twee lijsten. Een eigen naam blijft nu ook bewaard als dezelfde vondst opnieuw binnenkomt.
- **Lengte van de beschrijving in het Commons-concept** (Olaf 10-12-2026): dezelfde schuif als bij *Wat staat hierop?*, in de weergave van de Commons-pagina direct boven de beschrijving, kiest welke van de vier AI-lengtes de beschrijving wordt (standaard de langste); de tekst wisselt meteen, zonder melding. Na een aanpassing met de hand staat de schuif uit, met *Je hebt de beschrijving aangepast* en *Terug naar de AI-tekst* (met *Ongedaan maken*); wat je zelf typte, blijft staan. Veld `lengte` in de API.
- **Onderwerp van het Commons-concept** (Olaf 10-12-2026): bovenaan het concept één keuzelijst met alles wat je over het object weet, gegroepeerd: de *Beeldt af*-items (in het Engels en Nederlands), je naam, eerdere namen en je bijschrift, en van de AI, in de volgorde van het werk, eerst het woord van het uitsnijden (AI-beelddetectie, SAM) en dan het onderwerp van het beschrijven (AI-beschrijving, Muse Spark); de uitlegregels in een kleinere letter. De bestandsnaam, de captions (als er geen AI-tekst van caption-lengte is: die gaat altijd voor) en, zolang er geen AI-beschrijving of eigen tekst staat, de Nederlandse en Engelse beschrijving volgen de keuze; een item geeft beide talen (*boy · jongen*: *Boy – extracted from …*, caption *jongen*/*boy*, beschrijving *Jongen*/*Boy*). Zonder AI-beschrijving krijgt de Engelse beschrijving voortaan het Engelse woord van de detectie in plaats van niets. Met *Ongedaan maken*; *De keuze van de app* zet de vaste volgorde terug.

### Gewijzigd
- **Potloodjes in het Commons-concept** (Olaf 10-12-2026): wat je hier bewerkt, heeft overal een blauw potloodje direct achter de tekst, ook bij de captions (in plaats van *Edit*). Potloodjes van de sjablonen die op Wikidata bewerken, zijn hetzelfde potloodje met een klein labeltje *Wikidata* erachter.
- Het AI-merkje heeft per plek een eigen uitleg (Olaf 10-12-2026): de captions, de titel en de beschrijving in het concept, het onderwerp, de beschrijving en de gelezen tekst bij *Wat staat hierop?*, en het AI-voorstel voor de caption van het origineel.
- Bij *Onderwerp* een (i) met uitleg: welke velden het onderwerp vult, en het verschil tussen een uitsnede met en zonder AI-beschrijving.
- AI-merkje in het Commons-concept bij de captions en bij *Title* en *Description* in de wikitekst, als de AI die tekst schreef (niet bij je bijschrift, je naam of een tekst met de hand); de API geeft `door_ai`.
- De keuzelijst *Onderwerp* is in vier blokken gedeeld, met een lijntje tussen de groepen, in de volgorde van de keuze van de app: eerst *De keuze van de app*, dan *Van de AI*, dan *Van jou* (je bijschrift bovenaan) en als laatste de *Beeldt af*-items.
- *Ook gevonden als* heet nu *Ook door de AI gevonden als*: het toont alleen de woorden waarmee de AI-beelddetectie hetzelfde object ook vond, niet je eigen namen (Olaf 10-12-2026).

### Opgelost
- Het potloodje bij de datum in de wikitekst was verdwenen: het kwam in het verborgen blok met QuickStatements-gegevens terecht.
- *Beeldt af* liep niet gelijk met *Gestructureerde gegevens* in het concept (Olaf 10-12-2026): twee opslagen tegelijk konden eindigen met het oudere antwoord, zodat er minder items stonden dan aangevinkt. Het concept slaat nu één keer tegelijk op, en de gestructureerde gegevens tonen *Beeldt af* meteen, zonder op het opslaan te wachten; een rood kruisje zet het vinkje meteen uit.
- Het Commons-concept gebruikt de naam die je een object in de lijst gaf (zoals *boy* voor wat de beelddetectie *child* noemde) in de bestandsnaam, de Nederlandse caption en de beschrijving, zolang er geen AI-beschrijving of eigen bijschrift is; eerder bleef daar het woord van de beelddetectie staan (Olaf 10-12-2026).

## [0.65.4] - 2026-12-10

### Gewijzigd
- *Nu lokaliseren* bij een item in *Gestructureerde gegevens van deze afbeelding* vinkt onder *Uit Commons › Beeldt af* alleen dat item aan en zet er een blauw kader om, zodat *Gekozen items opnieuw lokaliseren (1)* meteen alleen dat item zoekt (Olaf 10-12-2026).
- *Gestructureerde gegevens van deze afbeelding*, stap *Op Commons*: de items staan in dezelfde volgorde als bij *Items portrayed in this file* op Commons (de volgorde van de verklaringen), niet meer eerst de items die een kader kunnen krijgen (Olaf 10-12-2026).

### Opgelost
- Vond de AI alleen iets dat al in de prullenbak ligt (zoals een eerder weggegooide auto), dan zei de melding *wat de AI vond, was er al*, terwijl het niet in de lijst stond. Nu zegt de melding dat het gevonden object in de prullenbak ligt, met *Terugzetten uit de prullenbak* erbij. Dat terugzetten gaf *Not found* als de vondst een dubbele was van het object in de prullenbak: de server noemde het id van de vondst in plaats van dat van het object in de prullenbak (`elders.in_prullenbak`). Na het terugzetten noemt de melding het object bij naam: *De AI vond ‘car’: ‘vintage car’ staat weer in de lijst, teruggezet uit de prullenbak.* (Olaf 10-12-2026).
- Een rechthoek die je tekent met een hint die het woord is van een item in *Beeldt af* op Commons (zoals *pijp*), wordt nu aan dat item gekoppeld, ook als SAM er niets in vond. Eerst bleef zo'n object los: het telde niet mee bij het item, *Gestructureerde gegevens* noemde het item *nog niet gelokaliseerd* en *Nu lokaliseren* liet SAM opnieuw zoeken. In *Wat staat hierop? › Beeldt af* staat als herkomst *Je tekende dit object met de hint ‘pijp’* (`herkomst.item_via`: `hint`). Wat vóór deze versie zo getekend is, wordt bij het laden alsnog gekoppeld (Olaf 10-12-2026).
- Bij *Beeldt af* van een uitsnede zocht de app de naam van een getekende rechthoek met een Nederlandse hint in het Engels op Wikidata op; *pijp* gaf zo de achternaam *Pijpers*. Nu zoekt hij met het Engelse woord van de hint (*pipe*), en een object dat al aan een item gekoppeld is, krijgt zijn naam niet nog eens als voorstel (Olaf 10-12-2026).
- De objectenlijst kromp in een kolom die niet hoog genoeg was tot niets, en de vinkregel lag dan over de regel eronder; de lijst houdt nu minstens een paar rijen en de kolom scrolt als het niet past (Olaf 10-12-2026).

## [0.65.3] - 2026-12-10

### Gewijzigd
- De woorden die SAM gaat zoeken in het venster *Eerdere antwoorden of SAM opnieuw?* (lokaliseren van *Beeldt af*-items) staan nu ook in kolommen; dat venster maakt zijn eigen lijst en had de kolommen van 0.65.2 nog niet (Olaf 10-12-2026).
- Ook de knoppen in de bevestigingsvensters tonen geen bedrag meer (zoals *Beschrijving maken*, *Lokaliseren*, *SAM opnieuw vragen*); het bedrag staat alleen nog in de tekst erboven, vetgedrukt (Olaf 10-12-2026).

## [0.65.2] - 2026-12-10

### Gewijzigd
- Achter elk venster wordt de pagina grijs (lichter dan zwart), zodat alle aandacht naar het venster gaat; een venster boven een ander maakt het nog iets grijzer (Olaf 10-12-2026).
- Een lange opsomming in een bevestigingsvenster (meer dan zes punten, zoals de woorden die SAM gaat zoeken) staat in kolommen (Olaf 10-12-2026).
- Hulpteksten noemen niet meer *Alle · Geen · Omkeren*, maar het vakje *Alle aanvinken* met *Omkeren*.

### Opgelost
- Smalle schermen en kolommen (Olaf 10-12-2026), nagemeten op 1280, 1024, 768 en 375 px, op de afbeeldingspagina, in het uitsnedevenster en op de pagina *Objecten*:
  - een label (*nog geen AI-beschrijving*, *nog geen PNG*, *AI-beschrijving*, opgeslagen) breekt niet meer midden in de tekst, maar gaat als geheel naar de volgende regel;
  - de kolom *Gevonden objecten* werd bij vier kolommen naast elkaar opgerekt door de bulkacties en de knoppen eronder (rasters krijgen nu `minmax(0, 1fr)`, knoppen in een kolom of venster mogen hun tekst afbreken);
  - lange kolomtitels krijgen "…", zodat de (i) en het pijltje om in te schuiven zichtbaar blijven;
  - lange namen in de *Kleurenlegenda* breken binnen hun eigen vakje af;
  - op de telefoon was het paneel *Afbeelding beschrijven en objecten vinden* 28 px te breed;
  - tekstvelden (zoals het bijschrift) hielden de minimumbreedte van Codex (256 px) aan en staken uit een smal venster.

## [0.65.1] - 2026-12-10

### Gewijzigd
- Tooltips (de zwarte uitleg bij aanwijzen) komen pas als de muis even stil op een element blijft (0,7 s); snel eroverheen gaan toont niets, met het toetsenbord komen ze meteen. En er zijn er minder: 39 van de 127 zijn weg, op knoppen, links, labels en vinkjes waarvan de tekst al zegt wat ze doen. Ze blijven bij icoontjes, afgekapte namen, M- en Q-id's, verborgen bediening (dubbelklik om te hernoemen), uitgeschakelde knoppen en informatie die je niet ziet (Olaf 10-12-2026).
- Het vakje *Alle n aanvinken* staat bij de AI-zoektermen en in de *Kleurenlegenda* nu boven de vinkjes die het zet, zoals elders (Olaf 10-12-2026).

### Opgelost
- *Nog niet beschreven* in de objectenlijst (label en pil) kijkt nu alleen naar een beschrijving van de AI, zoals *Beschrijf deze afbeelding* en de bulkacties; een object met alleen een eigen bijschrift kreeg geen label, terwijl de vergroter het nog liet beschrijven. Het label heet daarom nu *nog geen AI-beschrijving* (en het andere *AI-beschrijving*) (Olaf 10-12-2026).
- De ruimte tussen *Alle n aanvinken* en *Omkeren* hoort nu bij het gedeelde onderdeel zelf (`TickLinks.vue`), niet bij de rij eromheen; oude plaatselijke regels (in de legenda stond `gap: 0`) konden hem zo niet meer wegnemen. Overal 10 px, nagemeten op alle plekken in de pagina en de vergroter (Olaf 10-12-2026).
- De knop *Filters* boven de objectenlijst stak rechts uit de kolom; hij staat nu gelijk met de icoontjes van de rijen (Olaf 10-12-2026).

## [0.65.0] - 2026-12-10

### Gewijzigd
- Geen bedragen meer in de interface (Olaf 10-12-2026): knoppen, labels, uitleg, de soortlinks van de bulkacties, de keuzes van het denkniveau en de eerdere versies tonen geen US$-bedrag of *(gratis)* meer. Het bedrag staat alleen in het bevestigingsvenster dat elke betaalde actie eerst opent (zoeken, AI-suggesties, aanwijzen, rechthoek met hint, items uit *Beeldt af* lokaliseren, transparante PNG, aanvullen, beschrijven los en in bulk, zoektermen, overzicht en caption van de hele afbeelding), en daar kun je nog afzien. Verder blijven de kosten alleen onder *Model, kosten en kwaliteit* en op de pagina *Verbruik*. De voorlopige raming bij *Beeldt af, zonder regio* (een GET per keuze) is weg; de bevestiging vraagt hem zelf.

## [0.64.1] - 2026-12-10

### Gewijzigd
- *Wat staat hierop? › Beeldt af* toont de uitsnede zelf rechts naast de kop, zoals het Commons-concept (de transparante PNG als die er is; klik om groot te bekijken) (Olaf 10-12-2026).
- Overal waar je een reeks vinkjes in één keer zet (de objectenlijst, de legenda van kaders en maskers, de termen in *Uit Commons* en bij de AI-suggesties, de voorstellen voor *Beeldt af*, *Gegevens van deze afbeelding*, beschrijven in bulk en de vragen met objecten) staat nu hetzelfde: één vakje *Alle n aanvinken*, half gevuld (een min-teken) als een deel aan staat, met *Omkeren* ernaast; dat vervangt *Alle · Geen · Omkeren*. Eén gedeeld onderdeel (`TickLinks.vue`) (Olaf 10-12-2026).

### Opgelost
- De wachtbalk van *Afbeelding aanvullen met AI* loopt nu direct onder de knop, niet onderaan het venster (Olaf 10-12-2026).
- Kolom *Herkomst* bij de voorstellen voor *Beeldt af*: elke herkomst is nu één zin die zegt hoe de app bij het item kwam (bijv. *Dit item staat al in Beeldt af op Commons. De AI-beelddetectie zocht met het woord ‘child’ en vond dit object; daarom is het eraan gekoppeld.*), met een (i) bij de kop. Het gekoppelde item staat er niet meer nog eens met *naam van de uitsnede*: die naam kwam uit hetzelfde item, dus dat was geen tweede herkomst. De kop staat ook bij één voorstel in de kolommen (Olaf 10-12-2026).
- De link *Beeldt af* in de kolom *Herkomst* wijst nu ook in de statusbalk naar het blok in de app waar hij heen gaat, niet naar Commons (Olaf 10-12-2026).

## [0.64.0] - 2026-12-10

### Toegevoegd
- Bijschrift: onder het veld eerst de uitnodiging om het zelf te schrijven, nu met voorbeelden (*‘Jan Steen’, ‘Damrak’, ‘grote karakiet’*), en daaronder als uitweg *Weet je het niet precies? Neem dan de huidige naam ‘pijp’ over*; die link zet de naam in het veld. Het bijschrift wordt niet vanzelf ingevuld: het geldt als het woord van de gebruiker voor de AI, de bewaarde antwoorden en Commons, dus je neemt het over en slaat het zelf op. De tooltip op het veld, die de uitleg eronder herhaalde, is weg (Olaf 9-12-2026).
- Objectenlijst: een lichtblauw label *nog geen PNG* (Codex-token *progressive-subtle*; *nog niet beschreven* blijft geel, zodat je ze aan de kleur uit elkaar houdt) bij objecten zonder vorm (een getekende rechthoek, een regio uit Commons, een weggehaalde vorm), in de stijl van *nog niet beschreven*; de tooltip zegt dat je de transparante PNG in de vergroter met AI maakt, met het bedrag (Olaf 10-12-2026).
- Objectenlijst: onder de kop twee pillen *Alleen tonen: nog niet beschreven (n)* en *nog geen PNG (n)*, in de kleur van hun label in de rijen, aan en uit te klikken (aan: gevuld, met een vinkje; een knop met `aria-pressed`), om alleen te zien wat nog moet; samen aan betekent beide. Net als het zoekveld alleen een weergave: Alle, Geen, Omkeren en *alle* in de bulkacties gaan over wat je ziet. Dezelfde regels als de labels in de lijst (`isUndescribed`, `hasNoPng` in `state.js`) (Olaf 10-12-2026).

### Gewijzigd

- Uitsnedevenster: het tabblad *Uitsnede* noemt bij *Bron* geen Wikidata-item meer; dat hoort bij *Wat staat hierop?*. Daar staat bij de voorstellen een kolom *Herkomst* rechts, en zegt het gekoppelde item hoe de koppeling ontstond (in plaats van *al gekozen*), met links naar *Beeldt af* (sluit het venster en gaat naar *Uit Commons › Beeldt af*; staat dat blok op slot, dan eerst de bekende vraag *Slot eraf en ernaartoe*) en naar Commons: gevonden met de zoekterm van een item uit *Beeldt af*, omdat je het object zo noemde, een regio uit *Beeldt af*, of met de hand. De server houdt dat bij in `herkomst.item_via` (`zoekterm`, `naam`, `hand`; PATCH `item` neemt `via` mee); oudere objecten leidt de app het af (Olaf 10-12-2026).
- Objectenlijst rustiger, in drie lagen (Olaf 10-12-2026): bovenaan wat je ziet, met het zoekveld (*Zoeken in 19 objecten*; de kop *Objecten (19)* is weg, de kolom heet al *Gevonden objecten*) en een knop *Filters (n)* die de minimale zekerheid uitklapt; daaronder de pillen en, als de zekerheid objecten verbergt, een grijze chip *zekerheid ≥ 62% · 10 verborgen* met een kruisje dat de schuif terugzet. Dan wat je aanvinkt: een regel direct boven de lijst met één vakje *Alle 19 aanvinken* (half gevuld als een deel aan staat) in de kolom van de vinkjes, *Omkeren* en rechts *3 aangevinkt*; dat vervangt *Vinkjes selecteren: Alle · Geen · Omkeren*.
- De prullenbak is altijd voor het hele object en vraagt in de vergroter hetzelfde als het icoontje in de lijst; de keuze *Alleen de vorm van SAM* zit er niet meer in. De transparante PNG van een getekende rechthoek of een regio haal je nu weg met een eigen knop *Transparante PNG weghalen* in de vergroter, op de plek van *Transparante PNG maken met AI*: het object is weer een rechthoek, alleen de JPG. Gratis, met *Ongedaan maken*: de server bewaart de vorm, dus terugzetten kost geen nieuwe vraag aan de AI; nieuw is `POST …/objecten/{id}/vorm/terug` (Olaf 9-12-2026).
- Met *Rechthoek tekenen* aan kun je de afbeelding toch verschuiven: houd de spatiebalk ingedrukt en sleep (de muis wordt een handje), of sleep met de middelste muisknop. Laat je de spatiebalk los, dan tekent slepen weer een rechthoek. Zo breng je eerst het object in beeld en teken je er daarna omheen. De uitleg boven de afbeelding en onder *Tekenen* zegt het, met als eenvoudigste weg: zet de schakelaar even uit (Olaf 9-12-2026).

### Opgelost

- De knop *Transparante PNG maken met AI* bij een getekende rechthoek is korter, met het bedrag apart zoals bij *Afbeelding aanvullen met AI*; de lange tekst viel buiten de knop (Olaf 9-12-2026).
- Zolang een uitsnede geen vorm heeft (een getekende rechthoek) zijn *Afbeelding aanvullen met AI* en de knoppen om de PNG te downloaden en te bekijken uitgeschakeld: er is dan nog geen transparante PNG en niets aan te vullen. Een regel onder de knoppen zegt dat je eerst de transparante PNG maakt; de server weigert aanvullen zonder vorm (409 `no_shape`) (Olaf 9-12-2026).
- *Transparante PNG maken met AI* toont nu onder de knop de blauwe wachtbalk met *De AI zoekt de omtrek van het object…* en de seconden, zoals de andere AI-knoppen; er was geen teken dat de AI bezig was. Nagelopen: zoeken, aanwijzen, rechthoek met hint, voorstellen uit *Beeldt af*, het overzicht en de beschrijving van de hele afbeelding, zoektermen, beschrijven (los en in bulk), aanvullen en zoektermen uit de beschrijving hadden er al een (Olaf 9-12-2026).
- Doorbladeren naar een andere uitsnede: links staat meteen het skelet in plaats van nog even de vorige uitsnede, tot de nieuwe geladen is (Olaf 9-12-2026).

## [0.63.1] - 2026-12-09

### Opgelost

- Een getekende rechthoek met een AI-hint waarin de hint niet gevonden werd, heet nu naar de hint (bijvoorbeeld *pipe*) in plaats van *rechthoek*, zoals wanneer de AI hem wel vindt. Zonder hint blijft het *rechthoek*; bestaande rechthoeken veranderen niet (Olaf 9-12-2026).
- Een link-knop die over twee regels loopt (zoals *Zoek met een ander of algemener woord* in de gele melding na niets gevonden) staat links uitgelijnd, met het opsommingsteken naast de eerste regel; eerst stond de tekst gecentreerd en de bullet onderaan (Olaf 9-12-2026).

## [0.63.0] - 2026-12-09

### Toegevoegd

- De Nederlandse en de Engelse beschrijving van de hele afbeelding hebben elk hun eigen eerdere versies, onder die tekst (*Eerdere versies van de Nederlandse beschrijving*, *… van de Engelse beschrijving*), met *Deze gebruiken*, *Deze verwijderen* en *Ongedaan maken*, en elk hun eigen *Terug naar de AI-tekst*. Een versie hoort bij de lengte waarin hij gemaakt is; *Deze gebruiken* zet de schuif op die lengte. De tekst van de AI blijft altijd bewaard. Een aanpassing met de hand maakt geen nieuwe hele versie meer: *Eerdere beschrijvingen* houdt alleen de hele AI-antwoorden (beide talen, alle vier de lengtes). Bestaande versies die met de hand gemaakt zijn, worden eenmalig per taal overgenomen en blijven ook in *Eerdere beschrijvingen* staan, zodat er niets verloren gaat (besluit Olaf 9-12-2026, optie A). Nieuwe routes `…/inventaris/nl/geschiedenis` en `…/inventaris/en/geschiedenis`; de GET van `…/inventaris/geschiedenis` geeft ook `nl_geschiedenis` en `en_geschiedenis`.
- Ook bij een uitsnede heeft de Nederlandse en de Engelse beschrijving elk eigen eerdere versies, onder de beschrijving in het uitsnedevenster, met de lengte waar ze bij horen. Een aanpassing van de tekst maakt geen nieuwe versie in *Eerdere beschrijvingen* meer; alleen een andere naam doet dat nog. Bestaande versies die met de hand gemaakt zijn, worden eenmalig per taal overgenomen (Olaf 9-12-2026). Nieuwe routes `…/objecten/{id}/beschrijving_nl/geschiedenis` en `…/beschrijving_en/geschiedenis`; het object heeft `beschrijving_nl_geschiedenis` en `beschrijving_en_geschiedenis`.

### Gewijzigd

- *AI-suggesties voor deze afbeelding*: wat de AI maakte, staat niet meer als opsomming bovenaan, maar genummerd (1), 2), 3), doorlopend over de onderdelen) onder de kop van elk onderdeel: bij *Beschrijving van de afbeelding* de lengtes en de gelezen tekst, met de zin dat je ze in een eigen venster leest en bewerkt; bij *Zoeken en objecten detecteren* het aantal zoektermen en wat ermee gevonden is (Olaf 9-12-2026).
- De groepen zoektermen *Staat al op Commons* en *Nieuw, nog niet op Commons* zijn `h5` en een Codex-maat kleiner (12px) dan de kop *Zoeken en objecten detecteren* (14px), waaronder ze vallen; eerst waren ze even groot (Olaf 9-12-2026).
- Het venster *Beschrijving van de afbeelding* heeft twee gelijke blokken: de beschrijving met direct eronder *Eerdere beschrijvingen*, en de tekst in en onder de afbeelding met *Eerdere versies van de tekst*; elk in een eigen kader, met de melding van de laatste wijziging en een ingeklapte carrousel (Olaf 9-12-2026).
- *Uit Commons > Beeldt af* in de uitleg bij *Staat al op Commons* is een link die naar dat blok springt. Staat een blok dicht op slot, dan zegt een venster dat de app er niet naartoe kan springen, met *Slot eraf en ernaartoe*; dat geldt nu voor alle links die naar een sectie springen (*Zoeken*, *Aanwijzen of tekenen*, *AI-suggesties*, *Uit Commons*) (Olaf 9-12-2026).
- Bij lokaliseren (een zoekterm, alle items, zoeken, aanwijzen of tekenen) klappen *Beeld* en *Gevonden objecten (uitsneden)* vanzelf open als ze ingeklapt waren, zodat je ziet waar het gevonden object staat; na herladen staan ze weer zoals je ze zelf zette (Olaf 9-12-2026).
- Een eerdere versie van een tekst (de tekst in en onder de afbeelding, en bij een uitsnede het onderwerp en de tekst in en rond het beeld) staat helemaal in de carrousel, met zijn regels; eerst werd hij na twee regels afgekapt (`VersionValue.vue` met `full`, Olaf 9-12-2026).
- *Terug naar de AI-tekst* in het venster *Beschrijving van de afbeelding* zegt *Tekst teruggezet naar de AI-versie*, met *Ongedaan maken*, direct onder de tekst die terugging: de Nederlandse of Engelse beschrijving, of de tekst in en onder de afbeelding; eerst kwam één algemene melding onder het hele blok (Olaf 9-12-2026).
- Ook *Tekst opgeslagen* na een aanpassing met de hand staat direct onder de aangepaste tekst, niet meer onder het blok van de beschrijving (Olaf 9-12-2026).
- In een groene melding staat een geciteerde tekst, beschrijving, onderwerp of bijschrift cursief, in plaats van tussen aanhalingstekens (Olaf 9-12-2026).
- Vindt iets niets, dan noemt de gele melding steeds de andere manieren om het object te krijgen, als links naar hun blok, zonder de manier die je net probeerde: na zoeken of lokaliseren (ook van een item uit *Uit Commons > Beeldt af*) *Zoeken*, *Aanwijzen* en *Rechthoek tekenen*; na aanwijzen zoeken en tekenen; na een rechthoek met een hint die niet gevonden werd zoeken en aanwijzen. Zoeken vult de zoekterm of de hint alvast in (Olaf 9-12-2026).
- In de kop van *Objecten* staat *Vinkjes selecteren: Alle · Geen · Omkeren* links, boven de vinkjes, en het zoekveld rechts (Olaf 9-12-2026).

## [0.62.0] - 2026-12-09

### Toegevoegd

- De tekst die de AI in en rond een uitsnede las, en de tekst in en onder de hele afbeelding, hebben eigen eerdere versies, onder die tekst (*Eerdere versies van de tekst*), zoals het onderwerp. Een correctie van de tekst maakt geen nieuwe versie van de beschrijving meer, en een eerdere beschrijving terugzetten laat de verbeterde tekst staan. De tekst van het AI-antwoord blijft altijd bewaard; elke verwijdering is ongedaan te maken. Bestaande eerdere teksten worden eenmalig overgenomen uit de eerdere beschrijvingen, zodat er niets verloren gaat (besluit Olaf 9-12-2026). Nieuwe routes: `…/objecten/{id}/tekst_in_beeld/geschiedenis`, `…/tekst_rond_beeld/geschiedenis` en `…/inventaris/tekst/geschiedenis`; de GET van `…/inventaris/geschiedenis` geeft ook `tekst_geschiedenis`.

### Gewijzigd

- De naam van een Commons-bestand is overal in de app één gedeelde link (`CommonsFileLink.vue`): klik op de naam en het bestand opent op Commons, met het icoontje voor een externe link erachter. Zo in de kop van het bestand, de vergroter, de vensters *Beschrijving van de afbeelding* en *Naar Commons* (onder de titel), de grote weergave van een afbeelding en het voorbeeld op de objectenpagina (de naam is daar de titel, `FileDialogHeader.vue`), de objectenlijst en -tabel en het uploadmenu (Olaf 9-12-2026).
- Een tooltip verdwijnt zodra je het element gebruikt (klikken, een schuif verschuiven, typen, scrollen) en komt pas terug als je de muis eraf haalt en er weer op zet; met Tab ernaartoe toont hij hem nog wel. Geldt voor elke tooltip in de app (`tooltip.js`, Olaf 9-12-2026).
- De vragen voor het opnieuw maken en het verwijderen van de beschrijving van de afbeelding zeggen niet meer dat de zoektermen blijven: de beschrijving heeft nu een eigen venster, los van de zoektermen (Olaf 9-12-2026).
- In het venster *Beschrijving van de afbeelding* staat de melding na het opnieuw maken (*De beschrijving van deze afbeelding is klaar*, met *Vorige versie terugzetten*) direct onder de knoppen, boven de beschrijving, waar ook de wachtbalk staat; eerst stond ze onderaan het venster (Olaf 9-12-2026).

## [0.61.0] - 2026-12-09

### Gewijzigd

- *Beschrijving van de afbeelding* staat in een eigen venster, zo groot als *Naar Commons*: de schuif, de beschrijving in beide talen, de tekst in het beeld en de eerdere versies. In het paneel blijven het begin van de beschrijving (hooguit drie regels, met het AI-merkje) en de knop *Beschrijving openen*; de link *beschrijving* in de opsomming opent het venster. *Beschrijving openen* is even groot als de knoppen van de zoektermen eronder (Codex `small`, 14px). Rechtsboven in het venster staat de afbeelding zelf, als referentie bij het lezen; een klik toont haar groot (Olaf 9-12-2026). De zoektermen blijven in het paneel, naast de afbeelding waarop ze zoeken (keuze Olaf 9-12-2026, optie A).
- Eén regel voor hulpteksten (besluit Olaf 8-12-2026, [docs/hulpteksten.md](docs/hulpteksten.md)): een tooltip is één korte regel, uitleg in beeld één of twee zinnen; wat langer is, staat achter een (i). Zo ingekort: het bijschrift, de beschrijving van de afbeelding, de prompt, *Object of uitsnede?*, de voorstellen voor *Beeldt af*, het venster *Naar Commons* en meer, plus 15 tooltips. *Meer uitleg* bij *Beeldt af* van Commons is een (i) geworden. Een test bewaakt de lengtes.
- Koppenhiërarchie in het rechterpaneel (Codex `headingLevel`): de onderdelen binnen een sectie (*Beschrijving van de afbeelding*, *Zoeken en objecten detecteren*, *Aanwijzen*, *Tekenen*, de blokken onder *Uit Commons*) zijn `h4` en een Codex-maat kleiner (14px) dan de sectiekop (16px); *Eerdere beschrijvingen* daaronder is `h5`. Ze leken eerst even groot of groter dan hun sectie (Olaf 8-12-2026).
- Laden toont de vorm van wat komt (Olaf 8-12-2026): een pulserend skelet in de maat en op de plek van het beeld, met de melding klein in een pil erop, in plaats van een kader met een voortgangsbalk. Zo in de vergroter (de uitsnede, het hele origineel, het aangevulde beeld), de grote weergave (vorm van het voorbeeld), de hoofdviewer, het voorbeeld op de objectenpagina en bij het openen van een bestand. Het Commons-concept en de gegevens in *Naar Commons* laden als grijze regels (`SkeletonText.vue`). Wachten op een actie (de AI) houdt de voortgangsbalk onder de knop.
- *Opnieuw laten maken* en *Verwijderen* bij de beschrijving en de zoektermen (afbeelding en uitsnede) zijn knoppen met een kader, in 14px: eerst zagen ze eruit als losse blauwe tekst, groter dan de kop erboven (Olaf 8-12-2026).
- Bij elke schuif staan de gekozen stand (bijv. *Commons-caption (hooguit 250 tekens)*) en de uitleg eronder een maat kleiner (12px) en grijs, ook bij *Ruimte rond de uitsnede*: ze lazen als losse alinea's in plaats van als deel van de schuif (Olaf 9-12-2026).
- De vijf secties van het rechterpaneel (*Uit Commons*, *AI-suggesties*, *Zoeken*, *Aanwijzen of tekenen*, *Naar Commons*) zijn elk een blok met een kader (Codex-accordeon `outline`), met ruimte ertussen en een lichtgrijze kop: eerst leek alles op het witte vlak bij elkaar te horen (Olaf 9-12-2026).
- Het slotje van een sectie in het rechterpaneel staat direct achter de (i) van de kop, niet meer helemaal rechts: in een breed paneel stond het ver van de kop af (Olaf 9-12-2026).

### Opgelost

- Eerdere versies (`VersionCarousel.vue`): in een smalle kolom liep *Deze verwijderen* buiten het kader; de knoppen breken nu af, eerst onder de pijlen en dan *Deze verwijderen* onder *Deze gebruiken* (Olaf 9-12-2026).
- Een gewijzigd bijschrift (tabblad *Uitsnede*) staat meteen in het *Commons-concept*: bestandsnaam, titel, captions en beschrijving. Het concept werd alleen opnieuw geladen na een nieuwe AI-beschrijving en toonde zo nog het oude bijschrift (Olaf 8-12-2026).

## [0.60.3] - 2026-12-08

### Gewijzigd

- *Gestructureerde gegevens*: *Bewerken* en *uit het bestand* staan rechts naast de waarden, in een eigen kolom, in plaats van onder de naam van de eigenschap; elke eigenschap past zo op één regel (wens Olaf 8-12-2026).
- De knoppen *Weergave* / *Broncode* blijven bij omschakelen precies op hun plaats; ze sprongen omhoog of omlaag omdat de uitleg ernaast in de twee standen een andere lengte heeft (Olaf 8-12-2026).

## [0.60.2] - 2026-12-08

### Toegevoegd

- **{{Image extracted}} op het origineel, met alle uitsneden in één sjabloon** (FO 9.3, wens Olaf 8-12-2026): `wikitekst.with_extracted` maakt de wikitekst van het origineel, zoals Commons het doet: een sjabloon dat er al staat (`{{Image extracted|1=…|2=…}}`) krijgt de nieuwe uitsneden als volgende nummers (|3=…), een bestand dat er al in staat komt er niet twee keer in; zonder sjabloon gaat het in *Other versions* van het informatiesjabloon. Het Commons-concept laat onder het vinkje zien wat het origineel krijgt (`image_extracted_wikitekst`). De bewerking zelf op Commons blijft voor fase 2.

### Opgelost

- Een item bij *Beeldt af (P180)* dat er alleen staat omdat het in *Beeldt af* van het Commons-concept zit (*zelf gezocht*, of toegevoegd bij *Gestructureerde gegevens*), verdween bij uitvinken zonder melding. Nu komt er een gele melding *… staat niet meer bij Beeldt af* met *Ongedaan maken* (Olaf 8-12-2026).

### Gewijzigd

- *Voorstel van de app terugzetten* staat nu boven alle blokken van het Commons-concept, rechts, met *Wijzigingen worden vanzelf opgeslagen* links ervan: het geldt voor het hele concept, niet voor het blok *Bestand* (wens Olaf 8-12-2026).
- De uitleg bij de bestandsnaam zegt *hooguit 240 tekens* in plaats van *240 bytes*, met erbij dat een letter met een accent of het streepje – iets zwaarder telt (Commons rekent in bytes; wens Olaf 8-12-2026).
- Elke link die iets terugzet naar de basis (*Standaardwaarden herstellen*, *Terug naar de prompt van de app*, *Terug naar de AI-tekst*, *terug naar het voorstel*, *Terug naar het begin*) heeft nu het herstel-icoontje van Codex ervoor, net als *Voorstel van de app terugzetten*; één gedeeld onderdeel: `BackToDefault.vue` (wens Olaf 8-12-2026).
- In het Commons-concept is de kop *Bestand* weg en staat het rechtenlabel (*Geen rechtenbezwaren*) in de balk bovenaan, naast *Wijzigingen worden vanzelf opgeslagen*, in plaats van op een eigen regel (wens Olaf 8-12-2026).
- *Regio op het origineel*: *Beeldt af* in *Kies bij Beeldt af een item* is een link die naar het tabblad *Gestructureerde gegevens* gaat en het blok *Wat staat er op dit bestand* even blauw omrandt; de uitleg is klein en grijs, en de plaats van de regio staat er in woorden (*links 44,8% · boven 28,3% · 45,5% breed · 30,8% hoog*), in *Broncode* nog als `pct:…`; *het origineel* in de uitleg is een link naar het origineel op Commons (wens Olaf 8-12-2026).

## [0.60.1] - 2026-12-08

### Gewijzigd

- Het vinkje voor {{Image extracted}} in het Commons-concept heet nu *Het sjabloon {{Image extracted}} toevoegen aan de oorspronkelijke afbeelding (waar deze uitsnede uit afkomstig is)*, zonder *fase 2*; de naam van het sjabloon en *oorspronkelijke afbeelding* zijn links naar hun pagina op Commons (wens Olaf 8-12-2026).
- Het voorbeeld van de bestandspagina in het Commons-concept lijkt meer op Commons zelf (wens Olaf 8-12-2026): het informatieblok in een lichtgrijs kader, de veldnamen vet en rechts uitgelijnd op lavendel, *Summary* in schreefletter met een lijn eronder, en de kaders in de randkleur van de pagina. De app laadt de opmaak van Commons niet (privacy); ze bootst die na met eigen CSS, alleen binnen het voorbeeld.
- *Gestructureerde gegevens* in het Commons-concept compacter (wens Olaf 8-12-2026; bewust compacter dan op Commons zelf): per eigenschap de naam vet in een linkerkolom, met *Bewerken* of *uit het bestand* eronder, en de waarden niet vet direct ernaast. Op een smal scherm komen de waarden onder de naam.
- *Wikitekst kopiëren* staat nu rechts in de kop van het blok *Zo komt de uitsnede op Commons*, als gewone knop, buiten de nagebootste pagina; de melding *gekopieerd* komt direct eronder (wens Olaf 8-12-2026). Eerst stond hij klein onderaan onder de categorieën.
- In het voorbeeld van de bestandspagina staan de tabbladen *Bestandsinformatie* / *Gestructureerde gegevens* en de captions nu op 14 pixels, zoals Commons de inhoud van een bestandspagina toont (wens Olaf 8-12-2026).

## [0.60.0] - 2026-12-08

### Toegevoegd

- **Categorieën zoeken op Commons** in het categorieveld van het Commons-concept (wens Olaf 8-12-2026): tijdens het typen de categorieën die met de tekst beginnen, in dezelfde keuzelijst als de Wikidata-zoekvelden, tien per keer met *Meer categorieën laden* en daarna een link naar de zoekpagina van Commons; rechts op elke regel *bekijken* (de categorie op Commons). Met + voeg je ook een categorie toe die je zelf typte. Eén zoekveld voor beide (`WikidataLookup.vue` met `source="categorie"`) en één zoeklogica (`useSearch` in `wikidata-search.js`, met `useWikidataSearch` en `useCategorySearch`). API: `GET /commons/categorieen` (leest alleen).

### Gewijzigd

- Een bijschrift dat je zelf schreef bij een uitsnede (tab *Uitsnede*) komt, zolang er geen AI-beschrijving is, ook in de Nederlandse caption van de gestructureerde gegevens en vooraan in de voorgestelde bestandsnaam, net als al in de beschrijving (wens Olaf 8-12-2026). Met een AI-beschrijving gaat die voor.
- De concepteditor bewaart het hele concept bij elke wijziging; daardoor volgden velden die je niet had aangeraakt het voorstel van de app niet meer (een bijschrift of AI-beschrijving die er later bij kwam, bleef weg). De server bewaart nu alleen wat afwijkt van het voorstel. Een concept dat al zo was bewaard, krijgt het nieuwe voorstel met *Voorstel van de app terugzetten* (met *Ongedaan maken*).
- De titel van een uitsnede is altijd haar eigen onderwerp, ook bij een boek ({{Book}} kreeg de titel van het boek), en de beschrijving zegt in elke taal waar ze vandaan komt: *Uitsnede uit ''<werk>'' ([[:File:…]]).* (de naam van het Wikidata-item van het werk, anders de bestandsnaam van het origineel; wens Olaf 8-12-2026).
- *Automatisch concept terugzetten* heet nu *Voorstel van de app terugzetten*: het concept komt niet van de AI, maar wordt door de app samengesteld uit het origineel, de uitsnede en (als die er is) de AI-beschrijving (besluit Olaf 8-12-2026). De vraag ervoor zei dat het niet ongedaan te maken is, maar daarna staat er wel *Ongedaan maken*; de vraag zegt dat nu ook.
- PNG of JPG is één keuze voor het tabblad *Uitsnede* en het Commons-concept (wens Olaf 8-12-2026): kies je het op het ene tabblad, dan staat het op het andere ook zo, en de extensie van de bestandsnaam volgt. Een uitsnede met een vorm gaat standaard als PNG (transparant buiten de vorm), zonder vorm als JPG. Een concept dat al als JPG was bewaard, blijft JPG tot je het verandert.
- Onder de bestandsnaam staat niet meer de uitleg van het formaat (*De rechthoek, zoals op Commons gebruikelijk …*; wens Olaf 8-12-2026).
- Het tabblad *Commons-concept* is rustiger opgebouwd (wens Olaf 8-12-2026): drie blokken met dezelfde rand en kop als op de andere tabbladen (*Bestand*, *Zo komt de uitsnede op Commons*, *Regio op het origineel*); *Voorstel van de app terugzetten* en *Wijzigingen worden vanzelf opgeslagen* op één regel; de bewerkingssamenvatting met een label. De nagebootste bestandspagina staat in een eigen venster met een adresbalk (*commons.wikimedia.org/wiki/File:…*, chip *Voorbeeld*) en de paginatitel zoals Commons die toont, zodat duidelijk is dat het een voorbeeld van een wikipagina is.
- Een categorie mag 255 tekens lang zijn (was 100), zoals een paginatitel op Commons (wens Olaf 8-12-2026).
- In *Soorten afbeelding* staat de punaise achter de tekst, voor de prullenbak bij een eigen soort (wens Olaf 8-12-2026).
- De alinea over de herkomst van de soortenlijst is uit het soortenvenster gehaald; ze staat nu in de documentatie (`docs/overdracht.md`; wens Olaf 8-12-2026).

## [0.59.0] - 2026-12-08

### Gewijzigd

- **De prompt voor een uitsnede aangescherpt** (backlog 18q, besluit Olaf 8-12-2026; `PROMPT_VERSION` 3):
  - de velden in de volgorde van denken: eerst de tekst in en rond het beeld, dan de beschrijvingen (de langste eerst), dan onderwerp, naam, soort, zekerheid en zoektermen; voorheen koos de AI eerst de soort, voordat hij had gekeken;
  - een soort die voor het bestand vaststaat, gaat mee als feit, in plaats van de lijst van soorten;
  - eigen soorten heten in de vraag naar hun naam (met hun Wikidata-omschrijving, die nu bij het toevoegen wordt bewaard), niet naar een kaal Q-nummer; het antwoord wordt terugvertaald naar het Q-nummer;
  - een persoon, heilige, plaats of gebeurtenis alleen bij naam als tekst, context of eenduidige attributen dat dragen;
  - wat *hoog*, *middel* en *laag* bij de zekerheid betekenen;
  - overschrijven: spelling zoals geschreven, regels gescheiden met ` / `, onleesbaar als `[?]`;
  - stijl: geen *Op deze afbeelding zien we*, tegenwoordige tijd, de techniek noemen als die te zien is.
  Een bewaard antwoord van de oude prompt wordt daardoor niet meer hergebruikt: opnieuw laten beschrijven kost weer geld.
- Een (i) bij *Denkniveau* (uitsnede en hele afbeelding) legt uit wat het denkniveau doet, waarvoor elk niveau goed is en waarom hoger meer kost; en een (i) bij *Aanwijzing voor de AI* hoe je een aanwijzing geeft: gewone tekst, geen lijst of AND/OR, met voorbeelden van waar ze goed voor is en wat ze niet doet. Eén gedeeld onderdeel voor zo'n (i): `FieldInfo.vue` (wens Olaf 8-12-2026).
- **Elk vrij invoerveld heeft een maximum en de teller** (wens Olaf 8-12-2026), met hetzelfde mechanisme als de aanwijzing: `:maxlength` uit `LIMITS` (`frontend/limits.js`) en `CharCount.vue`, die vanaf 80% laat zien hoeveel tekens je hebt. Nieuw erbij: de bestandsnaam (240), de reden bij een merk (300), maker en datum (500), het adres van een Commons-bestand (1000), de Wikidata-zoekvelden en de soortkiezer (100), de zoek- en filtervelden en de datum in de gestructureerde gegevens (100); de velden die al een maximum hadden, kregen de teller. Een test bewaakt dat elk nieuw veld het ook krijgt.

- De uitleg bij *AI-bijsturing* en bij de ruimte rond de uitsnede zei *De beschrijving die er nu staat, verandert niet*; dat was verwarrend (Olaf 8-12-2026). Nu staat er dat instellen alleen nog niets doet, dat pas de klik op *Beschrijf deze afbeelding (opnieuw)* een nieuwe beschrijving maakt, en dat de huidige dan bewaard blijft in de versiegeschiedenis. De uitleg noemt de vijf manieren om de AI bij te sturen, genummerd (1) tot (5) en elk een link naar zijn onderdeel, met als vijfde de prompt zelf aanpassen (wens Olaf 8-12-2026).
- Het kader *Achtergrond* is even breed als het kader met *AI-bijsturing* erboven en staat er dichter onder (12 pixels), met en zonder beschrijving (wens Olaf 8-12-2026).
- Staat er een soort vast voor het bestand, dan staat dat nu direct onder het punt *Soort* bij *Laten beschrijven*, in een lichtblauw kader met de punaise; *lijst van soorten* daarin opent het soortenvenster (wens Olaf 8-12-2026).
- De uitleg bij *AI-bijsturing* en bij de ruimte rond de uitsnede past zich aan: zonder beschrijving noemt hij *Beschrijf deze afbeelding* en *de beschrijving*, daarna *Beschrijf deze afbeelding opnieuw*, de nieuwe beschrijving en de versiegeschiedenis (wens Olaf 8-12-2026).

## [0.58.0] - 2026-12-08

### Toegevoegd

- *Meer Wikidata-items laden* onderaan elke Wikidata-keuzelijst (de zoekvelden en de soortkiezer): de lijst toont tien treffers, de knop haalt de volgende tien, zolang Wikidata er meer heeft (wens Olaf 8-12-2026). Na het laden schuift de lijst mee naar de eerste nieuwe treffer. De knop blijft onderaan in beeld als de lijst scrolt, is ook op de dev-server blauw, en werkt ook met Enter.
- Zijn alle treffers geladen, of is er niets gevonden, dan staat onderaan de lijst *Niet gevonden? Zoek „…” op Wikidata*: de zoekpagina van Wikidata (volledige tekst, items en lexemen) in een nieuw tabblad (wens Olaf 8-12-2026).
- Een klein zoekveld rechts boven de lijst in *Soorten afbeelding*: het zoekt in naam, Q-nummer en omschrijving van de vaste en eigen soorten (hoofdletters en accenten tellen niet), samen met het filter *Alle / Vaste lijst / Eigen*; wat het vond, is in de tekst gemarkeerd (`MarkedText.vue`, `highlight.js`). Het veld past in zijn kader, ook op de dev-server (wens Olaf 8-12-2026).
- **Een soort vastzetten voor een Commons-bestand** (wens Olaf 8-12-2026, backlog 18p): in *Soorten afbeelding* staat bij elke soort een punaise. Zet je een soort vast, dan krijgt elke uitsnede van dit bestand die je daarna laat beschrijven die soort, wat de AI ook kiest; wat de AI koos, blijft als eerdere soort (AI-versie) te zien. De vaste soort staat bovenaan de lijst, met een blauwe achtergrond; bij *Soort* in de beschrijving staat een punaise in plaats van het AI-merkje. Losmaken met dezelfde punaise, met *Ongedaan maken*. De uitleg bij *Laten beschrijven* noemt het, en zegt welke soort vaststaat. Al beschreven uitsneden houden hun soort. API: `GET`/`PUT`/`DELETE /bestand/{mid}/soort-vast`. `GET /wikidata/zoek` geeft tien treffers per keer met `verder`, en neemt `vanaf`.

### Gewijzigd

- Bij *Eigen soort toevoegen* krijgt een Wikidata-treffer die al een soort is een waarschuwingsteken en zegt hij waar hij staat: *staat al in de vaste lijst als „prent”* of *is al een eigen soort*. Zo'n regel is grijs en niet te kiezen, en de server weigert een dubbele soort (409), zodat een item nooit twee keer in de lijst komt (wens Olaf 8-12-2026).
- *Alle · Geen · Omkeren* staat er alleen bij twee of meer vinkjes; bij één (één voorstel, één object) doet het niets wat het vinkje zelf niet doet (wens Olaf 8-12-2026). `TickLinks.vue` regelt dat met `count`.

### Opgelost

- De keuzelijst van het zoekveld onder een rij (het potlood bij een voorstel of in *Gegevens van deze afbeelding*) had regels die over elkaar heen vielen: de opmaak van de lijst met uitsneden gold ook voor het menu. Nu ziet hij eruit als de andere Wikidata-keuzelijsten (Olaf 8-12-2026).

## [0.57.3] - 2026-12-08

### Gewijzigd

- *Gegevens van deze afbeelding*: het potlood bij een item opent het zoekveld voor een ander item en sluit het weer bij een tweede klik (tooltip *Zoeken sluiten, dit item houden*); de aparte link *Annuleren* onder het veld is weg (wens Olaf 7-12-2026).
- Zo ook bij *Soort* in het uitsnedevenster: de regel met de soort en het potlood blijft staan, de soortkiezer komt eronder, en een tweede klik op het potlood sluit hem zonder iets te wijzigen (tooltip *Sluiten zonder te wijzigen*); de knop *Annuleren* is weg. `EditPencil.vue` kan dat nu overal (`open`).

## [0.57.2] - 2026-12-07

### Gewijzigd

- In de keuzelijsten van de Wikidata-zoekvelden en de soortkiezer staat het Q-nummer rechts in elke regel, als link naar het item op Wikidata (nieuw tabblad); een klik erop kiest niets, een klik op de rest van de regel kiest het item zoals altijd. Eén gedeeld onderdeel voor zo'n regel: `WikidataMenuItem.vue` (wens Olaf 6-12-2026).
- Geen plaatjes (P18) meer in die keuzelijsten (Olaf: niet nodig; backlog 18m).
- Alle Wikidata-keuzelijsten hebben dezelfde regelafstand, die van *Zelf een Wikidata-item toevoegen* (wens Olaf); de regel (`.cc-wikidata-menu .cdx-menu .cdx-menu-item`) is nu specifieker dan die van Codex, zodat ze ook op de dev-server overal geldt.

### Opgelost

- Een voorstel voor *Beeldt af* dat je met de prullenbak weghaalde, kwam na herladen terug (bijvoorbeeld *Cloudy Sky*): het werd alleen in de pagina onthouden. Nu staat het bij het Commons-concept van de uitsnede (`voorstellen_verborgen`), zoals bij de hele afbeelding (`verborgen`); *Ongedaan maken* haalt het er weer uit (Olaf 6-12-2026). Wat je vóór deze versie weggooide, gooi je nog één keer weg.
- Items die al in *Beeldt af* van het concept stonden maar niet bij de voorstellen (zoals *zon* en *wolk*, zelf gezocht) hadden geen Wikidata-omschrijving; die komt nu ook, in de taal van de interface (`describeRows`).
- Het taalicoontje bij een omschrijving in een andere taal viel weg als de tekst werd afgekapt met …; het staat nu buiten de afgekapte tekst (voorstellen en *Gegevens van deze afbeelding*).

## [0.57.1] - 2026-12-06

### Gewijzigd

- De kostenvraag bij het beschrijven van een uitsnede zet wat de AI maakt in een opsomming (soort, onderwerp, beschrijving in vier lengtes, tekst in en rond het beeld, zoektermen voor *Beeldt af*), en zegt dat je de AI bij elke nieuwe versie kunt bijsturen onder *Opnieuw laten beschrijven*; wat er nu staat, blijft bij de eerdere versies (wens Olaf 6-12-2026). *soortenlijst* en *Opnieuw laten beschrijven* zijn daar links: ze sluiten de vraag (er wordt niets betaald) en openen de soortenlijst of wijzen met een blauw kader naar het blok om bij te sturen (`show()` bij `InfoDialog.vue`/`KindsInfo.vue`).

### Opgelost

- Schuiven met de lengte van een beschrijving die met de hand was aangepast gaf de rode melding *Er ging onverwacht iets mis* en liet twee lengtes over elkaar staan (sinds 0.57.0). Codex zet het element van een tooltip naast de knop, binnen wat Vue tekent; toen het potlood met zijn tooltip naar een andere lengte verhuisde, brak Vue halverwege af. Het tooltip-element staat nu in `<body>` (`frontend/tooltip.js`), met een test.

## [0.57.0] - 2026-12-06

### Toegevoegd

- **Eerdere onderwerpen** (wens Olaf 6-12-2026): het onderwerp van een uitsnede heeft eigen eerdere versies, ingeklapt direct onder het onderwerp (*Eerdere onderwerpen (n)*), net als de soort: elk met wie het maakte (AI of met de hand) en wanneer het vervangen werd, met *Deze gebruiken*, *Deze verwijderen* en vanaf 5 *Alle n verwijderen*, elk met *Ongedaan maken*. Een onderwerp komt erin zodra een nieuw AI-antwoord, een aanpassing met de hand of een eerdere beschrijving het vervangt. Server: `TEXT_HISTORIES`/`keep_texts` in `beschrijving.py` (via `versies.py`), routes `…/objecten/{id}/onderwerp/geschiedenis` (zelfde vorm als bij de soort).
- Namen van knoppen en instellingen in een uitleg zijn links die naar die plek wijzen, met een blauw kader (`pointTo`, wens Olaf): *Beschrijf deze afbeelding opnieuw* in de melding over de vier lengtes (wijst naar het blok *Opnieuw laten beschrijven*), en *Aanwijzing*, *Ruimte rond de uitsnede* en *Beschrijf deze afbeelding opnieuw* in de uitleg van dat blok; bij de hele afbeelding *Beschrijving opnieuw laten maken*.

### Gewijzigd

- **Met de hand aangepast per tekst** (wens Olaf 6-12-2026): in plaats van één pil onderaan de kaart staat direct achter elke tekst die met de hand is aangepast een klein grijs handje (Codex-icoon `hand`); wijs je het aan, dan zegt het wat, bijvoorbeeld *Met de hand aangepast: onderwerp* of *Met de hand gekozen: soort* (`HandEdited.vue`, Codex-tooltip). Bij de soort vervangt het de woorden *door de gebruiker gekozen*. Terug naar de AI-tekst gaat via de eerdere versies onder de tekst; bij de beschrijving van de hele afbeelding (die geen eerdere versies per tekst heeft) staat *Terug naar de AI-tekst* naast het handje. De melding *Tekst opgeslagen* met *Ongedaan maken* staat onder de tekst die je aanpaste.
- **De AI-versie blijft altijd bewaard** (wens Olaf 6-12-2026): bij de eerdere soorten, onderwerpen en beschrijvingen staat de versie van het AI-antwoord waar de huidige tekst op gebaseerd is vooraan, met de chip *AI-versie (standaard)* (Codex-`InfoChip` met het robot-icoon) en de uitleg dat ze altijd bewaard blijft; *Deze verwijderen* is daar uitgeschakeld. Zo kun je altijd terug naar wat de AI gaf. Oudere AI-antwoorden (sindsdien opnieuw gevraagd) en versies die met de hand zijn gemaakt, kun je wel verwijderen. Het verwijderen van alles heet nu *Alle n verwijderen* zonder die ene, met een tooltip dat de AI-versie blijft; vraag en melding noemen hetzelfde aantal. Een volle lijst laat eerst de andere vallen. De server weigert zo'n verwijdering met 409 `ai_version_kept` (`current_ai`/`_ai_answer` in `beschrijving.py`, `keep`/`kept` in `versies.py`). Een onderwerp dat al vóór deze versie met de hand was aangepast, toont zijn AI-tekst ook in de lijst.
- *Eerdere beschrijvingen* staat nu ingeklapt direct onder de beschrijving in plaats van onderaan bij *Achtergrond*, en toont het onderwerp niet meer (dat heeft eigen versies).
- De eerdere soorten, onderwerpen en beschrijvingen zien er hetzelfde uit (`VersionValue.vue`): de waarde in een wit vakje (zo springt ze eruit), in gewone letters met het Engels cursief eronder, en daaronder een kleine grijze regel met wie hem maakte en wanneer hij vervangen werd; geen vet en geen extra kopje meer.
- **Eerdere beschrijvingen zonder dubbelen** (wens Olaf 6-12-2026): een beschrijvingstekst staat er één keer in, en niet als hij gelijk is aan de huidige. Versies die alleen in onderwerp of soort verschilden (van toen die nog geen eigen versies hadden), worden niet meer getoond en niet meer bewaard: na elke wijziging ruimt de server ze op, en `flask --app app opruimen --echt` haalt ze uit de bestaande data (zonder `--echt` telt het ze). Een aanpassing van alleen het onderwerp maakt geen nieuwe versie van de beschrijving meer. *Deze gebruiken* bij een eerdere beschrijving zet alleen de beschrijving terug; onderwerp en soort blijven zoals ze zijn.
- Het potlood en het handje bij de beschrijving staan direct achter de tekst, net als bij het onderwerp.
- **Overal de Codex-tooltip** (wens Olaf 6-12-2026): alle uitleg bij het aanwijzen van knoppen, links en andere elementen in de Vue-onderdelen (ongeveer 120 plekken die `title` gebruikten) is nu de tooltip van Codex (`v-tooltip`, donker met witte letters, ook bij toetsenbordfocus) in plaats van de witte tooltip van de browser. Eén gedeelde directive, één keer geregistreerd voor elke app (`frontend/tooltip.js`, in `mount.js`): rond Codex' `CdxTooltip`, zodat een lege tekst geen leeg zwart vakje geeft. Alleen de kop van de pagina (Jinja: Commons-logo, *Inloggen*) houdt de tooltip van de browser.
- **Hele beschrijving wissen** zegt nu duidelijk wat er weggaat (wens Olaf 6-12-2026): soort, onderwerp en beschrijving samen, niet één ervan, elk met wat er nu staat (en de naam en de gelezen tekst als die er zijn). Wie maar één tekst kwijt wil, past die aan met het potloodje; met *Ongedaan maken* komt alles terug.

### Opgelost

- Het handje stond niet achter een met de hand aangepaste beschrijving van vóór de vier lengtes.
- In de uitleg vóór de eerste beschrijving stond weer een lege plek waar de link *lijst van soorten* hoort (sinds 0.56.0): `LinkedText.vue` gaf de slot een eigenschap `name` mee, en die hernoemde de slot zelf.

## [0.56.2] - 2026-12-06

### Gewijzigd

- **Soort kiezen en toevoegen in één veld** (wens Olaf 6-12-2026): het potlood bij *Soort* opent een Codex-zoekveld (`KindPicker.vue`: `CdxField` met `CdxLookup` en menugroepen) in plaats van een dropdown. Leeg toont het de hele lijst, de gekozen soort bovenaan; typen houdt de soorten die passen in naam, Q-id of (aan het begin van een woord) beschrijving, en daaronder komt de groep *Niet in de lijst? Nieuw van Wikidata*. Een klik op zo'n item voegt het toe als eigen soort (voor iedereen) en kiest het meteen, zonder extra vraag; *Ongedaan maken* zet de vorige soort terug en haalt het item weer uit de lijst. Het menu is compact: naam en (Q-id) op één regel, de Wikidata-beschrijving heel klein erachter, afgekapt met ….
- Venster *Soorten afbeelding* omgedraaid: bovenaan *Eigen soort toevoegen*, daaronder *Staat wat je zoekt er misschien al in?* met het filter en de lijst, elk in een eigen kader, los van de uitleg eronder (wens Olaf). Een Wikidata-treffer die al een soort is, heeft het merkje *staat al in de lijst* en is niet nog eens toe te voegen (`known` bij `WikidataLookup.vue`).
- De link naast de soort heet nu *soortenlijst bekijken en beheren* (wens Olaf).
- Links die knoppen zijn (`cc-link`) gedragen zich als een Codex-link: onderstreept bij hover, een focusrand voor het toetsenbord, grijs als ze uit staan.
- **Alle Wikidata-zoekvelden volgens Codex** (wens Olaf 6-12-2026): `WikidataLookup.vue` is nu een `CdxLookup`; de treffers staan in een Codex-menu (naam, (Q-id), de beschrijving klein erachter, afgekapt met …), net als bij de soort. Waar er plaatjes bij stonden, zijn het de miniaturen van het Codex-menu (zonder vergroting bij aanwijzen); een item zonder plaatje krijgt het Codex-plaatsvervangertje. Na het kiezen van een item om toe te voegen is het veld weer leeg; zolang het antwoord nog niet binnen is, staat er *Zoeken op Wikidata…* in plaats van *niets gevonden*.
- In een menu met groepen (de soort) springen de items in met een bolletje, en de uitleg van een groep is klein en grijs, zodat kop en uitleg niet op items lijken (wens Olaf). De uitleg zegt nu wat toevoegen betekent: het item wordt de soort van deze uitsnede en komt in de ene soortenlijst van de app, die andere gebruikers ook zien en waaruit de AI voortaan kiest.
- Een Wikidata-zoekopdracht geeft nu hooguit 15 treffers in plaats van 7; het menu toont er 10 tot 12 en scrollt (wens Olaf).
- **Lettergroottes volgens Codex** (wens Olaf): alle lettergroottes in `app.css` zijn Codex-tokens (`--font-size-x-small` 12 px, `-small` 14 px, `-medium` 16 px, …). Wat 13 px was, is 14 px; 11 px en kleiner werd 12 px; 15 px werd 16 px. *Eerdere soorten* (eerst een maat kleiner dan de rest) is 12 px.
- Het venster met alle soorten en de soortkiezer halen de soortenlijst bij het openen opnieuw op (gratis, `refreshKinds` in `kinds.js`), zodat ze ook soorten tonen die intussen in een ander tabblad of door een andere gebruiker zijn toegevoegd.
- Code: het zoeken op Wikidata tijdens het typen zit in `useWikidataSearch` (`frontend/wikidata-search.js`), gedeeld door `WikidataLookup.vue` en `KindPicker.vue`; soorten zoeken met `matchKinds` en `isKind` (`kinds.js`).

## [0.56.1] - 2026-12-06

### Documentatie

- README: soort afbeelding en het ene Wikidata-zoekveld bij *Wat de app nu doet*. CLAUDE.md: de bouwstenen voor soorten (`kinds.js`, `KindsInfo.vue`, `cutter/soorten.py`). Overdracht: wat open is bij 0.56.0. BACKLOG: 18k bijgewerkt (34 soorten) en 18m (plaatjes in de Wikidata-zoekvelden, wacht op Olaf). Functioneel ontwerp: de drie blokken van *Beeldt af* en de plek van de lengteschuif in het uitsnedevenster.

## [0.56.0] - 2026-12-06

### Toegevoegd

- **Soorten afbeelding herzien en uitbreidbaar** (wens Olaf, BACKLOG 18k), na een inventarisatie van de KB-bestanden op Commons (`docs/inventarisatie-soorten-kb.md`):
  - De vaste lijst heeft nu 34 soorten: vorm, techniek, genre of onderdeel van een pagina (onder meer handschrift, drukwerk, titelpagina, boekband, albumbijdrage, kaart, prent, houtsnede, centsprent, natuurhistorische plaat, initiaal, wapen, kalligrafie, inscriptie), elk met een Wikidata-item. Onderwerpen (persoon, gebouw, dier, plant) zijn eruit; die horen bij *Beeldt af*, en *portret* is de soort voor een persoon (wens Olaf 6-12-2026). Oudere beschrijvingen houden hun soort; *persoon* telt nog mee voor de persoonlijkheidsrechten. De AI krijgt bij elke soort een korte Engelse uitleg.
  - Zelf een soort toevoegen als Wikidata-item, in het venster met alle soorten; ze geldt voor de hele app (hooguit 25) en de AI kan haar vanaf de volgende vraag kiezen. Verwijderen kan, met *Ongedaan maken*. Server: `cutter/soorten.py`, API `GET/POST /soorten`, `DELETE /soorten/{q}`.
  - Zelf de soort van een uitsnede kiezen met het potlood bij *Soort*, uit de vaste en de eigen soorten, met *Ongedaan maken*. De vorige soorten staan bij *Eerdere soorten* (de laatste 5), met *Deze gebruiken*, *Deze verwijderen* en *Alle verwijderen*, zoals bij de andere eerdere versies (`versies.py`, `removeVersions`, `VersionCarousel`). API `PUT …/soort`, `…/soort/geschiedenis`.
  - Het venster met alle soorten: twee even lange kolommen, met het Wikidata-item als link, en een link naar de KB-categorie op Commons. *Lijst van soorten* in de uitleg onder *Laten beschrijven* opent het (zonder (i), als link in de zin); de voorbeelden daar staan in de lijst. In het venster staan bullets, een kleinere letter en achter elk Q-id de korte Wikidata-beschrijving in klein grijs: in de taal van de interface, anders de andere van Nederlands en Engels, anders de meertalige, anders geen (wens Olaf 6-12-2026). Boven de lijst een filter *Alle · Vaste lijst · Eigen*, met de aantallen (wens Olaf 6-12-2026); de uitleg bovenaan zegt waar het potlood staat om zelf een soort te kiezen; het venster heeft een vaste hoogte, zodat het filter op zijn plek blijft. Een eigen soort toevoegen staat in een eigen kader met een kop, met uitleg dat de soort voor alle gebruikers van de app geldt; de uitleg eronder is klein en grijs.
  - Twee Wikidata-items verbeterd na controle van alle items (wens Olaf): *natuurhistorische plaat* is nu Q11409001 (was Q63385677, wetenschappelijke tekening), *drukwerk* Q1261026 (was Q234460, tekst).
  - Gedeeld: `frontend/kinds.js` (de lijst voor de hele pagina) en `WikidataLookup.vue` (een zoekveld voor Wikidata-items); `InfoDialog.vue` kreeg een slot en een brede variant.

### Gewijzigd

- **Code: geen dubbele stukken meer voor hetzelfde werk** (wens Olaf 6-12-2026, BACKLOG 18l). Wat op meer plekken apart stond, zit nu op één plek: de voorstellen voor *Beeldt af* (`proposals.js`, uitsnede en hele afbeelding), tijden (`cutter/tijd.py`), Q- en M-id's (`cutter/ids.py`, `isQid`), bedragen (`priceLabel`), datums (`formatDate`, `locale`), taalkeuze (`inLanguage`), het uitvoeren van *Ongedaan maken* (`runUndo`, `undoLabel`, `UndoLink.vue`), tekst met links (`LinkedText.vue`), Wikidata- en Commons-links (`wikidataUrl`, `commonsFileUrl`, `pageImage`, `itemLogo`), plaatjes zonder beeld (`hideImage`), uitstellen (`useDebounce`), bezig en fout (`withBusy`), eigen prompts (`usePromptActions`), eerdere versies terugnemen (`versies.take`), JSON uit een AI-antwoord en kopieën (`json_object`, `copied`), AI-verbruik (`register_ai`), objecten wijzigen (`editing()`, `_find_listed`), de routes voor eerdere bijschriften, soorten en AI-aangevulde versies (`_object_history_routes`) en zeven dubbele CSS-regels. Ook: `soorten.py` gebruikt de gedeelde opslag (een onleesbaar bestand wordt bewaard in plaats van leeg), een ongeldig Q-id geeft overal dezelfde melding (`bad_qid`), labels en beschrijvingen vallen overal op dezelfde manier terug op een andere taal, en een categorielink naar Commons heeft weer een leesbare dubbele punt. Verder werkt de app hetzelfde.
- *Eerdere soorten* staat ingeklapt onder een kleine kop en klapt open zodra je een andere soort kiest (wens Olaf 6-12-2026). `VersionCarousel.vue` kan dat nu voor elke lijst van eerdere versies (`title`, `v-model:open`).
- Uitsnedevenster: de schuif *Uitgebreidheid* staat in de regel *Beschrijving*, direct boven de tekst die hij verandert, niet meer in de kop van de kaart. Bij alle schuiven staat de gekozen waarde naast de schuif in plaats van eronder, even breed als de langste waarde, zodat niets verspringt; op een smal scherm gaat de waarde onder de schuif (wens Olaf 6-12-2026). Eén plek: `DetailSlider.vue`.
- Code: een vervangen versie bewaren (bovenaan, elk één keer, met een maximum) gaat nu overal via één functie, `versies.keep`, bij beschrijvingen van uitsnede en hele afbeelding, prompts, AI-aangevulde versies, bijschriften en soorten; eerst had elk een eigen variant (wens Olaf 6-12-2026). In de app verandert niets.
- **Eén zoekveld voor Wikidata-items** in de hele app (`WikidataLookup.vue`, wens Olaf 6-12-2026): bij een eigen soort, *Beeldt af* in het uitsnedevenster en het Commons-concept, een ander item voor een rij, een item toevoegen bij het origineel en een waarde in de gestructureerde gegevens. Overal dezelfde vorm: een tekstveld met daaronder de treffers, het label als blauwe link, het Q-id tussen haakjes en de beschrijving, klein; met een plaatje van het item alleen waar dat al zo was, niet bij *Zelf een Wikidata-item toevoegen* in het uitsnedevenster (laadt te traag). De knop *Zoeken* en de aparte lijst eronder bij *Beeldt af* zijn weg: de treffers komen al tijdens het typen.
- Uitsnedevenster, tab *Beeldt af*: drie blokken met elk een eigen kader en kop: de voorstellen (met *Alle · Geen · Omkeren* onder de kolomkoppen), *Zoektermen opnieuw uit de beschrijving halen* en *Zelf een Wikidata-item toevoegen* (wens Olaf 6-12-2026). In de uitleg is *uitgebreide beschrijving* een link: naar het tabblad *Beschrijving*, met de schuif op de langste lengte (gratis) en de tekst aangewezen. Zonder beschrijving noemt de uitleg alleen de naam van de uitsnede, met een link om haar eerst te laten beschrijven.
- Soort van een beschrijving: "uit de lijst van n soorten" als link in woorden, in plaats van een (i) (wens Olaf) Het menu om zelf een soort te kiezen is compact: per soort één regel met naam, (Q-id) en de Wikidata-beschrijving heel klein, afgekapt met … (wens Olaf 6-12-2026) Het potlood opent het menu meteen, met de gekozen soort bovenaan.
- *Laten beschrijven*: elk punt van wat je krijgt begint met een vet steekwoord (**Soort**, **Onderwerp en beschrijving**, **Tekst in en rond het beeld**, **Zoektermen**), en de uitleg bij de soort zegt dat je zelf Wikidata-items aan de lijst kunt toevoegen (wens Olaf 6-12-2026).
- Kopblok: zolang een ander bestand laadt, staat er een skeleton in plaats van de naam, de id's en de chips van het vorige bestand (wens Olaf).
- *Uit Commons*, *Beeldt af, zonder regio*: de uitleg (losse items, in bulk, resultaten, nieuw item toevoegen) staat ingeklapt onder *Meer uitleg* (wens Olaf).
- *Beeldt af, zonder regio* met één item: geen vinkjes, geen *Vinkjes selecteren* en geen knop *Alle items lokaliseren*; het item zelf is de knop, met het bedrag erop. In de uitleg vervalt dan *In bulk* (wens Olaf).
- Uitsnede, *Laten beschrijven*: in de opsomming staat *Beeldt af (P180)*, zoals elders (wens Olaf).
- Uitsnede: een venster met alle soorten waaruit de AI kiest (`KindsInfo.vue`), met waarvoor de app de soort gebruikt (het label *Merk*, persoonlijkheidsrechten) en waar de lijst vandaan komt; ook naast de soort van een beschrijving (wens Olaf).

### Gerepareerd

- Tab *Beeldt af*: een item dat je zelf toevoegde, verdween uit de lijst als de voorstellen nog werden opgezocht, en na herladen; nu staat alles uit *Beeldt af* van het Commons-concept in de lijst.

### Documentatie

- Het formulier voor testronde 3 (BACKLOG 18j) is bijgewerkt: https://claude.ai/artifact/2nLhnDSTH9cV43yTLXMcLh (de nog open tests 4 en 12 van ronde 2, eerdere versies, het uitsnedevenster en het kopblok).
- BACKLOG 18k: soorten afbeelding aan Wikidata koppelen en uitbreidbaar maken.
- `docs/inventarisatie-soorten-kb.md`: welke soorten afbeeldingen in de KB-categorie op Commons staan (titels van 31.869 bestanden, gestructureerde gegevens van een steekproef van 3.000), als basis voor 18k (wens Olaf).

## [0.55.0] - 2026-12-03

### Gewijzigd

- Uitsnede, *Wat staat hierop?*: zonder beschrijving staat het blok *Laten beschrijven* bovenaan, naast het beeld dat de AI ziet, met de korte uitleg onder de kop en de knop direct eronder. Met een beschrijving staat eerst de beschrijving en daaronder *Opnieuw laten beschrijven*, met de uitleg hoe je een beter antwoord krijgt (de AI bijsturen via de tabel). Eén vraagblok, op zijn plaats gezet met een CSS-raster (wens Olaf).
- Wat je krijgt als je de AI een uitsnede laat beschrijven (soort, onderwerp en beschrijving, tekst, zoektermen voor *Beeldt af*) staat nu als opsomming onder de kop; *de soort* is uitgelegd: wat voor afbeelding het is, uit een vaste lijst, met de zekerheid, en hij gaat niet mee naar Commons (wens Olaf).
- De uitleg bij *Korte omschrijving* van een eigen prompt is nu even klein en grijs als de andere uitlegteksten (wens Olaf).
- Kopblok van het hoofdscherm rustiger en strakker (wens Olaf): op de eerste regel de bestandsnaam, met rechts *Bijsnijden in CropTool*, *Waar gebruikt* en *Geschiedenis* als stille Codex-knoppen met pictogram. Daaronder één kleine grijze regel met M-id, Q-id, maker en afmetingen, en daarna alleen de chips voor licentie en rechten. De metadata hebben één lettergrootte, grijze labels in een vaste kolom, en twee groepen met een dun kopje: *Op Commons* (met de licentiesjablonen bij de rechten) en *Werk op Wikidata* (naam en Q-id in het kopje). Op een smal scherm staan label en waarde onder elkaar.
- Een datum als `{{other date|decade|1920}}` wordt in het kopblok leesbaar getoond: *jaren 1920* / *1920s*, en *17e eeuw* / *17th century*. In de wikitekst voor Commons blijft het sjabloon staan.
- Metadata, *Beeldt af*: de Wikidata-items heten nu in de taal van de interface (in het Engels dus *car*, *pipe*, *father* …), zoals elders in de app; is er geen label in die taal, dan een andere taal met het taalmerkje (wens Olaf).
- Metadata, *Werk op Wikidata*, *Afmetingen*: naast hoogte (P2048) en breedte (P2049) nu ook lengte (P2043), diepte (P5524), dikte (P2610) en diameter (P2386), als Wikidata die heeft. Bijvoorbeeld *breedte 240 mm × lengte 300 mm* (wens Olaf).
- Kopblok: de chips voor licentie en rechten staan rechts naast het M-id en het Q-id, op dezelfde regel (wens Olaf).
- Kopblok: maker, datum en afmetingen in pixels staan nu in de metadata onder *Op Commons*, na de beschrijving; de grijze regel onder de bestandsnaam heeft alleen nog het M-id en het Q-id (en het aantal pagina's) (wens Olaf).

### Documentatie

- BACKLOG: 18c bijgewerkt (nog te doen: tests 4 en 12) en 18j toegevoegd (testlijst robuustheid, ronde 3, voor alles sinds 0.47.0); overdracht, README en CLAUDE.md naar 0.55.0.
- BACKLOG 18e (bezig-balk bij de knop) afgevinkt: bij hertest door Olaf staat de balk met teller recht onder de knop die erom vroeg.

## [0.54.1] - 2026-12-02

### Documentatie

- BACKLOG: nieuwe items 18g (venster op de pagina *Objecten* gelijktrekken), 18h (*Alle verwijderen* bij de eerdere beschrijvingen van de hele afbeelding) en 18i (blauw kader bij meer sprongen). CLAUDE.md noemt de gedeelde bouwstenen: `cutter/versies.py` en `removeVersions` voor eerdere versies, `pointTo`, `SidePanes.vue` en `magnifierAddress`. De overdracht noemt wat open staat.

## [0.54.0] - 2026-12-02

### Toegevoegd

- Uitsnede, *Bijschrift*: een eigen geschiedenis, zoals bij de beschrijvingen en prompts (wens Olaf). Elk nieuw bijschrift zet het vorige bij *Eerdere bijschriften*, met bolletjes om te bladeren, *Deze gebruiken*, *Deze verwijderen* en vanaf vijf *Alle n versies verwijderen*; na elke stap *Ongedaan maken*. API: `bijschrift_geschiedenis` op het object; `DELETE …/bijschrift/geschiedenis(/{versie})`, terugzetten met `POST …/bijschrift/geschiedenis {"terugzetten": true}`.

### Intern

- Eén plek voor alle eerdere versies (wens Olaf): `cutter/versies.py` (`forget`, `restore`) voor beschrijvingen van een uitsnede en van de hele afbeelding, prompts, AI-aangevulde versies en bijschriften; in de app `removeVersions` in `undo.js` (vragen, verwijderen, melding met *Ongedaan maken*) en `confirmDeleteAllVersions` in `confirm.js`, met de gedeelde `VersionCarousel.vue`. De losse varianten per soort zijn weg.

### Gewijzigd

- *Alle n versies verwijderen* verschijnt al vanaf vijf eerdere versies (was: vanaf zes), bij alle eerdere versies (wens Olaf).
- Uitsnede, tabblad *Uitsnede*: de keuze PNG of JPG staat onder de kop *De uitsnede*, bij het beeld dat ze verandert (wens Olaf).
- Uitsnede, tabbladen *Uitsnede* en *AI-aangevuld*: een duidelijke verticale lijn tussen de twee helften (onder elkaar: een lijn ertussen) (wens Olaf).
- Uitsnede, tabblad *Uitsnede*: de knoppen onderaan staan in een eigen kader *Met deze uitsnede*, zoals de andere blokken van het venster. Per rij een label (*Downloaden*, *Bekijken (nieuw tabblad)*, *Met AI*) met de knoppen in één kolom ernaast; *Naar de prullenbak* staat apart rechtsonder, onder een lijn (wens Olaf).
- *AI-aangevuld*, *Prompt aanpassen*: *Terug naar de prompt van de app* staat er alleen nog als het huidige beeld met een eigen prompt gemaakt is; anders deed het hetzelfde als *Wijziging ongedaan maken* (wens Olaf).

## [0.53.1] - 2026-12-02

### Gewijzigd

- Wat de gebruiker zelf deed, heet nu zo (wens Olaf): *door de gebruiker getekende rechthoek* (was: met de hand getekende rechthoek), en een object dat je aanwees heet *door de gebruiker aangewezen object*; als bron staat er *AI-beelddetectie, door de gebruiker aangewezen* (de AI vond de vorm, de gebruiker koos de plek). Overal waar de bron staat: venster, objectenlijst, pagina *Objecten*, tabel en legenda. Eén functie `sourceLabel` in `state.js`.

## [0.53.0] - 2026-12-02

### Toegevoegd

- Uitsnede, tabblad *Uitsnede*: op de hele afbeelding rechts staat een kruis (een horizontale en een verticale stippellijn) door de linkerbovenhoek van de uitsnede, met de coördinaten bij het kruispunt. Onder de kop rechts staat die hoek, onder de kop links de resolutie van de uitsnede; de regel *Positie* bij de gegevens vervalt daardoor (behalve in de prullenbak). *Positie* was de linkerbovenhoek, niet het midden (wens Olaf). `ZoomImage.vue` kreeg daarvoor `marker`.
- Uitsnede, *Eerdere AI-aangevulde versies*: vanaf zes staat er *Alle n versies verwijderen*, met een vraag vooraf en *Ongedaan maken*. Ook één versie verwijderen is nu ongedaan te maken. De vraag en de melding noemen wanneer de versie gemaakt is (wens Olaf). API: `DELETE …/aanvulling/geschiedenis`, terugzetten met `POST …/aanvulling/geschiedenis {"terugzetten": true}`.

## [0.52.0] - 2026-12-02

### Toegevoegd

- Uitsnede, tabblad *Uitsnede*: de hele afbeelding rechts schuift in met de knop *Inschuiven ›* rechtsboven het paneel, zoals de kolommen van het hoofdscherm. De uitsnede neemt dan de ruimte; een smalle strook *Hele afbeelding* opent haar weer. De browser onthoudt de keuze (wens Olaf).
- Uitsnede, tabblad *AI-aangevuld*: de AI-aangevulde versie staat naast de oorspronkelijke uitsnede, om te vergelijken; de oorspronkelijke schuift op dezelfde manier in (wens Olaf). Beide tabbladen gebruiken het gedeelde `SidePanes.vue`. De koppen boven de twee beelden zijn vet en iets groter; Onder de linker kop staan het AI-merkje, de waarschuwing, de resolutie van de aangevulde versie en *Toon wat de AI invulde*; onder de rechter kop de resolutie van de uitsnede. De twee beelden beginnen op één hoogte.
- Uitsnede, tabblad *AI-aangevuld*: *Opnieuw aanvullen met AI* staat nu in een eigen blok *Opnieuw laten aanvullen*, als hoofdknop; daaronder ingeklapt *Prompt aanpassen*, met de prompt van het huidige beeld meteen in een tekstvak. Een aangepaste prompt gaat mee als je op de knop klikt; *Wijziging ongedaan maken* en *Terug naar de prompt van de app* staan eronder. De prompt staat niet meer los bij de gegevens met een potloodje (wens Olaf).

## [0.51.0] - 2026-12-02

### Toegevoegd

- Uitsnede, tabblad *Uitsnede*: naast de uitsnede staat nu de hele afbeelding, met het masker en de omlijning van dit object. Ze opent ingezoomd op het object; zoom uit (of *Passend*) om het in de hele afbeelding te zien. In een smal venster staan ze onder elkaar (wens Olaf). `ZoomImage.vue` kan daarvoor een groot origineel tonen (`src-large`) en openen op een object (`focus`).

## [0.50.0] - 2026-12-02

### Toegevoegd

- *Eerdere prompts* (bij een uitsnede en bij de hele afbeelding): vanaf zes ook een knop *Alle n versies verwijderen*, met een vraag vooraf en *Ongedaan maken* (wens Olaf). Je huidige prompt blijft. API: `DELETE …/prompt/geschiedenis`, terugzetten met `POST …/prompt/geschiedenis {"terugzetten": true}`.

### Gewijzigd

- Eén eerdere versie verwijderen (beschrijving van een uitsnede of de hele afbeelding, of een eerdere prompt) is nu ook ongedaan te maken. De melding zegt welke versie weg is, bijvoorbeeld "Eerdere versie verwijderd: “nest met eieren van grote karakiet”, het AI-antwoord van 19 nov 2026, 12:35:04." Bij een uitsnede staat de melding boven de versies, dicht bij de knop (wens Olaf). API: dezelfde `POST …/geschiedenis {"terugzetten": true}`, en nieuw voor de hele afbeelding `POST …/inventaris/geschiedenis`. De vraag vooraf zegt niet meer dat terugzetten niet kan.
- Het venster om één eerdere beschrijving te verwijderen (uitsnede en hele afbeelding) noemt vetgedrukt welke versie: het AI-antwoord met tijdstip, of wanneer ze met de hand is aangepast en op welk AI-antwoord ze gebaseerd is (wens Olaf).
- Eerdere versies (beschrijvingen, prompts, AI-aangevulde versies): het prullenbakje bij een versie heet nu *Deze verwijderen*, naast *Deze gebruiken*. *Alle n versies verwijderen* staat apart onderaan, onder een lijn onder de bolletjes, zodat duidelijk is dat die knop over de hele lijst gaat (wens Olaf).

## [0.49.0] - 2026-12-02

### Toegevoegd

- **Elk tabblad van het uitsnedevenster heeft een eigen adres** (wens Olaf): zolang het venster open is, staat in het adres welk object en welk tabblad, bijvoorbeeld `?mid=M39968026&object=obj-…&vergroten=wat-staat-hierop&subtab=beeldt-af`. Woorden: `uitsnede`, `aangevuld`, `wat-staat-hierop`, `commons-concept`; bij *Wat staat hierop?* ook `subtab=beschrijving` of `beeldt-af`. Zo'n adres opent het venster meteen op dat tabblad; bij sluiten gaat dat stuk weer uit het adres. Oude links met `vergroten=1` of `vergroten=aangevuld` werken nog. De uitleg onder *Bijschrift* linkt naar het tabblad *Wat staat hierop?*.
- Uitsnede, *Eerdere beschrijvingen*: zijn er meer dan vijf, dan staat naast het prullenbakje een knop *Alle n verwijderen*. Eerst komt er een vraag; daarna blijft de melding met *Ongedaan maken* staan, waarmee ze allemaal terugkomen. De huidige beschrijving blijft (wens Olaf). API: `DELETE …/beschrijving/geschiedenis`, terugzetten met `POST …/beschrijving/geschiedenis {"terugzetten": true}`. De knop zit in de gedeelde `VersionCarousel.vue` (`delete-all-from`).

### Gewijzigd

- Uitsnede, *Achtergrond*: eerst *Huidige beschrijving: model, kosten en kwaliteit*, daaronder pas *Eerdere beschrijvingen* (wens Olaf). In dat blok staat eerst wanneer het AI-antwoord gemaakt is en wat het kostte, daarna waarom dit model.
- Uitsnede, *Bijschrift*: het veld, het prullenbakje en *Opslaan* staan op één rij. Onder het veld staat in gewone taal waar het voor is (wat er op de uitsnede staat in je eigen woorden; de AI krijgt het als hulp mee bij *Wat staat hierop?*; op Commons alleen zolang er geen AI-beschrijving is), met een voorbeeld in het lege veld (wens Olaf).
- Uitsnede, beschrijving: "uit het AI-antwoord van …" heet nu "met de hand aangepaste versie van het AI-antwoord van …", en bij de eerdere beschrijvingen en de kosten "gebaseerd op het AI-antwoord" (wens Olaf).

### Opgelost

- Uitsnede, beschrijving: de lengteschuif sprong onder de kop als de regel over de huidige versie lang was. Nu blijft hij ernaast staan en loopt die regel door op de volgende regel; alleen op een smal scherm gaat de schuif eronder (wens Olaf).

## [0.48.0] - 2026-12-02

### Toegevoegd

- Een eigen prompt kan een **korte omschrijving** krijgen: een titel, een paar steekwoorden of een versie (wens Olaf). Het veld staat onder de prompt, bij een uitsnede en bij de hele afbeelding, en kan zodra je de prompt hebt aangepast. De omschrijving staat in de kop van *Prompt aanpassen*, in de tabel naast de knop en boven elke eerdere prompt. *Deze gebruiken* en *Ongedaan maken* nemen haar mee. Alleen de omschrijving veranderen kan ook. Het venster om een eerdere prompt te verwijderen noemt haar omschrijving (vet) en wanneer ze bewaard is. Elke omschrijving is uniek: geef je een omschrijving die een andere prompt al heeft, dan zet de app er bij het bewaren een nummer achter, zoals (2) of (3). API: optioneel `"label"` bij `PUT …/prompt`; een gedeeld veld `PromptLabelField.vue`.

### Gewijzigd

- Uitsnede, AI-bijsturing: meer ruimte tussen het laatste blok en *Prompt aanpassen* (wens Olaf).
- Uitsnede, *Model, kosten en kwaliteit* (wens Olaf):
  - *de standaardvariant* linkt naar de prijzen en voorwaarden van Meta, net als *Contributor*;
  - er staat wanneer het AI-antwoord gemaakt is waar de beschrijving van uitgaat, en wat het kostte; is de beschrijving daarna met de hand aangepast, dan staat dat er apart bij, met het tijdstip;
  - *Verbruik* linkt naar de pagina Verbruik, gefilterd op dit bestand;
  - "953 tokens in, 2538 uit" is uitgeschreven: tokens naar het model (de vraag en het beeld) en terug (het antwoord, met het denkwerk); *tokens* linkt naar de prijzen van Meta, die per token rekent.
- Uitsnede: onder de kop *Beschrijving* staat welke versie de huidige is en wanneer ze gemaakt is (het AI-antwoord, en of en wanneer ze met de hand is aangepast). De huidige versie staat niet bij de eerdere beschrijvingen (wens Olaf). Na *Terug naar de AI-tekst* heet ze weer het AI-antwoord, niet meer met de hand aangepast; zo ook in de kostenregel en bij de eerdere beschrijvingen.
- Uitsnede, *Eerdere beschrijvingen*: elke versie noemt wat haar AI-antwoord kostte; een met de hand aangepaste versie noemt ook het AI-antwoord waar ze van uitging, met tijd en kosten. Eerst bleven de kosten onder het blok gelijk terwijl je door de versies bladerde: dat blok hoort bij de huidige beschrijving.

- Uitsnede, *Prompt aanpassen* werkt nu als bij de hele afbeelding (wens Olaf): openklappen toont de prompt die meegaat meteen in een tekstvak om aan te passen. Er is *Prompt bewaren*; bij een wijziging ook *Wijziging ongedaan maken*, en bij een eigen prompt *Terug naar de prompt van de app*. Zolang een wijziging niet bewaard is, staat de knop *Beschrijf deze afbeelding* uit, met een gele uitleg; de tabel naast die knop zegt dan "aangepast, nog niet bewaard". Eerst moest je een los potloodje vinden naast *Tonen*. Andere zoektermen vullen het tekstvak met de nieuwe prompt van de app, behalve als je er zelf in aan het typen bent.
- Uitsnede, AI-bijsturing: de uitleg zegt niet meer "geldt voor de volgende vraag", maar wanneer het telt: als je weer op *Beschrijf deze afbeelding (opnieuw)* klikt; de beschrijving die er nu staat, verandert niet (wens Olaf). De uitleg noemt ook de juiste onderdelen (zoektermen en denkniveau in plaats van de lengte).

## [0.47.0] - 2026-12-02

### Toegevoegd

- Een link die naar een deel van de pagina wijst, zet daar even een blauw kader omheen, brengt het in beeld en zet de cursor in het veld (`frontend/point-to.js`; wens Olaf). Eerst bij de uitsnede: elk punt in de lijst naast de knop *Beschrijf deze afbeelding (opnieuw)* is een link die AI-bijsturing openklapt bij dat onderdeel (bij Prompt en de groep ook het prompt-deel). Nu ook bij de bestaande sprongen: Zoeken (na *niets gevonden*), Aanwijzen of tekenen, de AI-suggesties, een deel van *Wat staat hierop?* en een nieuwe taal voor een caption.

### Gewijzigd

- Uitsnede: de knop en de bijsturing van de volgende vraag staan naast elkaar (onder elkaar als het venster smal is); de bijsturing is een tabel met twee kolommen, onderdeel en waarde (wens Olaf).
- Uitsnede: de samenvatting onder de kop AI-bijsturing is weg; de lijst naast de knop toont dezelfde instellingen al, en volgt ze terwijl je ze verandert (wens Olaf).

## [0.46.0] - 2026-12-02

### Opgelost

- Uitsnede: aan de lengteschuif trekken liet de beschrijving knipperen en verspringen. Elke stap bewaarde de lengte op de server en de antwoorden kwamen door elkaar terug. Nu toont de schuif de lengte meteen, en bewaart de app de gekozen lengte pas als de schuif stilstaat; het vak is zo hoog als de langste lengte, en het blok met de schuif heeft een vaste breedte, zodat de schuif en de tekst niet meer verspringen (wens Olaf).
- Uitsnede: links in het venster stond een witte waas met een pijl naar links. De inspringing van de subtabbladen maakte hun balk breder dan het venster, zodat Codex zijn schuifpijl toonde; de inspringing zit nu op het eerste tabblad.

### Gewijzigd

- ***Beeldt af* overal cursief met een hoofdletter** (wens Olaf): in alle uitleg, mouse-overs, meldingen, bevestigingen en (i)-vensters (49 teksten, NL en EN) staat *Beeldt af* (of *Beeldt af (P180)*) cursief, zonder aanhalingstekens. Een stuk tussen `*sterretjes*` in een vertaling staat cursief, tussen `**dubbele**` vet: één gedeelde helper (`frontend/emphasis.js`, `EmText.vue`) voor tekst, meldingen (`NoticeList`, `UndoMessage`), `ConfirmDialog` en `InfoDialog`; in een mouse-over of aria-label gaan de sterretjes eruit (`plainText`). Namen van kolommen, tabbladen en eigenschappen (bijv. het tabblad *Beeldt af (P180)*) bleven zoals ze waren.
- De kop *Voorstellen voor Beeldt af (P180)* (uitsnede, tabblad *Beeldt af (P180)*, en *Naar Commons*) schrijft *Beeldt af (P180)* cursief met een hoofdletter, zonder aanhalingstekens (wens Olaf).
- Uitsnede, tabblad *Beschrijving*: *Achtergrond* (eerdere beschrijvingen; model, kosten en kwaliteit) staat nu in een eigen kader, net als *Opnieuw laten beschrijven* (wens Olaf).
- Uitsnede, AI-bijsturing: in elk blokje staat de uitleg direct onder de kop, klein en grijs zoals een beschrijving in Codex; de kop *Denkniveau* staat netjes in zijn blokje in plaats van op de rand (wens Olaf).
- Uitsnede, *Opnieuw laten beschrijven*: onder de knop een opsomming van de AI-bijsturing waarmee de volgende vraag gaat (aanwijzing, zoektermen voor *Beeldt af (P180)*, denkniveau, ruimte rond de uitsnede, eventueel groep, prompt), in plaats van een korte regel naast de knop (wens Olaf).
- Uitsnede, AI-bijsturing: de vier manieren om de AI bij te sturen (aanwijzing, zoektermen voor *Beeldt af*, denkniveau, ruimte rond de uitsnede) staan elk in een eigen blokje (wens Olaf).
- Uitsnede, AI-bijsturing: de schuif heet nu "Zoektermen voor *Beeldt af (P180)*", met hoofdletter en P-nummer, en *Beeldt af (P180)* cursief (wens Olaf). Een naam tussen sterretjes in het label van een schuif staat cursief (`DetailSlider.vue`).

## [0.45.0] - 2026-12-02

### Toegevoegd

- **Invoerfilter** (backlog 18d, wens Olaf): elke tekst die binnenkomt, gaat op de server door `cutter/invoer.py`. Emoji, onzichtbare tekens (zoals tekens voor de schrijfrichting of zonder breedte) en stuurtekens gaan eruit; tekens als ©, °, é, ♀ en ♂ blijven. Korte velden worden één regel. Maximale lengte: naam, zoekterm en eigen zoekwoord 100 tekens, hint voor de AI 300, bijschrift 250, lange teksten 20.000 op de server; daarboven 400 `input_too_long`. In de app neemt elk veld niet meer tekens aan dan zijn maximum (`frontend/limits.js`), met een tellertje vanaf 80% (`CharCount.vue`).
- Je hint voor de AI gaat als citaat tussen `<<<` en `>>>` in de prompt; hij kan de vorm van het antwoord niet veranderen en het citaat niet zelf afsluiten.

### Gewijzigd

- Uitsnede, *Opnieuw laten beschrijven*: eerst de knop, daaronder de AI-bijsturing (wens Olaf).
- Uitsnede, tabblad *Beschrijving*: de beschrijving staat helemaal in beeld, zonder schuifbalk; het vak groeit mee met de lengte (wens Olaf; was een vaste hoogte).
- Uitsnede, *groot bekijken*: naast het beeld staat nu eerst de uitgebreide beschrijving (NL en EN), om mee te lezen; daaronder, zoals eerder, de tekst die de AI in en rond het beeld las (wens Olaf).
- Uitsnede, tabblad *Beschrijving*: in drie blokken (wens Olaf). De beschrijving staat in één kader, met in de kop de lengteschuif en onderaan een grijze balk met *Terug naar de AI-tekst*, *Beschrijving wissen* en de melding met *Ongedaan maken*; daaronder een kader *Opnieuw laten beschrijven* met de AI-bijsturing en de knop; onderaan, onder een lijn, *Achtergrond* met de eerdere beschrijvingen en model en kosten.
- Uitsnede: de subtabbladen *Beschrijving* en *Beeldt af (P180)* onder *Wat staat hierop?* zijn kleiner en springen in, zodat ze er duidelijk onderdeel van zijn (wens Olaf).
- Uitsnede, tabblad *Beeldt af (P180)*: de voorstellen staan in vaste kolommen, zodat de Q-ids en de prullenbakjes onder elkaar staan; het zoeken naar een ander item (potlood) klapt open onder het item zelf, niet meer als kolom rechts (wens Olaf).
- *AI-suggesties voor deze afbeelding*: vond de AI geen tekst in of rond de afbeelding, dan staat de regel daarover niet meer in de opsomming (wens Olaf).
- Een beschrijving van vóór de vier lengtes: de schuif voor de lengte is uitgeschakeld en staat op de lengte die er is; de waarschuwing eronder staat er dan steeds en zegt waarom (wens Olaf). Die waarschuwing en die over een lege lengte staan cursief op een gele achtergrond (om op te letten, FO 10.4). De uitleg onder de knoppen zegt dan ook dat de beschrijving maar één lengte heeft en wat opnieuw laten maken oplevert. Bij de hele afbeelding en bij een uitsnede.

## [0.44.1] - 2026-12-01

### Opgelost

- **Dubbelklikken op een knop met een venster** (bijv. *Geselecteerde groeperen*): het venster bleef niet staan, want de tweede klik viel op de achtergrond die er net onder kwam (testlijst robuustheid, test 3, Olaf). Vlak na het openen negeert elk venster een klik op zijn achtergrond (`guardBackdrop` in `movable.js`); Escape en het kruisje werken gewoon.
- **Hernoemen van een object dat in een ander tabblad in de prullenbak ging** (test 4): de server wijzigde het gewoon. Nu weigert de server elke wijziging aan een object in de prullenbak, behalve terugzetten (409 `object_in_trash`); de app laadt de lijst opnieuw en zet de rode melding in de lijst, op de plek waar het object stond (wens Olaf).

### Gewijzigd

- Meldingen over één object (hernoemen, de vorm weghalen) staan in de objectenlijst onder dat object, niet meer boven de lijst; is het object weg, dan op de plek waar het stond, anders onderaan (wens Olaf).
- *Beeldt af, zonder regio*: na de eerste alinea meteen de vinkjesregel (*alle aan · alle uit · omkeren*) en de items, met daaronder de knop voor alle items; de uitleg over losse items, in bulk, de resultaten en nieuwe items staat onder de knoppen (wens Olaf).

## [0.44.0] - 2026-11-19

### Toegevoegd

- **Taalicoontje bij een vervangende taal** (wens Olaf): staat een naam of beschrijving van Wikidata niet in de taal van de interface, dan volgt een klein taalicoontje; de mouse-over zegt in welke taal de tekst wel staat (bijv. "Niet in het Nederlands op Wikidata; dit is de tekst in het Engels (en)"). Eén gedeelde component (`LanguageMark.vue`), op alle plekken met zo'n vervanger: de *beeldt af*-knoppen in het detectiepaneel (ook de namen bij *Staat al op Commons*), het venster *Objecten lokaliseren*, *Naar Commons* (stap 1 en 2), de voorstellen in het tabblad *Beeldt af (P180)* van een uitsnede en de naam van het werk in de bestandsgegevens. Vervangt het oude taalcodetje bij items zonder Nederlands of Engels label.
- **Q-ids zijn links naar Wikidata** (wens Olaf): overal waar de app een Q-id toont (de voorstellen bij een uitsnede, *Naar Commons* stap 1, 2 en de controle, de zoekresultaten, het werk, de bron van een tekst), opent een klik het item in een nieuw tabblad. Eén gedeelde component (`QidLink.vue`).
- API: elke *beeldt af*-verklaring in `sdc` en in `op_commons` van `GET …/origineel` heeft nu `labels` (per taal: `nl`, `en`, `mul`, `andere`); het werk heeft `labels` (`nl`, `en`).

### Gewijzigd

- **Objecten lokaliseren** toont de items in de taal van de interface (bijv. *Grote karekiet, vogelnest, ei, riet*) en niet meer de Engelse zoekwoorden voor SAM; zonder Nederlands label het Engelse, met het taalicoontje (wens Olaf). SAM krijgt nog steeds de Engelse woorden; die staan onder *AI-bijsturing*. Een woord dat je daar verandert, staat in de lijst zoals je het typte.
- **Kruisje van een compacte melding** (bijv. *De beschrijving is klaar.*): klein en verticaal in het midden van de balk; het hing over de onderrand (wens Olaf).

## [0.43.0] - 2026-11-17

### Toegevoegd

- *Wat staat hierop?* van een uitsnede: in *AI-bijsturing* nu ook het *Detailniveau* van de zoektermen voor *beeldt af* (alleen het hoofdonderwerp, tot 3, tot 10, tot 20) en het *Denkniveau* (laag, middel, hoog, elk met zijn prijs), zoals bij de afbeelding als geheel (wens Olaf). API: `detailniveau` en `redeneren` bij `POST …/objecten/{id}/beschrijving`, `kosten_per_redeneren` in de GET.
- Tabblad *Beeldt af (P180)*: de knop *Zoektermen uit de beschrijving halen* laat de AI uit de uitgebreide beschrijving die er al is de zoektermen halen, met het aantal van de schuif. Alleen de tekst gaat mee, geen afbeelding, dus goedkoper dan opnieuw beschrijven (betaald, met bevestiging). API: `POST …/objecten/{id}/beschrijving/zoektermen`.

### Gewijzigd

- Beschrijvingen van Wikidata-items tonen in de taal van de interface, anders in de andere van Nederlands en Engels, anders in een andere taal (de, fr, es, it, la); labels ook met het meertalige label (wens Olaf). Geldt voor *Naar Commons* en het tabblad *Beeldt af (P180)*.
- Eén AI-merkje in de kop *Voorstellen voor 'beeldt af'*, met uitleg over alle voorstellen, in plaats van een merkje bij elk item (wens Olaf).
- *Bulkacties*: "Doe iets met meerdere objecten tegelijk" (was "veel"; wens Olaf).

## [0.42.0] - 2026-11-17

### Toegevoegd

- *Wat staat hierop?* > *Beeldt af (P180)* van een uitsnede: kant-en-klare voorstellen, zoals voor de hele afbeelding (wens Olaf), al opgezocht op Wikidata, met een thumbnail van het item (met vergrootglas), de Q-id en de beschrijving. Ze komen uit de naam van de uitsnede (bijv. *boy*), een item dat ze al heeft, en de AI-beschrijving. Een vinkje zet het item meteen in *beeldt af* van het Commons-concept. De AI noemt nu als zoektermen ook alles wat de uitgebreide beschrijving noemt (hooguit 10, in dezelfde vraag). Het vergrootglas en het kiezen van het beste Wikidata-treffer zijn gedeelde code (`zoom.js`, `ItemZoom.vue`, `bestHit`).

- *Wat staat hierop?*: de beschrijving van een uitsnede komt nu in één vraag in alle vier de lengtes, zoals bij de afbeelding als geheel (wens Olaf): *Kort*, *Normaal*, *Commons-caption* (hooguit 250 tekens) en *Uitgebreid*. De schuif *Uitgebreidheid* met de Commons-schakelaar staat boven het antwoord en wisselt gratis; elke lengte houdt haar eigen aanpassingen. Het Commons-concept neemt de alinea als beschrijving in de wikitekst en de Commons-caption als caption in de gestructureerde gegevens. De schuif en de schakelaar zijn één gedeelde component (`DescriptionLength.vue`). API: `PATCH …/objecten/{id}/beschrijving` met `beschrijvingsniveau`. Niets verspringt als je de schuif verzet: de beschrijving staat in een vak van vaste hoogte, het label onder de schuif is altijd één regel, en de melding dat een lengte ontbreekt staat in dat vak.

### Opgelost

- Kies je bij *Nieuwe beeldt af* met het potlood een ander Wikidata-item, of komt een gekozen item terug uit het concept, dan toont de regel nu ook de beschrijving van dát item (was die van het eerst gevonden item). De beschrijvingen staan in de taal van de interface, ook bij AI-zoektermen (die werden in het Engels opgezocht). Nieuw: `GET /api/v1/wikidata/items?ids=…` (gratis).

### Gewijzigd

- De *Bulkacties* (Beschrijven, Ontdubbelen, Groeperen, Prullenbak) staan altijd zichtbaar direct onder de lijst met uitsneden, niet meer in een uitklapper (wens Olaf).
- Stap 1: bij een item dat nog niet gelokaliseerd is, staat nu *Nu lokaliseren* (wens Olaf). Dat bewaart je keuzes als concept, sluit het venster en opent *Uit Commons* > *Beeldt af*, waar je het item laat zoeken of zelf een kader tekent. Staat *Uit Commons* dicht op slot, dan gaat het toch open; je opgeslagen slot blijft gelden na herladen.
- Stap 1: het vinkje staat nu in de kolom *Locatie (kader) toevoegen*, met die woorden ernaast, en *Alle · Geen · Omkeren* staat in de kop van die kolom (wens Olaf). Zo is duidelijk dat het vinkje de locatie toevoegt.
- Stap 2 (*Nieuwe beeldt af*) heeft nu dezelfde vorm als stap 1 (wens Olaf): een omkaderd blok met een tabel met vaste kolommen (item met herkomst, Q-id, beschrijving, *met locatie (kader)*, prullenbak). Het zoekveld om een item toe te voegen staat bovenaan, zoals *Search to add items* op Commons. De thumbnails in stap 1 zijn net zo groot als in stap 2, met dezelfde vergroting bij aanwijzen.

## [0.41.0] - 2026-11-13

### Gewijzigd

- **Gestructureerde gegevens van deze afbeelding** (*Naar Commons*) in vier stappen (wens Olaf), met een stapbalk bovenaan en *Vorige* / *Volgende* onderaan: 1. *Al op Commons*: wat er al als *beeldt af* staat, opgemaakt als het tabblad *Structured data* op Commons en in dezelfde volgorde; bij wat ook op de afbeelding gevonden is een vinkje om de plek toe te voegen, met *Alle · Geen · Omkeren*; de rest blijft zoals het is. Zonder *beeldt af* op Commons valt deze stap weg; 2. *Nieuwe beeldt af*: de voorstellen, met of zonder plek, en een eigen item; 3. *Bijschriften*; 4. *Controleren*: precies wat er op Commons zou veranderen, met *Aanpassen* per deel en de bewerkingssamenvatting. Er wordt nooit iets verwijderd. De lange lijst bovenaan is vervangen door een korte uitleg per stap. Het venster heeft in elke stap dezelfde hoogte, zodat de kop en de stapbalk niet verspringen.
- In dit venster heet de plek van een object op de afbeelding (P2677) nu *locatie (kader)*, niet meer *plek* (wens Olaf).
- In stap 1 staan de items waar een kader bij kan bovenaan, en hun vinkjes staan standaard aan: je vinkt uit wat niet klopt (wens Olaf; was standaard uit).
- Stap 1 is een tabel met vaste kolommen: item, Q-id, de **beschrijving van het Wikidata-item** (in de taal van de interface; zonder beschrijving leeg), de stand op de afbeelding en *kies welke*. *Niet gevonden* heet nu *nog niet gelokaliseerd* (met uitleg in de tooltip).
- **Kiezen welke objecten een kader krijgen** (wens Olaf): elk gelokaliseerd item heeft een uitklapper met zijn objecten (miniatuur en vinkje, *Alle · Geen · Omkeren*); het vinkje bij het item staat half aan als je er een paar kiest. Alle gekozen kaders komen als eigen kwalificatoren P2677 op de bestaande verklaring; er komen geen extra verklaringen voor hetzelfde item (besluit Olaf; P2677 mag meer waarden hebben, al tekent Commons die dan niet als gele kaders). Het concept bewaart per item de gekozen objecten (`positie_bij_bestaande: [{q, objecten}]`; een kale Q-id van eerder blijft werken).
- **Het concept is duidelijker** (wens Olaf): opent het venster een bewaard concept, dan zegt een gele melding dat bovenaan, met de datum en *Opnieuw beginnen* (met *Ongedaan maken*); na het bewaren zegt de melding waar het staat en hoe je verder gaat. Onderaan, klein: *Wat is een concept?* (wat, waar: `uitvoer/<M-id>/pagina_<n>/origineel.json`, en hoe terughalen), wanneer het bewaard is en *Download als JSON*.
- Wijs je in die uitklapper een miniatuur aan, dan verschijnt een vergroting van de uitsnede (tot 420 pixels), zoals bij de afbeeldingen van de items (wens Olaf).
- *Alle · Geen · Omkeren* staat links, direct boven de vinkjes die het zet (stap 1 en 2).
- De eerste kolom heet nu *Afbeeldingenbibliotheek* (Engels *Image library*; was *Bekeken*): je werkvoorraad (wens Olaf).
- De middelste kolom heet nu *Afbeelding beschrijven en objecten vinden* (was *Beschrijven en vinden*; wens Olaf).

### Toegevoegd

- **Bijschriften in elke taal** (wens Olaf): *Taal toevoegen* (een taal uit de lijst of een taalcode) en zelf schrijven. Bijschriften die op Commons al in een andere taal staan, zijn nu ook te wijzigen (standaard *Bestaande houden*). De API neemt elke taalcode aan (`de`, `zh-hans`). Hulpfuncties in `frontend/original.js`, de stapbalk in `StepBar.vue`.

## [0.40.7] - 2026-11-13

### Gewijzigd

- De vaste zin *Deze suggesties horen bij de afbeelding, niet bij de objecten …* onder de uitleg van *AI-suggesties voor deze afbeelding* is weg (wens Olaf).
- *Verbruik* > *Over deze modellen*: een alinea over wat de prijs van een vraag aan Muse Spark bepaalt: het model, dat de app per bestand kiest (Contributor bij publiek domein zonder rechtenlabels), en het denkwerk bij *AI-bijsturing* (standaard *Gemiddeld*).
- In de uitleg bovenaan *AI-suggesties voor deze afbeelding* zijn *beschrijving*, *tekst* en *zoektermen* klikbaar: een klik klapt dat deel hieronder open en schuift ernaartoe (wens Olaf).

## [0.40.6] - 2026-11-13

### Toegevoegd

- **Robuustheid** (wens Olaf): de foutafhandeling in de hele app nagelopen en uitgebreid, met tests voor elke verbetering en voor randgevallen (backend 83 nieuwe tests in `tests/test_robuustheid.py`, frontend 21 nieuwe tests). Een fuzz-test die alle API-routes met rare invoer bestookt, vond eerst 89 crashes en nu geen.
  - Backend: één gedeelde, atomische manier van lezen en schrijven (`cutter/opslag.py`): nooit meer half geschreven bestanden; een beschadigd `objecten.json` of cachebestand maakt de pagina niet onbruikbaar (er blijft een kopie `.kapot-…` bewaard); vreemde antwoorden van Commons (HTML, lege imageinfo) en van de Meta-API (geen JSON, NaN, vreemde kaders, rare tokens) geven een duidelijke fout; beschadigde of enorme afbeeldingen, gekke invoer (te lange ids, oneindige getallen, lijsten waar tekst hoort) geven een 400 in plaats van een crash; elke onverwachte fout komt als JSON (`internal_error`), met aparte codes voor een volle schijf, een bezette opslag en te grote verzoeken (5 MB); betaalde SAM-aanroepen reserveren nu ook vooraf; een id die zowel op de pagina als in de prullenbak staat wordt correct behandeld.
  - Frontend: `api.js` met duidelijke foutcodes ook bij HTML- of lege antwoorden, een time-out en herhaling voor GET-verzoeken (nooit voor betaalde of wijzigende verzoeken); een vangnet dat een onverwachte fout als één rode melding toont; antwoorden die binnenkomen nadat je naar een ander bestand of een andere pagina ging, komen niet meer op de verkeerde plek; geen dubbele betaalde aanroepen meer door dubbelklikken; snel achter elkaar aanvinken klopt; een object dat elders verwijderd is, ververst de lijst; de viewer slaat kapotte kaders over; onzichtbare tekens tellen niet als invoer.
- **Gele melding bij een beschadigd objectenbestand** (besluit Olaf): kon de app het `objecten.json` van een pagina niet lezen, dan opent de pagina leeg en blijft een kopie `objecten.json.kapot-…` op de server. De pagina (`GET …/pagina/{n}`) noemt die kopieën nu (`beschadigd`), en de app zegt het met een gele melding boven de objecten, met de naam van de kopie en het tijdstip. Wegklikken onthoudt de app in deze browser, per kopie.
- In het backlog: dezelfde robuustheidstests op Toolforge en met meerdere gebruikers (18a), en de *Testlijst robuustheid* die Olaf nog moet doorlopen (18b).
- **Leesbare namen voor items zonder Nederlands of Engels label** (wens Olaf): *Beeldt af, zonder regio* toont dan het meertalige label (`mul`), anders een label in een andere taal met een taalmerkje (bijv. *Flugzeug* `de`), en pas als laatste het Q-nummer. Zonder Engels label krijgt de knop een ⚠: een klik opent het venster met *Zoekwoorden voor SAM* open en vraagt om een Engels zoekwoord (SAM zoekt in het Engels), zodat er nooit op een Nederlands woord of een Q-nummer betaald wordt.

### Gewijzigd

- **Naar Commons**: de korte uitleg in het paneel zegt nu concreet wat de knop doet (bij *Beeldt af* de Wikidata-items van de objecten, waar mogelijk met hun plek, en een bijschrift in het Nederlands en Engels; jij kiest en keurt goed). De lijst van wat terug kan staat niet meer in het paneel, maar bovenaan het venster dat de knop opent (wens Olaf). Eén hulpfunctie voor zo'n lijst met opsommingen (`bulletList` in `text.js`).
- De uitleg bovenaan *AI-suggesties voor deze afbeelding* staat, zodra de AI heeft gekeken, in de verleden tijd en zegt wat er werkelijk is: een beschrijving in vier (of minder) lengtes of geen, wel of geen tekst uit de afbeelding, het aantal zoektermen of geen, en of daarmee al objecten gevonden zijn (wens Olaf).
- De schuif **Detailniveau** staat niet meer in het paneel, maar altijd in het venster waar je de kosten bevestigt: bij *Wat staat op deze pagina?* (de eerste keer, beschrijving en zoektermen samen), bij *Zoektermen laten maken* en bij *Zoektermen opnieuw laten maken*. De eerste keer zonder *AI-bijsturing*: dan gaat altijd de prompt van de app mee, en staat de schuif op *Normaal* (wens Olaf). *Wat staat op deze pagina?* noemt in drie punten wat de AI maakt: de beschrijving in vier lengtes, de tekst in of rond de afbeelding, en de zoektermen, met de schuif onder dat laatste punt. De uitleg bovenaan *AI-suggesties voor deze afbeelding* noemt dezelfde drie punten.

### Opgelost

- Na het bevestigen van *Zoektermen laten maken* (en de andere knoppen met een kostenvenster in het paneel) liep er geen bezig-balk bij de knop, alleen de knop werd grijs: het paneel koppelde de balk alleen aan een klik van minder dan 1,5 seconde geleden, en het venster zat ertussen. Nu hoort de eerste bezig-periode na een klik bij die klik (gevonden door Olaf).
- Bij *Wat staat op deze pagina?*, *Zoektermen/Beschrijving opnieuw laten maken* en het lokaliseren liep de bezig-balk al achter het venster, voordat je iets bevestigd had. Nu verschijnt die pas na je bevestiging (gevonden door Olaf); de andere acties met een venster deden het al zo.
- De bedragen bij de beschrijving in het paneel (*Wat staat op deze pagina?*, *Beschrijving/Zoektermen opnieuw laten maken*) en bij *Beschrijven* in bulk gingen uit van het standaardmodel. Bij een publiek-domeinbestand zonder rechtenlabels gebruikt de app het goedkopere model Contributor, dus het bedrag in het paneel (bijv. US$ 0,0114) week af van dat in het venster (US$ 0,0007). Nu nemen ze het bedrag dat de server voor dit bestand opgeeft (gevonden door Olaf).

## [0.40.5] - 2026-11-13

### Gewijzigd

- **Elk venster is versleepbaar** (wens Olaf): niet alleen de vergroter en *Gestructureerde gegevens*, maar ook alle bevestigingsvensters, *Objecten laten beschrijven*, *Objecten lokaliseren*, *… opnieuw laten maken* en de uitleg achter een ⓘ. Je sleept aan de titelbalk, maakt groter of kleiner aan de randen, en een dubbelklik op de titelbalk zet het terug in het midden. Eén stuk code voor alle vensters (`movableDialogs` in `movable.js`), ook voor vensters die later opengaan.

## [0.40.4] - 2026-11-13

### Gewijzigd

- Alle meldingen van de bulkacties (beschrijven, ontdubbelen, groeperen, prullenbak) staan nu op één vaste plek **boven** de tabbladen, zodat ze altijd in beeld zijn, en zien er allemaal hetzelfde uit (wens Olaf).

## [0.40.3] - 2026-11-13

### Toegevoegd

- In *Objecten laten beschrijven* (bulk) staat vooraan elke rij een **vinkje**, standaard aan: zo laat je één object toch weg (wens Olaf). *Alle · Geen · Omkeren* staat boven de tabel. De knop *Beschrijven (n)* en het bedrag tellen mee; zonder vinkje staat de knop uit. De tabel toont nu ongeveer zes rijen voor hij scrolt. De kolommen staan in dezelfde volgorde als de velden onder *AI-bijsturing*: aanwijzing, lengte, ruimte. Dezelfde vinkjes staan in de andere bulkvensters (de knop staat uit tot er genoeg aangevinkt zijn): *Groeperen* (minstens twee), *naar de prullenbak* (selectie, alles, per soort) en op de pagina *Objecten* *naar de prullenbak* en *definitief verwijderen* van wat de filters tonen; de zin en de knop tellen mee.
- **Ook gevonden als gaat mee naar de AI** (wens Olaf): de woorden waarmee SAM een object ook vond (bijv. *sailor hat* bij een hoed) staan in de prompt van *Wat staat hierop?*, in de zin over de detectie, met hun zekerheid. Onder *AI-bijsturing* in de vergroter staat welke woorden meegaan. Een weggehaald woord gaat niet mee. Omdat de prompt verandert, is de volgende vraag over zo'n object een nieuwe vraag.
- **AI-bijsturing bij het lokaliseren** (wens Olaf): het venster voor het zoeken met de AI-beelddetectie (SAM) heeft, dichtgeklapt, *Zoekwoorden voor SAM*: je past elk Engels zoekwoord aan voor je zoekt (bijv. 'white sailor hat' in plaats van 'sailor hat'). SAM kent geen prompt of denkniveau; het woord is zijn opdracht. Wat een aangepast woord vindt, telt onder de oorspronkelijke zoekterm (`zoekterm` blijft, het woord staat in `label` en `zoekwoord`), dus de knop van die term houdt zijn aantal, en een *beeldt af*-item blijft gekoppeld. Het bedrag rekent mee met de woorden. Het venster verschijnt nu bij elke zoekopdracht met woorden, ook in de proefmodus. In de API: `als` ({zoekwoord: zoekterm}) bij POST `…/detecties`.

### Gewijzigd

- De schuif *Detailniveau* staat alleen in het paneel zolang er nog geen zoektermen zijn; bij *Zoektermen opnieuw laten maken* staat hij in het venster, en de uitleg en de prompt van de app volgen hem daar (wens Olaf).
- Na **groeperen** een groene melding ("8 objecten zijn gegroepeerd tot ‘…’") met *Ongedaan maken*, die de groep weer opheft (wens Olaf). Ook *Groep opheffen* in de lijst geeft een groene melding.
- Meldingen verdwijnen niet meer vanzelf: ook een groene blijft staan tot je hem met het kruisje wegklikt (eerst verdween hij na 4 seconden; wens Olaf).
- Elke melding van de vier bulkacties (beschrijven, ontdubbelen, groeperen met *Ongedaan maken*, naar de prullenbak met *Ongedaan maken*) staat nu op één plek: onder de tabbladen van de bulkacties, één tegelijk, tot je hem wegklikt (wens Olaf). Eerder stonden die van de prullenbak bovenaan de kolom.
- *Alle zoektermen verwijderen* toont de zoektermen die weggaan als losse punten (bij meer dan 8 in twee kolommen, bij meer dan 16 in drie), en zegt dat de beschrijving van de hele afbeelding blijft staan (wens Olaf).

### Opgelost

- Na een dubbelklik op de kop (terug naar het midden) was een verplaatsbaar venster, zoals *Gestructureerde gegevens van deze afbeelding*, niet meer groter of kleiner te maken tot je het versleepte (gevonden door Olaf).

## [0.40.2] - 2026-11-13

### Toegevoegd

- **Koppen in AI-bijsturing** (wens Olaf): overal waar *AI-bijsturing* staat (vergroter, *Beschrijven* in bulk, beschrijving of zoektermen van de afbeelding opnieuw) is de rangorde gelijk: *AI-bijsturing* het grootst, de onderdelen (aanwijzing, lengte, ruimte, denkniveau, prompt) kleiner, uitleg en keuzes nog kleiner, en de inhoud iets ingesprongen. In *Beschrijven* heet *Instellingen voor de AI* nu ook *AI-bijsturing*.
- **Prompt aanpassen hoort bij AI-bijsturing** (wens Olaf): in het venster voor de beschrijving of de zoektermen van de afbeelding en in de vergroter (*Wat staat hierop?*) staat *Prompt aanpassen* nu dichtgeklapt onderaan *AI-bijsturing*, onder de lichtere knoppen (aanwijzing, denkniveau, lengte, ruimte). In de vergroter was het een aparte rij *AI-prompt* boven de bijsturing. De kop van *AI-bijsturing* noemt ook of er een eigen prompt geldt.
- **AI-bijsturing bij opnieuw laten maken** (wens Olaf): het venster voor de beschrijving of de zoektermen heeft, dichtgeklapt, een *Aanwijzing voor de AI* voor deze ene vraag en een keuze voor het **denkniveau** (*Laag*, *Middel*, *Hoog*), met per niveau de prijs; het bedrag op de knop volgt mee. In de API: `aanwijzing` en `redeneren` bij POST `…/inventaris/{deel}`, en `kosten_per_redeneren` in GET `…/inventaris`.
- **Eigen prompt ook voor de zoektermen** (wens Olaf): *Zoektermen opnieuw laten maken* opent hetzelfde venster, met een eigen prompt en eerdere prompts los van die van de beschrijving; de prompt van de app volgt het detailniveau. De API-routes gelden nu per deel: `…/inventaris/{deel}/prompt`.
- **Eigen prompt voor de beschrijving van de hele afbeelding** (wens Olaf): *Beschrijvingen opnieuw laten maken* opent een venster met wat er gebeurt en de kosten; daarin, dichtgeklapt als verfijning, *Prompt aanpassen* met *Prompt bewaren*, *Terug naar de prompt van de app* en de eerdere prompts. Alleen een bewaarde prompt gaat mee: aangepast maar niet bewaard zet *Beschrijvingen maken* uit. Elke toets telt als aanpassing, ook een spatie aan het eind (ook bij de eigen prompt van een object); *Deze gebruiken* bij een eerdere prompt maakt die meteen de bewaarde prompt. De vraag bij het verwijderen van een eerdere prompt toont die prompt in een eigen blokje (ook in de vergroter). De eerste beschrijving gaat altijd met de prompt van de app. Nieuw in de API: `GET`/`PUT`/`DELETE …/inventaris/beschrijving/prompt` en `DELETE …/inventaris/beschrijving/prompt/geschiedenis/{versie}`.
- In de vergroter heeft *Wat staat hierop?* twee subtabbladen (wens Olaf): **Beschrijving** en **Beeldt af (P180)** met de voorstellen voor *beeldt af*.
- Bij **groeperen en ontgroeperen** een wachtmelding met voortgangsbalk over de afbeelding en onder de bulkknoppen, tot het nieuwe masker (of de losse maskers) binnen is en meteen te zien is (wens Olaf).
- De **lijst met objecten** is hoger of lager te maken: sleep de grijze lijn eronder omhoog of omlaag (of gebruik de pijltjestoetsen); een dubbelklik geeft de lijst weer de ruimte van de kolom. De hoogte wordt in de browser onthouden (`cc-hoogte-objecten`; wens Olaf).

### Gewijzigd

- Het **denkniveau** van de AI-beeldbeschrijving is standaard *Middel* (`medium`) in plaats van *Laag*, voor alle beschrijvingen en zoektermen (besluit Olaf). Iets duurder (een paginabeschrijving ongeveer US$ 0,0007 in plaats van 0,0005), wel zorgvuldiger. Bij opnieuw laten maken kies je per vraag. Wie `BEELDMODEL_REDENEREN=low` in zijn `.env` heeft staan, moet dat aanpassen.
- De vinkjes *Toon alleen deze maskers* tellen een **groep** als één object (wens Olaf): met een eigen naam of met leden van één soort alleen onder die soort. Groepeer je *car* en *wheel* tot *car-group*, dan verdwijnt het vinkje *car* en telt *wheel* één minder; ontgroeperen zet ze terug. Alleen een groep van verschillende soorten zonder eigen naam telt nog onder de soorten van zijn leden, anders toonde geen vinkje hem.
- **Tijdstempels tot op de seconde** (wens Olaf): eerdere prompts, eerdere beschrijvingen (van objecten en van de afbeelding), aangevulde versies en de lijst *Bekeken* tonen nu ook de seconden, via één functie `formatStamp` (`i18n.js`). *Verbruik* had ze al.
- De schakelaar *Commons-caption* bij de beschrijving van de afbeelding en in het venster *Beschrijven* staat nu direct achter de schuif *Uitgebreidheid*, kleiner en met het Commons-logo in kleur erachter: de schuif noemt de lengte al, dus *Commons-caption* staat er niet meer twee keer (wens Olaf).
- **Eerdere versies** van een beschrijving (van de afbeelding en in het vergrootglas) tonen hun velden apart, elk met een klein kopje: soort of onderwerp, beschrijving, en de tekst in en rond het beeld in een eigen blokje (regel voor regel); de datum en het model staan los eronder (wens Olaf).
- De uitleg bovenaan *AI-suggesties voor deze afbeelding* noemt in twee punten wat de AI maakt: de beschrijving in vier lengtes, en de zoektermen (wens Olaf).
- **Wat weggaat staat in het venster** (wens Olaf): bij het verwijderen van een eerdere prompt, een eerdere of de huidige beschrijving (van een object of de afbeelding), een AI-aangevulde versie, de zoektermen, een object uit de prullenbak, de hele prullenbak en een afbeelding uit *Bekeken* toont de vraag wat er weggaat: de tekst in een eigen blokje, of de afbeelding (groter als het er één is). *Huidige beschrijvingen verwijderen* (eerst *Beschrijvingen verwijderen*, wat ook de eerdere leek te bedoelen; nu overal enkelvoud: *Huidige beschrijving verwijderen*, net als *Beschrijving opnieuw laten maken* en *Beschrijving maken*, wens Olaf) noemt onder *Dit gaat weg* drie velden, elk met een vet kopje en wat er nu staat in een eigen grijs blokje: de soort, de beschrijving in vier lengtes en de gelezen tekst (regel voor regel); de eerdere beschrijvingen blijven. Nieuw in `confirm.js`: `askRemoval`, `quote` en `fields`.
- **Bevestigingsvensters** volgen één opbouw (wens Olaf): de titel, dan in één korte zin wat de actie doet, dan (bij een lijst objecten na die lijst) een eigen alinea met wat je verder moet weten: terugzetten, kosten, wat blijft, de maskers bij groeperen en ontgroeperen. `askConfirm` kreeg daarvoor `note`. Nagelopen voor alle vragen: prullenbak, definitief verwijderen, groeperen, ontgroeperen, versies, beschrijvingen en zoektermen wissen, concept terugzetten en de kosten van SAM, Muse Spark en Muse Image.
- Opgeruimd, zonder ander gedrag (ronde 1, laag risico): dubbele code samengevoegd.
  - Frontend: één `storage.js` voor wat de browser onthoudt (alle sleutels en formaten gelijk), `kindsOf` voor de objecten per zoekterm, `KindLinks.vue` voor de regels *Per soort* in de bulk-tabs, `priceLabel` voor "gratis" of het bedrag, één `restoreIds` voor terugzetten uit de prullenbak, *Gebruik* en de prullenbak in `VersionCarousel` zelf met één bevestigingsvraag, `movableDialog` voor de verplaatsbare vensters, het potlood in de vergroter via `EditPencil`, `commonsFileUrl` voor links naar Commons, en dubbele CSS-regels samengevoegd.
  - Backend: `sharded` en `cached_bytes` voor beelden in de cache (paden op schijf gelijk), `encode` voor beeld naar bytes, `export.rect` ook voor de uitsnede, `_apply_hand_edit` voor aanpassingen met de hand, één limiet voor captions, één lijst interne labels, één Q-id-patroon (`sdc.QID`), `effort_of` en `verbruik.kind_of` hergebruikt; `meta_sam.decode_mask` (alleen nog door tests gebruikt) weg; de nep-sessies van de tests in `conftest.py`.

### Opgelost

- Na het bewaren (of terugzetten) van een eigen prompt in het vergrootglas zei het venster *Objecten laten beschrijven* bij dat object nog "van de app" tot je de pagina opnieuw laadde (gevonden door Olaf).

## [0.40.1] - 2026-11-12

### Toegevoegd

- Een **slotje** helemaal rechts in de titel van elk van de vijf uitklappers van het detectiepaneel (*Van Commons*, *AI-suggesties*, *Zoeken*, *Aanwijzen of tekenen*, *Naar Commons*): op slot blijft de uitklapper uitgevouwen of ingevouwen zoals hij was, ook na opnieuw laden en bij een andere afbeelding, en vouwt de titel hem niet meer in of uit (wens Olaf). Ook de links van de app zelf (bijv. *Zoek het* na niets gevonden) vouwen hem dan niet uit; ze scrollen er alleen naartoe. Bewaard in de browser (`cc-uitklap-vast`). Het ⓘ-venster van elke uitklapper legt het slotje uit en zegt hoe het nu staat.

### Gewijzigd

- **Kleuren van meldingen** volgen één regel (besluit Olaf, Codex): rood alleen als er iets misging, geel voor wat je moet weten of ongedaan kunt maken, groen als het lukte. *Naar de prullenbak* (ook in bulk en op de pagina *Objecten*), *samengevoegd*, *al in de prullenbak*, *hernoemd en gekoppeld* en *bestand hernoemd* waren grijs en zijn nu geel; *geen dubbelingen* en *al beschreven* waren rood en zijn nu geel; *kopiëren mislukt* was geel en is nu rood.
- De melding onder een knop in het detectiepaneel (gevonden, samengevoegd, in de prullenbak met *Terugzetten*, niets gevonden met de andere wegen) is één onderdeel in plaats van zes kopieën; onder *Zoeken* staat bij niets gevonden geen link meer naar *Zoeken* zelf (wens Olaf).
- Opgeruimd na de vereenvoudigingen: het zoekveld naast de afbeelding slaat nu ook bij een **groep** met een eigen naam de AI-zoekterm over (zoals de pagina *Objecten* en de export al deden); de oude eigen zoekwoorden van de *beeldt af*-knoppen worden uit de browser gewist; negen ongebruikte vertalingen zijn weg.
- Het veld *AI-hint* bij Aanwijzen en bij Tekenen is alleen te gebruiken als de schakelaar erboven aanstaat; anders staat het grijs (wens Olaf).
- Alle korte zoek- en hintvelden hebben een kruisje om ze leeg te maken, zoals het zoekveld boven de objecten al had: *Zoeken*, de AI-hints bij Aanwijzen en Tekenen, de hint bij *Beschrijven* (ook in bulk), het zoeken naar een *beeldt af*-item of een categorie, en het zoeken bij *Gegevens van het origineel* (wens Olaf). Velden met een beschrijving, bijschrift of naam krijgen het niet.

## [0.40.0] - 2026-11-12

### Toegevoegd

- **AI-hint bij Aanwijzen en Tekenen** (wens Olaf): typ een woord, bijv. *auto*, en de AI-beelddetectie zoekt daarnaar. Bij Aanwijzen houdt de app alleen de vondst onder je klik (één aanroep; gratis als het woord al gezocht was); bij Tekenen gaat alleen de rechthoek met wat ruimte naar SAM en krijgt het object zijn vorm (één aanroep; zonder hint en met Shift-slepen blijft tekenen gratis). Het object krijgt het woord als zoekterm. API: `"hint"` bij `punt` en `rechthoek`.

### Gewijzigd

- De knoppen voor de beschrijving van de hele afbeelding staan in het meervoud (*Beschrijvingen laten maken*, *Beschrijvingen opnieuw laten maken*, *Beschrijvingen verwijderen*; Engels *Generate descriptions*, …): één aanroep maakt alle vier de lengtes (wens Olaf).

## [0.39.2] - 2026-11-12

### Gewijzigd

- Zoeken in de objecten (naast de afbeelding, op de pagina *Objecten* en `q` bij de export) kijkt niet meer naar de zoekterm van de AI als je het object een eigen naam gaf: *car* vindt niet langer de *suitcase* die als *cardboard box* gevonden was (wens Olaf).
- *Alleen deze maskers tonen* geeft elk object precies één vinkje: de naam die je het gaf, anders de zoekterm (wens Olaf). Een hernoemd object telt niet meer ook onder zijn zoekterm (*cardboard box* hernoemd tot *suitcase*), en de woorden van *Ook gevonden als* tellen hier niet meer mee (*suitcase2* gaf anders ook een vinkje *suitcase*); bij de zoektermen tellen ze nog wel.
- Zijn de aangevinkte AI-zoektermen al een keer gezocht, dan heet de knop *Alle objecten opnieuw lokaliseren* (of *Gekozen termen opnieuw lokaliseren*), zoals bij de items van *Beeldt af* (wens Olaf).

## [0.39.1] - 2026-11-12

### Toegevoegd

- Onder de AI-zoektermen staat een regel: *Niet goed? Haal het object rechts weg. Iets anders zoeken? Gebruik Zoeken of Aanwijzen of tekenen*, met links naar die blokken.
- Vindt een zoekactie iets dat in de prullenbak ligt, dan staat in de melding een knop *Terugzetten uit de prullenbak*; de melding zegt daarna zelf hoeveel er terug zijn (wens Olaf). *Niets nieuws voor …* heet nu *Geen nieuwe objecten voor …: wat de AI vond, was er al*, zodat het niet meer als een fout leest.

### Verwijderd

- De potloodjes bij de AI-zoektermen (wens Olaf): een term is wat de AI zei, het getal telt de objecten van dat woord. Een eigen woord gaf veel complexiteit, zoals een knop *sky* die eigenlijk *driveway* was. Een fout object haal je rechts weg; iets anders zoek je met *Zoeken* of *Aanwijzen of tekenen*. De eigen woorden die de browser nog had, worden vergeten.

### Gewijzigd

- De knoppen bij *Staat al op Commons* tonen de naam van het item op Commons (*stairs*), niet het woord van de AI (*staircase*, nu in de tooltip); twee AI-woorden voor hetzelfde item geven één knop (wens Olaf).
- De beschrijving van de hele afbeelding staat per taal in een vak met een vaste hoogte, dat scrolt als de tekst langer is; het potlood en het AI-merkje staan ernaast. Schuiven met *Lengte* verandert de hoogte van de pagina dus niet meer (wens Olaf).
- Terwijl de AI de afbeelding opnieuw beschrijft, staat de wachtbalk direct onder *Beschrijving opnieuw*, niet meer onder de tekst (wens Olaf).
- De zoektermen onder *Staat al op Commons* zijn gedimd (minder fel groen, wat grijzer), omdat je er niet op kunt klikken (wens Olaf).
- De gekozen stand van een schuif (lengte, detailniveau) staat altijd op een eigen regel onder de schuif; een lange stand zoals *Commons-caption (hooguit 250 tekens)* sprong eerst van naast de schuif naar eronder (wens Olaf).

### Gerepareerd

- Een AI-zoekterm die je met het potlood een eigen woord gaf, telde de objecten van beide woorden: *driveway*, hernoemd tot *sky*, toonde *sky 2* bij één object *sky*. Het getal telt nu alleen het woord op het knopje (wens Olaf).
- Een antwoord van de AI dat geen JSON is, of een beschrijving zonder tekst, gold als een goed antwoord: het werd bewaard en in de cache gezet, zodat *Wat staat op deze pagina?* daarna gratis hetzelfde kapotte antwoord teruggaf. Nu volgt een melding (502 `unreadable_answer`) met de vraag het opnieuw te proberen; de aanroep is wel geboekt, er wordt niets bewaard.
- Liet de AI één lengte leeg, dan zei de app dat de beschrijving van vóór de vier lengtes was. Nu zegt hij dat de AI deze lengte niet gaf.

## [0.39.0] - 2026-11-12

### Toegevoegd

- De beschrijving van de hele afbeelding komt in één AI-aanroep in alle vier de lengtes (kort, normaal, Commons-caption, uitgebreid; wens Olaf). De schuif *Lengte* wisselt er gratis en meteen tussen. Elke lengte houdt zijn eigen aanpassingen met de hand en zijn eigen AI-origineel; *Eerdere beschrijvingen* bewaart de vier samen als één versie. *Naar Commons* gebruikt de lengte Commons-caption. Een beschrijving van vóór deze versie heeft alleen zijn eigen lengte; de app zegt dat op de andere standen. API: `beschrijvingen` in het overzicht en `beschrijvingsniveau` bij `PATCH …/inventaris`. Eén lengte opnieuw vragen kost iets meer uitvoer dan voorheen; eerder opgeslagen antwoorden gelden voor de nieuwe vraag niet.

## [0.38.1] - 2026-11-11

### Gewijzigd

- *Wat staat op deze pagina?* maakt de beschrijving van de hele afbeelding voortaan als Commons-bijschrift: zo rijk mogelijk, nooit langer dan 250 tekens, zodat hij zo naar de gestructureerde gegevens op Commons kan (wens Olaf). Een andere lengte kies je daarna met de schuif bij de beschrijving. De kostenbevestiging en de uitleg zeggen dit; een eerder gemaakt overzicht houdt zijn eigen lengte.
- De zoektermen onder *AI-suggesties voor deze afbeelding* staan in twee blokken (wens Olaf): *Staat al op Commons* (wat de AI zag en het bestand al als *beeldt af* heeft; knoppen die niets doen, groen met het aantal gekoppelde objecten; lokaliseren gaat onder *Van Commons*) en *Nieuw, nog niet op Commons* (met vinkje en potlood; alleen deze gaan mee met *Alle objecten lokaliseren*). Het merkje *op Commons* is daarmee weg.
- *Van Commons > Beeldt af* is alleen lezen (wens Olaf): het potloodje om het zoekwoord van een item te veranderen is weg; de AI zoekt op het Engelse label. Eerder ingestelde zoekwoorden (in de browser) tellen niet meer, ook niet bij het koppelen door hernoemen. De uitleg eindigt met *Nieuw item toevoegen?* en drie wegen als links: de *AI-suggesties*, *Zoeken* en *Aanwijzen of tekenen* (wens Olaf).
- *Zoeken* heeft een tip als het bestand *Beeldt af*-items heeft: vond de AI een item niet onder zijn eigen naam, zoek dan met een ander woord en hernoem het gevonden object naar dat item; dan wordt het eraan gekoppeld (wens Olaf).

## [0.38.0] - 2026-11-11

### Toegevoegd

- Nieuwe schermafbeeldingen (11 november 2026, versie 0.38.0) in de README en de rondleiding op de projectsite: tien schermen, waaronder *Beeldt af* lokaliseren, *Naar Commons*, het objectenoverzicht als lijst en de changelog met facetten; een nieuwe `carrousel.gif`. README en beginpagina van de site noemen de nieuwe functies; de documentatie-index op de site zegt per document wat erin staat en bij welke versie hij hoort.
- Een beschrijving van de afbeelding die als Commons-bijschrift is gemaakt (hooguit 250 tekens), telt de tekens terwijl je de samenvatting met de hand aanpast; te lang kan niet worden opgeslagen (wens Olaf).
- Hernoem je een object (potlood) naar het woord van een *Beeldt af*-item (label of zoekwoord, hoofdletters tellen niet), dan wordt het ook aan dat item gekoppeld: het telt daar mee (groen) en gaat met zijn kader naar Commons. Een koppeling aan een ander *Beeldt af*-item vervalt. Met een melding en *Ongedaan maken*. API: `"item"` bij `PATCH …/objecten/{id}` (wens Olaf: *child 3* hernoemd tot *doll*).

### Gewijzigd

- De kostenbevestiging van *Wat staat op deze pagina?* noemt de drie dingen die de AI maakt als opsomming (wens Olaf).
- De knoppen *Beschrijving opnieuw* en *Verwijderen* lopen in een smalle kolom door op een nieuwe regel in plaats van afgekapt te worden.
- *Toevoegen aan gestructureerde gegevens (op Commons)* is uitgeschakeld zolang er niets toe te voegen is (geen objecten, geen AI-suggesties en geen bijschrift op Commons om met de hand te herschrijven), met de reden eronder (wens Olaf).
- Elk uitklapblok begint met een korte uitleg in één stijl (wat je er doet, en wat er daarna gebeurt): *Van Commons*, *AI-suggesties voor deze afbeelding*, *Zoeken*, *Aanwijzen of tekenen*, *Naar Commons*, *Kleurenlegenda*, *Bulkacties* en *Opslaan en exporteren* (wens Olaf).
- *AI-suggesties voor deze afbeelding*: de zin dat de suggesties bij de afbeelding horen (en hoe je ze weghaalt), staat er pas als er suggesties zijn, niet bij de eerste vraag (wens Olaf).
- De (i)-uitleg kan sub-opsommingen hebben (regels met `  - `); bij *Naar Commons* zo voor beeldt af (items uit Commons krijgen een kader; andere objecten worden reconciliatievoorstellen, je kiest zelf het best passende Wikidata-item) en de vier keuzes voor bijschriften (wens Olaf).
- *Naar Commons*: de uitleg onder de knop als opsomming (beeldt af, bijschrift), met *kader* in plaats van *plaats*, en een kortere knop: *Toevoegen aan gestructureerde gegevens (op Commons)* (de kop zegt al *Naar Commons*; wens Olaf).

## [0.37.0] - 2026-11-10

### Toegevoegd

- Lokaliseren met woorden waar SAM op deze afbeelding al naar zocht, vraagt eerst: *Bewaarde antwoorden gebruiken* (gratis) of *SAM opnieuw vragen* (betaald, met het bedrag; meestal hetzelfde resultaat). API: `"vers": true` bij `POST …/detecties`, `?vers=1` en `in_cache` bij de raming (wens Olaf).

### Opgelost

- Na *Deze afbeelding opnieuw beginnen* kon lokaliseren mislukken met *Er ging iets mis* (twee keer, bovenaan): Windows hield de verwijderde mappen vast, omdat de Vite-dev-server ook `uitvoer/` volgde. Vite volgt de datamappen niet meer, opnieuw beginnen zet de map eerst opzij, een map in gebruik geeft een duidelijke melding, en een fout bij lokaliseren staat onder de knop (wens Olaf).

### Gewijzigd

- De knop *Toevoegen aan de gestructureerde gegevens van deze afbeelding (op Commons)* staat niet meer onder *AI-suggesties voor deze afbeelding*, maar in een eigen uitklapblok *Naar Commons*, als laatste onder *Beschrijven en vinden*: ook wie geen AI gebruikte (alleen items uit Commons lokaliseerde of het bijschrift aanpaste), vindt hem nu. Met een (i) en een algemenere uitleg (wens Olaf).
- *Bijsnijden in CropTool* is geen uitklapblok meer onder *Beschrijven en vinden* (het neemt niets over uit de app), maar een kleine link in de bestandskop, naast het M-id en Q-id. Daarbij twee nieuwe links naar Commons: *Waar gebruikt* (Global usage) en *Geschiedenis* van de bestandspagina (wens Olaf).
- De groene (gevonden) en grijze (gezocht, niets gevonden) knoppen bij *Beeldt af* en de AI-zoektermen hebben een sterkere kleur (wens Olaf).
- De koppen van de vier kolommen hebben een iets donkerdere achtergrond (wens Olaf).

## [0.36.0] - 2026-11-10

### Toegevoegd

- *Metadata*: *Categorieën* heet nu *Commons-categorieën*, en elke categorie linkt naar haar pagina op Commons (wens Olaf).
- *Metadata*: elk licentiesjabloon linkt naar zijn sjabloonpagina op Commons, en staat er maar één keer (wens Olaf).
- *Metadata*: *Beeldt af* en *Maker* linken naar hun Wikidata-items (wens Olaf).
- *Metadata* → *Werk op Wikidata*: bij *Collectie* en *Locatie* het logo van die instelling achter de naam (P154 op Wikidata, bijvoorbeeld de KB), via de server; API: `GET /api/v1/wikidata/{q}/logo` (wens Olaf).
- Bestandskop: naast de bestandsnaam staan het M-id (naar de gestructureerde gegevens op Commons) en het Q-id van het werk op Wikidata, allebei te klikken, het Q-id met een klein Wikidata-logo; het Q-id onder *Metadata* ook, en *Werk op Wikidata* heeft het logo ervoor (wens Olaf).
- *Objecten*, *Prullenbak*, *Changelog* en *Verbruik*: de gekozen facetten en de zoektekst staan in het adres en komen daar weer uit, met dezelfde namen als de export (`?bron=sam&mid=M1&q=lemon`); zo is elke weergave een bladwijzer (wens Olaf). Ook de gesorteerde kolom (`sorteer`), de weergave (`weergave=lijst|tabel`) en een open vergroter op *Objecten* (`object`, `vergroten`); op de afbeeldingspagina het zoekveld (`q`), *Minimale zekerheid* (`zekerheid`) en *Alleen deze maskers/kaders tonen* (`maskers`, `kaders`).
- *Bekeken*: ↻ naast het prullenbakje (alleen actief als er voor die afbeelding iets bewaard is) begint een afbeelding opnieuw: na een bevestiging gaan alle objecten, de prullenbak, opgeslagen uitsneden, de AI-suggesties en het concept voor Commons weg, en vergeet de browser de gezochte woorden. De cache blijft. De (i) bij *Bekeken* legt uit wat ↻ precies doet. De bevestiging noemt wat er weggaat als lijst, met links naar de objecten, de prullenbak, de opgeslagen uitsneden en de AI-suggesties van die afbeelding; *Objecten* opent met `?mid=` en `?opgeslagen=1` op dat bestand. Een keuze *Eerdere AI-antwoorden houden* of *De AI opnieuw vragen*; met de tweede tellen eerdere antwoorden in de cache niet meer voor die afbeelding (`?ai=opnieuw`). API: `GET` en `DELETE …/bestand/{mid}/werk` (wens Olaf).
- *AI-suggesties voor deze afbeelding* en de (i) zeggen nu dat de suggesties bij de afbeelding horen, niet bij de objecten (wens Olaf).
- *Ook gevonden als: boy × child ×* in de objectenlijst en de vergroter: met × haal je een woord weg waar de beelddetectie ernaast zat; het object telt dan niet meer onder dat woord, met *Ongedaan maken*. Een woord dat ook in de naam of de beschrijving staat, heeft geen ×. In de lijst in kleine letters, vanaf het derde woord achter *+n meer*. API: `DELETE …/objecten/{id}/ook/{woord}` en `POST …/objecten/{id}/ook` (wens Olaf).

### Gewijzigd

- *Ontdubbelen*: de melding zegt welke objecten in welke zijn opgegaan, bijvoorbeeld *suitcase → cardboard box*, als lijst met opsommingstekens (wens Olaf).
- *Alleen deze maskers tonen*: een samengevoegd object telt ook mee onder de woorden waarmee het gevonden is (*girl* in *child*, *suitcase* in *cardboard box*); het masker houdt de kleur van zijn eigen soort (wens Olaf).
- Na een zoekopdracht staan de objecten waarin vondsten zijn opgegaan als lijst met opsommingstekens onder de melding (wens Olaf).
- *Beeldt af, zonder regio*: na de eerste ronde heet de knop *Alle items opnieuw lokaliseren*, en het bedrag telt alleen woorden die nog niet in de cache staan (wens Olaf).
- *Changelog* in het Engels: de soorten wijziging (*Added*, *Changed*, *Fixed*, …), de inleiding en de facetten in de taal van de interface, met een regel dat de wijzigingen zelf in het Nederlands staan (wens Olaf).
- Engels: *Depicts, without a region* heet nu *Depicts, without a location* (wens Olaf).

### Opgelost

- Beschrijvingen en andere tekst van Commons toonden soms CSS van een sjabloon (`.mw-parser-output .plainlist ul{…}`); stijlblokken, scripts en losse CSS-regels gaan nu weg, voor alle bestanden (wens Olaf).
- De kolom met de afbeelding had geen kop; nu wel (*Afbeelding*, met een (i) en de pijl om haar weg te schuiven), en de koppen van alle vier de kolommen zijn even hoog, zodat hun onderrand één lijn is, met een lichte achtergrond (wens Olaf).
- Meldingen stonden bovenaan de pagina in plaats van bij de knop die erom vroeg: *Opnieuw lezen van Commons*, het weghalen van (een deel van) de AI-suggesties, *Selectie opslaan*, het masker van SAM in de vergroter en het weghalen van een vorm. Nu staan ze, met hun fouten, bij die knop (wens Olaf).
- Na het openen van een afbeelding herschreef de pagina het hele adres; nu veranderen alleen bestand en pagina, en blijven andere keuzes (`uselang`, `q`, …) staan.
- *AI-suggesties*: een zoekterm telde objecten niet die met dat woord gevonden en daarna in een ander object opgegaan waren (*girl* in *child*, *lawn* in *fence*), of die in een groep zitten; nu wel, en de regel *Op de afbeelding* telt elk object één keer (wens Olaf).
- Ontdubbelen werkte niet met objecten in een groep: een nieuwe vondst of een object dat hetzelfde toont als een lid van een groep, gaat nu in dat lid op (wens Olaf).
- Bij samenvoegen ging de koppeling aan een *Beeldt af*-item verloren (*car* in *vintage car*); die blijft nu bewaard.

## [0.35.0] - 2026-11-09

### Toegevoegd

- *Verbruik*: alle kolommen zijn sorteerbaar met een klik op de kop. *Changelog*: een tabelweergave met sorteerbare kolommen naast *Per versie* (wens Olaf).
- *Objecten* en *Prullenbak*: een lijstweergave met sorteerbare kolommen naast de kaarten; ‹ › in de vergroter volgen de volgorde van de lijst (wens Olaf).
- *Objecten* en *Prullenbak*: een zoekveld boven de facetten, zoals op *Changelog*. De knoppen voor alles wat zichtbaar is, de vergroter en de export volgen het (wens Olaf).

## [0.34.0] - 2026-11-09

### Toegevoegd

- *Alleen deze maskers tonen*: wat je in het zoekveld boven de objectenlijst typt, staat er als vinkje bij met het aantal treffers, bijvoorbeeld *doll (2)*, ook als het woord alleen in de AI-beschrijving voorkomt (wens Olaf).
- *Changelog*, *Verbruik* en *Objecten* (ook de prullenbak): exporteren als JSON, CSV en Excel, van wat de facetten en het zoekveld tonen, met `GET …/export` in de API (wens Olaf).
- API: `GET /api/v1/changelog` geeft de changelog als gegevens (wens Olaf).
- *Changelog* en *Verbruik*: facetten en een zoekveld, in de stijl van de pagina *Objecten*, met een versleepbare rand (wens Olaf). *Changelog*: soort wijziging, versiereeks en datum. *Verbruik*: soort, datum, bestand (met miniatuur), model en gebruiker; de uitkomst toont ook de kosten van wat past.
- *Changelog* en *Verbruik*: een facet met meer dan zes waarden zet de zevende en verder in een uitklapblok, dat zegt hoeveel erin aangevinkt is. De waarden staan op aantal, hoogste eerst; datums en versiereeksen op nieuwste eerst (wens Olaf).
- *Verbruik*: bij het facet *Model* een (i) met uitleg over de vier modellen en een korte omschrijving achter elke modelnaam (wens Olaf).

### Opgelost

- *Verbruik*: bij een AI-aangevulde versie stond de vertaalsleutel in de kolom Soort.

### Gewijzigd

- *Alleen deze maskers tonen*: een eigen naam (potlood) bepaalt nu de soort, ook bij een getekend kader of een klik; een pop die bij *person* gevonden is, wordt met de naam *doll* een eigen soort met een eigen kleur en telt mee onder *doll* én *person* (wens Olaf).
- *Alleen deze maskers tonen*: een groep van gemengde soorten telt mee onder elk van de soorten van zijn leden en blijft zichtbaar als er één aan staat; zijn masker houdt de kleur van het kader (wens Olaf).
- *Beeldt af, zonder regio* en de zoektermen bij *AI-suggesties*: *alle aan · alle uit · omkeren* staat nu onder de items of termen, naast de knop die alles tegelijk zoekt, met ervoor *Vinkjes selecteren:*, in plaats van in de uitleg (wens Olaf).
- *Beeldt af, zonder regio*: met een deel van de vinkjes heet de knop nu *Gekozen items lokaliseren* in plaats van *Gekozen termen detecteren* (wens Olaf).
- *Zoeken en objecten detecteren*: de knoppen heten nu *Alle objecten lokaliseren* en *Gekozen termen lokaliseren*, net als bij *Beeldt af, zonder regio* (wens Olaf).

## [0.33.16] - 2026-11-08

### Gewijzigd

- Een **groep heeft nu de soort van zijn leden** (wens Olaf): *group: cloud (13)* staat onder *cloud* bij *Alleen deze maskers tonen*, met de kleur en de stip van die soort, en vervaagt niet meer zodra je een andere soort uitvinkt. Een groep van gemengde soorten heeft geen soort.
- Een **regio uit Commons heeft nu zijn naam als soort** (wens Olaf): *dog* staat ook bij *Alleen deze maskers tonen*, met een stip in de lijst.

## [0.33.15] - 2026-11-08

### Documentatie

- FO (10, 12.1), overdracht, backlog, README en CLAUDE.md bijgewerkt: de Kleurenlegenda, de alleen-lezen vergroter voor de prullenbak, *Tonen in map*, de opslag op de Build Service, en drie valkuilen (geen `:class` op de viewer, de laadvolgorde van Codex in Vite, `watch` voor een `const`).

### Gewijzigd

- In de lijst met objecten staat nu **Vinkjes selecteren:** voor *Alle · Geen · Omkeren*, met per link een tooltip over wat er met de vinkjes gebeurt (wens Olaf).

## [0.33.14] - 2026-11-08

### Opgelost

- *Maskers*, *Kaders* of *Namen* aan- of uitzetten wiste de filters in de afbeelding: alle maskers kwamen terug terwijl er maar één soort aangevinkt stond (gemeld door Olaf). Vue herschreef bij elke wijziging de hele class-lijst van de viewer, en daarmee ook wat de viewer zelf had gezet (filter, vervagen, kruisdraad bij aanwijzen of tekenen). De schakelaars zetten nu alleen nog hun eigen class.

## [0.33.13] - 2026-11-08

### Gewijzigd

- In de *Kleurenlegenda* staat voor de vinkjes **Alleen deze kaders tonen** (EN *Show only these boxes*), zoals *Alleen deze maskers tonen* bij de maskers (wens Olaf).
- De (i) van de kleuren staat nu in de kop *Kleurenlegenda*; *Alleen deze kaders tonen* en *Alleen deze maskers tonen* staan recht onder elkaar, even groot en even vet, zodat de vinkjes van beide regels op dezelfde plek beginnen (wens Olaf).
- De regel van de maskers staat nu ook in de *Kleurenlegenda*, zodat de kop met de (i) er altijd is, ook met *Kaders* uit; dichtklappen verbergt beide regels (wens Olaf).
- Een klik op de (i) van de *Kleurenlegenda* klapt de legenda ook open; in de Engelse uitleg heet het kader nu *Boxes*, zoals de schakelaar (wens Olaf).

## [0.33.12] - 2026-11-08

### Verwijderd

- De schakelaar **Kleur maskers: per soort / per status** (besluit Olaf): een masker toont nu altijd de soort, een kader altijd de status, zodat elke kleur één betekenis heeft. Met één soort op de afbeelding volgen de maskers nog de kleur van hun kader. De stippen in de lijst staan er dus altijd; de keuze die de browser onthield, telt niet meer.

### Opgelost

- Een object in focus uitvinken in de lijst kon **alle kaders en namen in de afbeelding laten vervagen**, ook dat van het object zelf, tot je *Kaders* uit- en weer aanzette (gemeld door Olaf). De viewer bepaalt nu na elke wijziging opnieuw of er echt een object onder de muis is; alleen dan vervagen de andere.
- *Alleen tonen*: de soorten vormen één blok dat binnen zichzelf afbreekt, zodat een tweede regel onder de eerste soort begint (wens Olaf); in een smalle kolom gaat het hele blok naar een eigen regel. De vinkjes staan op één hoogte met hun naam, dicht bij hun naam en met meer ruimte tussen de soorten; elk vinkje heeft de kleur van zijn soort (gevuld als het aan staat, de rand als het uit staat), dus zonder aparte stip, en met het aantal objecten van die soort erachter (wens Olaf).
- De **Kleurenlegenda** van de kaders heeft nu ook een vinkje per status (geselecteerd, gevonden, Commons-regio, zelf getekend, uitgesloten), in de kleur van het kader, met aantallen en *Alle · Geen · Omkeren* (wens Olaf). Uitvinken laat die objecten vervagen; samen met *Alleen tonen*: goed zichtbaar is wat in beide aan staat. *Nieuw* en *dikker* blijven uitleg.
- De *Kleurenlegenda* van de kaders staat nu standaard open, zoals de regel van de maskers, met de (i) vooraan in de regel; is de legenda dicht of staan de kaders uit, dan staat die ene (i) vooraan in de regel van de maskers (wens Olaf).
- *Alleen tonen* heet nu **Alleen deze maskers tonen** (EN *Show only these masks*), zodat duidelijk is dat het over de maskers gaat (wens Olaf).

## [0.33.11] - 2026-11-08

### Gewijzigd

- *Alleen tonen* in de viewer: de soorten zijn nu **vinkjes** in plaats van links, met **Alle · Geen · Omkeren** zoals in de lijst met objecten (wens Olaf). Aangevinkt is zichtbaar; in het begin staan alle soorten aan, en een soort die later gevonden wordt ook. Kleine letters en vinkjes, zoals de rest van de regel.

## [0.33.10] - 2026-11-08

### Toegevoegd

- Een **(i)** bij *Kleur maskers* en in de *Kleurenlegenda* van de viewer (wens Olaf): één venster dat alle kleuren uitlegt: het kader (status), het masker (*per soort* of *per status*, met de stippen in de lijst), de witte rand van een masker, *Alleen tonen* en de schakelaars *Maskers*, *Kaders* en *Namen*.

## [0.33.9] - 2026-11-08

### Verwijderd

- De **verouderde API-paden** van vóór 0.29.0 (besluit Olaf, backlog 12e): `…/object/{object_id}` en alles daaronder, POST `…/beschrijving/terugzetten`, DELETE `…/beschrijving/geschiedenis?versie=`, `{"samenvoegen": true}` bij PATCH `…/objecten` en POST `…/commons/controle`. Ze geven nu 404 (of 400 voor `samenvoegen`); de app gebruikte ze al niet meer. Geen `Deprecation`-kop meer, en `deprecated` uit de OpenAPI.

### Toegevoegd

- Een **eigen naam** (potlood) gaat nu altijd mee in de prompt als aanwijzing, ook bij een **groep** (*The user named this group as a whole: …*), een **getekend kader** en een **klik** (wens Olaf). Zonder naam krijgen die nog steeds geen aanwijzing. FO 6.2.
- **Een kleur per soort object** (wens Olaf): met twee of meer soorten (zoektermen, zoals *plate* en *wine glass*) krijgen de maskers per soort een eigen kleur, met een stip in die kleur in de lijst *Objecten*. Het kader houdt de kleur van de status. Onder de werkbalk van de viewer staat *Alleen tonen*: elke soort is een link die alleen de maskers van die soort toont; *Alle soorten* toont ze weer allemaal. Niet voor getekende kaders, kliks, groepen en regio's uit Commons. FO 10.
- Pagina *Objecten*: de **rand tussen de filters en de objecten is versleepbaar** (ook met de pijltjes; dubbelklik zet hem terug; onthouden in de browser), en in het facet *Bestand* staat bij elk bestand een **miniatuur**; een klik toont de afbeelding groot, te zoomen (schuif, knoppen, muiswiel), te verslepen en te scrollen zoals in de vergroter, met de omtrek van het masker van elk object van dat bestand (wit met een donkere rand; zonder vorm het kader) uit het tabblad waar je het opende (*Objecten* of *Prullenbak*), zodat je ziet waar ze op de afbeelding staan, met *Openen in Mineventory* (met het icoon van de app) en *Op Commons* (met het Commons-logo) (wens Olaf). Het tabblad **Prullenbak** heeft dezelfde facetten en de versleepbare rand, met *Getoonde objecten terugzetten* en *Getoonde objecten definitief verwijderen* (met bevestiging en miniaturen) als er gefilterd is (wens Olaf). De kaarten in de prullenbak hebben ook het **oog** (de vergroter, met ‹ › door de getoonde prullenbak; alleen om te bekijken: alleen het tabblad *Uitsnede* (zonder *AI-aangevuld*, *Wat staat hierop?* en *Commons-concept*), zonder de keuze PNG/JPG, zonder bijschrift, downloads, *Aanvullen met AI* en *Naar de prullenbak*, met de zin dat je het terugzet om het te bewerken) en tonen nu ook de bron, *AI-aangevuld* en *opgeslagen* (een object in de prullenbak houdt zijn opgeslagen uitsneden tot je de prullenbak leegt).
- Pagina *Objecten*: het facet **AI-aangevuld** (objecten met een AI-aangevulde versie) onder *Bron*, met *AI-aangevuld* op de kaart, en een **oog** naast de prullenbak dat het object in de vergroter opent (`?vergroten=1` naast `?object=`); met het facet *AI-aangevuld* aan opent het oog meteen het tabblad met de AI-aangevulde versie (`?vergroten=aangevuld`) (wens Olaf). Het oog opent de **vergroter op de pagina *Objecten* zelf**: sluiten laat je waar je was, met je filters, en ‹ › gaan door de objecten die de filters tonen (Ctrl-klik opent de afbeeldingspagina; *Vorm met SAM* gaat ook daarheen, want dat kost geld en vraagt de afbeelding). De prullenbak op een kaart vraagt nu eerst bevestiging, met de miniatuur (ook bij *alle getoonde objecten*, tot 40), zoals de knop voor alle getoonde objecten; bij een regio uit Commons met de zin dat er op Commons niets verandert. *Ongedaan maken · Naar de prullenbak* liep aan elkaar.
- Schakelaar **Kleur maskers: per soort / per status** op de regel van de soorten, onthouden in de browser (wens Olaf). Elke kleur betekent zo één ding: het kader de status, de vulling van het masker de soort (of de status).
- Bij een **opgeslagen uitsnede** op de pagina *Objecten* (en in de prullenbak): *Bestand openen* en *Downloaden* (de PNG van de vorm, anders de JPG, in volledige resolutie), en alleen als de app op je eigen computer draait (debugmodus, zelfde machine) ook *Tonen in map*: de verkenner opent met het bestand geselecteerd (wens Olaf). Op Toolforge ziet niemand de schijf; daar blijven openen en downloaden. API: `POST …/objecten/{id}/uitsnede/mapvenster` (anders 403 `not_local`).
- Link **Prullenbak** in de kop, naast *Objecten* (wens Olaf): opent `/objecten?tab=prullenbak`.
- Elk masker in de viewer krijgt een **rand van 2 pixels**, wit met een dunne donkere rand erbuiten (wens Olaf): zonder eigen betekenis, leesbaar op elk beeld, even dik bij elke zoom. Hij volgt de vorm (een SVG-filter) en verdwijnt met *Maskers* uit.

## [0.33.8] - 2026-11-08

### Toegevoegd

- **Aanwijzing uit de detectie** in de vraag *Wat staat hierop?* (wens Olaf): één zin over wat de app al weet, met voorrang een eigen naam, het label van een Commons-regio, of de zoekterm van SAM met de zekerheid (*probably (part of) what "table" describes … Check what you see*; onder 50% *unsure*). Niet bij een groep, een getekend kader, een klik of een eigen prompt. Zichtbaar in de prompt; het antwoord bewaart `detectie_aanwijzing`. Of het helpt, toetst Olaf: docs/vergelijking-detectie-aanwijzing.md, backlog 12i. FO 6.2.
- *Wat is dit?*: een eigen **AI-prompt** per object (wens Olaf). Eén rij *AI-prompt*, ook bij een groep (de groepszin met *Alleen deze objecten* staat erin als *Deel van de prompt van de app voor deze groep*, grijs bij een eigen prompt), toont welke prompt de volgende vraag gebruikt (*Tonen*), met een potlood om hem aan te passen, *Prompt bewaren*, *Terug naar de prompt van de app* en *Eerdere prompts* om opnieuw te gebruiken of te verwijderen. API: `PUT`/`DELETE …/beschrijving/prompt`, `DELETE …/beschrijving/prompt/geschiedenis/{versie}`; het antwoord bewaart `prompt_eigen`. Opgenomen in het herontwerp van het tabblad (docs/ontwerp-wat-is-dit.md, backlog 12h). FO 6.2.
- Het venster van *Describe* in de bulkacties toont naast de instellingen *wat de AI ziet* (met het rode kader), dat de ruimte rond de uitsnede volgt; klik op een object of gebruik de pijltjes om een ander te zien. De prompt hoort bij het gekozen object. Het venster legt zichzelf uit, zonder verwijzing naar *Wat is dit?* (wens Olaf). Naast de schuif *Lengte* staat de schakelaar *Commons-caption* met het Commons-merkje, zoals bij de beschrijving van de hele afbeelding; de lengte begint hier op *Commons-caption* (hooguit 250 tekens). De objecten staan in een tabel met hun AI-parameters (lengte, ruimte, aanwijzing, prompt), met vaste kolombreedtes. Elk object heeft eigen instellingen: met *Alle objecten (n)* gekozen (standaard) gaat een wijziging naar alle, met één object gekozen alleen naar dat object (wens Olaf). *Reset defaults (for all objects)* zet ze allemaal terug. De instellingen, tot en met de prompt, staan in de uitklapper *Settings for the AI* (standaard dicht, grotere kop); een klik op één object klapt hem open. Drie niveaus van koppen: secties, instellingen en uitleg. Onderaan *Unhappy with the AI descriptions?*: daarna pas je elke beschrijving per object aan in de vergroter (het oog).
- *Describe* in de bulkacties opent een eigen venster met de instellingen voor de AI, net als *Wat is dit?* (wens Olaf): een optionele aanwijzing, de lengte (tot een Commons-caption van hooguit 250 tekens), de ruimte rond de uitsnede (begint op 0%) en de prompt zoals hij naar het model gaat (alleen te lezen). Die instellingen gaan mee met elk object. Nieuw: `GET …/objecten/{id}/beschrijving/prompt` (gratis). FO 7.4.
- Bulkactie *Describe* heeft nu ook *Per kind*, zoals Group en Trash (wens Olaf): per zoekterm de zichtbare objecten zonder beschrijving, met het bedrag bij elke link en de gewone bevestiging met miniaturen. FO 7.4.
- Een smal zoekveld in de kop van de objectenlijst, naast *All · None · Invert* (wens Olaf): alleen objecten waarvan de naam, zoekterm, het item, het bijschrift of de beschrijving alle woorden bevat, in de lijst en in het beeld. *Alle · Geen · Omkeren* en *alle* in de bulkacties gaan dan over de gevonden objecten; vinkjes daarbuiten blijven staan. Zoeken kan in het Nederlands en het Engels; een (i) naast het veld legt het uit. FO 7.6.
- Twee uitklappers onder de objectenlijst, standaard dicht: *Bulk actions* (de vier tabbladen Describe, Deduplicate, Group en Trash) en *Save and export* (Save selection, Download (zip), To Commons en de bewaartermijnen) (wens Olaf).
- De (i) bij *Found objects (cut-outs)* legt *Bulk actions* en *Save and export* elk in een eigen alinea uit, in plaats van het oude *At the bottom*; de inleiding en *Ticking* verwijzen naar *Save and export* (wens Olaf).
- In de objectenlijst krijgt een object dat nog geen beschrijving heeft (niet door de AI en geen eigen bijschrift) een klein label *not described yet*, met uitleg bij de muis (wens Olaf).

### Gewijzigd

- *Beeldt af, zonder regio*: de knop heet *Locate all items* (was *Detect all items*), en de *Bulk*-uitleg zegt *locating* (wens Olaf).
- *Beeldt af, zonder regio*: de uitleg in een nieuwe volgorde: *Single items:* (vet; klikken op een item), *Bulk:* (vet; de vinkjes met alles aan · alles uit · omkeren), *Search word:* (vet; het potlood), *Results:* (vet; groen/grijs) en *Add new region:* (vet), met een link die *Point or draw* openklapt en ernaartoe scrolt. De regel *Cost per item* is weg (wens Olaf).
- Uitleg boven de vinkjes bij *Beeldt af, zonder regio* en bij de zoektermen: *Unselect an item that should not go along when detecting all items in bulk* (wens Olaf; de zoektermen net zo).
- *Van Commons*, *Beeldt af, zonder regio*: de uitleg luidt nu *According to Commons, these items are already 'depicted' (P180) in the image, but without a specific location / bounding box*, met een link naar P180 op Wikidata (wens Olaf).

## [0.33.7] - 2026-11-07

### Gewijzigd

- *Zoektermen zonder gevonden object* is een gewone kop in plaats van een uitklapblok (wens Olaf).
- *Met plek* heet nu *Neem 'relatieve positie in afbeelding' (P2677) op als kwalificator*, met een link naar P2677 op Wikidata (wens Olaf).
- *Met plek* in het venster heeft een (i) in plaats van een tooltip, met uitleg voor die regel zelf: wat er met en zonder plek op Commons komt, met het item en het aantal objecten (wens Olaf).

## [0.33.6] - 2026-11-06

### Opgelost

- Een AI-caption van meer dan 250 tekens (niet gevraagd als Commons-caption) staat niet meer standaard aangevinkt, zodat hij het bewaren van het concept niet blokkeert; de melding noemt de taal.
- *Concept bewaren* bleef uitgeschakeld met *een caption is langer dan 250 tekens* terwijl je die caption niet had aangepast; nu telt alleen een tekst die echt bewaard wordt.
- Een AI-zoekterm krijgt op Wikidata bij voorkeur een item met precies die naam, met dezelfde hoofdletters: *lute* gaf eerst *Paris* (bijnaam Lutetia), *lemon* de band *LemON*.

### Toegevoegd

- Tabblad *Captions*: is het AI-voorstel langer dan 250 tekens, dan zegt het venster hoe lang, met *Inkorten tot 250 tekens* (gratis, na de laatste hele zin) en *Commons-caption laten maken door de AI* (betaald, met de gewone bevestiging; de huidige beschrijving gaat naar *Eerdere beschrijvingen*). Het nieuwe voorstel komt meteen in het venster (wens Olaf).
- Bij *Voorstellen* in het venster een (i) die een regel uitlegt (de bronnen, *met plek* en *zonder plek*, het potloodje en het prullenbakje), en *Alle · Geen · Omkeren* voor de vinkjes (wens Olaf).
- Een rood prullenbakje per regel in het venster haalt een voorstel weg dat je niet wilt zien (wens Olaf); het blijft weg in het concept (`verborgen`), met *Weer tonen* om het terug te halen.
- Wijs je een afbeelding van een Wikidata-item aan, dan verschijnt er een grotere versie naast (wens Olaf).
- Een Wikidata-item zonder afbeelding krijgt een grijs vakje *Geen afbeelding* in plaats van een lege plek (wens Olaf).
- Ook bij *Zoektermen zonder gevonden object* staan de afbeelding (P18) en de beschrijving van het Wikidata-item, en een potloodje om een ander item te kiezen (wens Olaf).
- Het venster *Gestructureerde gegevens van deze afbeelding* is te verslepen (aan de titelbalk) en van grootte te veranderen (aan de randen en hoeken), zoals de vergroter; dubbelklik op de titelbalk zet het terug (wens Olaf).
- In het venster *Gestructureerde gegevens van deze afbeelding* staat bij elk Wikidata-item zijn eigen afbeelding (P18), als die er is, ook bij de zoekresultaten van *Ander item kiezen* (wens Olaf). Zo zie je sneller of het het goede item is. Via de eigen server (`GET /wikidata/{q}/afbeelding`), zodat de browser niets van Wikimedia laadt; gecachet.

## [0.33.5] - 2026-11-06

### Toegevoegd

- **Geen dubbele verklaringen op het origineel, zichtbaar** (backlog 15e, regels 1 en 4 van FO 9.7): het venster *Gestructureerde gegevens van deze afbeelding* zegt per regel welke objecten hun plek al met de upload van hun uitsnede krijgen (één verklaring per object), en het *Commons-concept* van een object noemt de items die het venster er al voor heeft. API: `upload` per object in `GET …/origineel`, `in_venster` in het Commons-concept.
- **AI-aangevuld: eigen prompt en eerdere versies** (wens Olaf, FO 7.7): een potloodje bij de AI-prompt om die aan te passen voor de volgende keer, met *Terug naar de prompt van de app*; eerdere versies als carrousel met klein beeld, prompt en tijd, *Deze gebruiken* (gratis) en verwijderen. *Weghalen* bewaart de versie bij de eerdere. API: `prompt` bij `POST …/aanvulling`, `PUT …/aanvulling`, `DELETE …/aanvulling/geschiedenis/{sleutel}`, `aangevuld.png?sleutel=`.
- **Venster *Gestructureerde gegevens van deze afbeelding*** (FO 9.7, backlog 15b, wens Olaf), met de knop *Toevoegen aan de gestructureerde gegevens van deze afbeelding (op Commons)* in *AI-suggesties voor deze afbeelding*. Tabblad *Beeldt af (P180)*: wat al op Commons staat (alleen lezen; bij een item zonder plek dat de app vond, kun je de plek laten toevoegen), en de voorstellen: items die je bij uitsneden koos (aangevinkt), de AI-zoektermen en de suggesties van *Wat staat hierop?*, gratis opgezocht op Wikidata (niet aangevinkt, met AI-merkje, ander item te kiezen), hetzelfde item uit meer bronnen als één regel, *met plek* per regel, zoektermen zonder object ingeklapt, en zelf een item toevoegen. Tabblad *Captions*: per taal de caption op Commons en het AI-voorstel, met *Toevoegen*, of bij een bestaande caption *Zelf schrijven* (standaard, begint met beide), *Bestaande houden* of *Vervangen*, met een teller tot 250 tekens. *Concept bewaren* (API: `GET` en `PUT …/origineel`); *Op Commons opslaan…* komt in fase 2 en staat er uitgeschakeld. Uit bij bestanden met meer pagina's.

### Gewijzigd

- FO 9.7 *Verhouding tot 9.4: geen botsingen* (vraag Olaf): de uitsnede krijgt *beeldt af* zonder positie (ander bestand, geen botsing); op het origineel schrijven de upload en het venster allebei, met regels: één lijst geplande wijzigingen, ontdubbelen vóór het schrijven, met positie gaat voor zonder, één verklaring per object. Backlog 15e.
- Backlog 19d (idee Olaf): *Verder vanaf deze versie* bij een AI-aangevulde versie; FO 7.7 legt uit dat opnieuw vragen altijd bij de oorspronkelijke uitsnede begint.
- *Afbeelding aanvullen met AI* staat op het tabblad *Uitsnede* alleen de eerste keer; opnieuw vragen doe je op het tabblad *AI-aangevuld* (wens Olaf).
- De uitleg onder de knop voor de gestructureerde gegevens zegt dat de zoektermen en gevonden objecten kandidaten zijn voor 'beeldt af' (P180), en dat je ze in het venster zelf bekijkt en goedkeurt (wens Olaf).
- Het deel *Zoektermen* in *AI-suggesties voor deze afbeelding* heet nu *Zoeken en objecten detecteren* (*Search & detect objects*), en de knop *Toevoegen aan de gestructureerde gegevens van deze afbeelding (op Commons)* (wens Olaf).
- De uitleg (i) bij *Uit Commons* noemt de vier soorten gegevens als opsomming, met daarna een alinea per soort (wens Olaf). Een (i)-uitleg kan nu opsommingen en meer dan drie alinea's hebben.
- Functioneel ontwerp 9.8 *Notitie op het origineel* (voorstel, backlog 15d): een object met zijn beschrijving als `{{ImageNote}}` op de bestandspagina, omdat ImageAnnotator notities voor iedereen tekent en Commons regio's uit de gestructureerde gegevens niet (besluit Olaf).
- Functioneel ontwerp 7.5: nagekeken hoe Commons de regio's (P180 met P2677) tekent. Niet standaard; alleen met het gebruikersscript van de tool Wikidata Image Positions, en dan met alleen het label van het item.

## [0.33.4] - 2026-11-06

### Gewijzigd

- Een fout bij een bulkactie (beschrijven, ontdubbelen, groeperen, prullenbak) staat in het tabblad, onder de knop, niet meer bovenaan de pagina (wens Olaf). Is de server niet bereikbaar, dan staat er een begrijpelijke melding in plaats van *Failed to fetch*.
- Het kostenvenster van *Geselecteerde beschrijven* en *Alle beschrijven* toont de objecten als lijst met kleine uitsneden, zoals bij groeperen, in plaats van een rij namen (wens Olaf).

## [0.33.3] - 2026-11-06

### Gewijzigd

- **Bulkacties in vier tabbladen** onder de lijst (wens Olaf, FO 7.4): *Beschrijven*, *Ontdubbelen*, *Groeperen* en *Prullenbak*, elk met een knop voor de selectie en een voor alle zichtbare objecten, en bij groeperen en de prullenbak ook per soort. Het getal staat in de tabnaam. *Dubbelingen samenvoegen* heet nu *Ontdubbelen*, om het verschil met groeperen duidelijk te maken. Nieuw: ontdubbelen van alleen de selectie (API: `{"objecten": [ids]}` bij POST `…/samenvoegingen`), alles beschrijven, alles groeperen, en de selectie of alles naar de prullenbak.
- Hernoemen (potloodje of dubbelklikken) begint met de huidige naam in het veld, geselecteerd, zodat je die kunt aanpassen in plaats van een lege regel met een grijze naam (wens Olaf). Leegmaken zet de automatische naam terug.

## [0.33.2] - 2026-11-06

### Toegevoegd

- **Lengte** bij de beschrijving van een object: in de *AI-modifiers* van *Wat staat hierop?* dezelfde schuif als bij de hele afbeelding, met *Kort*, *Normaal*, *Commons-caption* (hooguit 250 tekens) en *Uitgebreid* (wens Olaf). API: `beschrijvingsniveau` bij `POST …/beschrijving`. In het functioneel ontwerp (6.2) en het ontwerp van *Wat staat hierop?*.

### Gewijzigd

- De stand en de schakelaar heten nu **Commons-caption** in plaats van Wikidata-caption, met een Commons-teken in plaats van het Wikidata-logo: het gaat om captions op Commons (wens Olaf). Ook in de documentatie.

### Opgelost

- Een *beeldt af*-chip in *Uit Commons* toont na het aanpassen met het potloodje je eigen zoekwoord, zoals de AI-zoektermen; het Wikidata-label en de Q-id staan in de tooltip (wens Olaf).

## [0.33.1] - 2026-11-06

### Toegevoegd

- **Per soort in bulk** onder *Geselecteerde objecten groeperen*: twee tabbladen, *Groeperen* (zoals voorheen *Groeperen: alle …*) en *Naar de prullenbak* (wens Olaf). Met *alle hoed (17)* gaan alle zichtbare objecten van die soort in één keer naar de prullenbak, na een bevestiging met de lijst; één melding met *Ongedaan maken* voor allemaal. Bij regio's uit Commons zegt het venster dat er op Commons niets verandert.

## [0.33.0] - 2026-11-06

### Toegevoegd

- **Uit Commons gebruikt alles wat het bestand al heeft** (backlog 26, FO 7.5, wens Olaf): de captions op Commons (alleen lezen) en de *beeldt af* (P180) zonder regio als chips. Een klik laat de AI-beelddetectie dat item zoeken (betaald, met bedrag en bevestiging); wat gevonden wordt, krijgt meteen dat Wikidata-item, dus ook als *beeldt af* in het Commons-concept. Het zoekwoord (het Engelse label) is per item aan te passen met het potloodje; aanvinken en *Alle items detecteren* zoals bij de zoektermen. Uitleg dat de app alleen aanvult, met een link naar de gegevens op Commons.
- De bestaande captions en *beeldt af*-items gaan mee als context als de AI de afbeelding beschrijft. Een AI-zoekterm voor iets wat al als *beeldt af* op Commons staat, krijgt het merkje *op Commons*.
- API: `items` ({zoekterm: Q-id}) bij `POST …/detecties`.
- Ook bij de AI-zoektermen in *AI-suggesties voor deze afbeelding* pas je het zoekwoord aan met een potloodje (wens Olaf): de chip toont dan je eigen woord, de tooltip zegt waarmee gezocht is, en *Alle objecten detecteren* gebruikt het ook. Per bestand en pagina onthouden in de browser; leeg zet het terug.
- **Prullenbak met keuze** bij een object met een vorm van SAM bij een rechthoek, zoals een regio uit Commons na *Vorm met SAM* (wens Olaf): *Alleen de vorm van SAM* (gratis; het object houdt zijn rechthoek, bij een regio die van Commons) of *Het hele object naar de prullenbak*. Bij een regio uit Commons zegt het venster altijd dat er op Commons niets verandert, met een link: weghalen of aanpassen doe je op Commons zelf. API: `DELETE …/objecten/{id}/vorm`.
- **Opnieuw lezen van Commons** in *Uit Commons* (wens Olaf, na het toevoegen van een Engelse caption): de app bewaart wat hij van Commons leest een dag; de link leest het bestand opnieuw. Gratis, alleen lezen. API: `POST /bestand/{mid}/opnieuw-lezen`.

### Gewijzigd

- Zoekchips (AI-zoektermen en *beeldt af*-items) kleuren na het zoeken: groen met het aantal als er iets op de afbeelding staat, grijs met een 0 als er gezocht is maar niets gevonden (wens Olaf). Welke woorden gezocht zijn, onthoudt de browser per bestand en pagina.
- In het kostenvenster van de AI-beelddetectie staan de zoektermen als opsomming; een lange lijst scrolt, zodat het venster nooit hoger wordt dan het scherm (wens Olaf).
- *Uit Commons* heeft drie uitklapblokken, zoals *AI-suggesties voor deze afbeelding*: *Captions op Commons*, *Regio's en notities* en *Beeldt af, zonder regio* (wens Olaf).
- De uitleg bij *Beeldt af, zonder regio* is een opsomming; de link heet *Toon de 'beeldt af'-verklaringen op Commons* (wens Olaf).
- Heeft het bestand gegevens op Commons, dan is *Uit Commons* open en zijn de andere blokken van *Beschrijven en vinden* dicht (wens Olaf); zonder zulke gegevens zijn de AI-suggesties open. *Uit Commons* verschijnt ook zonder regio's, als er een caption of *beeldt af* is.

### Opgelost

- De schakelaar *Kaders* verborg het gele kader van een geselecteerde regio uit Commons niet, en ook niet de naam erbij; nu wel (de naam blijft met *Namen* aan). Na *Vorm met SAM* staat er één kader, dat van SAM (wens Olaf).

## [0.32.12] - 2026-11-06

### Gewijzigd

- Nieuwe koppen van de kolommen (wens Olaf): *Objecten zoeken* heet nu **Beschrijven en vinden** (*Describe and find*), want de kolom beschrijft ook de hele afbeelding en maakt captions en zoektermen; *Wat je vond* heet nu **Gevonden objecten (uitsneden)** (*Found objects (cut-outs)*). De uitleg (i) zegt dat ook. Functioneel ontwerp, overdracht en README bijgewerkt.
- In *Beschrijven en vinden* staat *Uit Commons* nu boven *AI-suggesties voor deze afbeelding* (wens Olaf): wat al op Commons staat, gaat voor nieuwe AI-suggesties. De uitleg (i) volgt die volgorde.
- De uitleg (i) bij *Gevonden objecten (uitsneden)* heeft een eigen alinea over **het potloodje** (een object een eigen naam geven) (wens Olaf).

### Ontwerp

- Functioneel ontwerp 7.5, voorstel: ook de bestaande captions en de *beeldt af* (P180) zonder positie gebruiken in *Uit Commons*, als chips waarmee je het item op de afbeelding laat zoeken; als context voor de AI (backlog 26).
- Functioneel ontwerp 9.7 *Beeldt af en caption voor de hele afbeelding*: de besluiten van Olaf over het verzoenen van de AI-caption en de zoektermen (P180) met wat al op Commons staat. Alleen aanvullen, met uitleg dat je bestaande gegevens op Commons zelf aanpast; de caption uit de stand *Wikidata-caption*; een bestaande caption standaard samenvoegen in een tekstvak; geen venster bij bestanden met meer pagina's. Het samenstellen en het concept komen nu, vóór OAuth (backlog 15b).
- De schakelaar *Wikidata-caption* heeft kleinere letters en een kleiner schuifje (wens Olaf).
- Onder *Generate description again* en *Remove description* staat nu uitleg, net als onder de zoektermen: wat de AI beschrijft, aanpassen met het potloodje, eerdere versies, de stand *Wikidata-caption*, en dat opnieuw vragen weer kost (wens Olaf).

### Toegevoegd

- Stand **Wikidata-caption (hooguit 250 tekens)** (naam op aanwijzing van Olaf), ook met één klik via een schakelaar met het Wikidata-logo naast de schuif; uit zet de schuif terug op de stand ervoor in de schuif *Uitgebreidheid* van de beschrijving van de hele afbeelding (wens Olaf). 250 tekens is de grens van een caption in de gestructureerde gegevens op Commons (nagekeken op Commons:File captions; niet 255). De vraag aan de AI vraagt om hooguit 230 tekens; is het antwoord toch langer, dan kapt de server het af na de laatste hele zin (of het laatste hele woord, met …), zodat het nooit langer is dan 250, in het Nederlands en het Engels.

## [0.32.11] - 2026-11-06

### Gewijzigd

- Functioneel ontwerp 7.8 *3D-model van een uitsnede* (idee Olaf, nice-to-have, niet gepland): met SAM 3D Objects van Meta via Runware (beeld + masker → GLB, ongeveer $0,005), in een eigen tabblad om te draaien; achterkant verzonnen, nooit naar Commons. Met een vergelijking van de 3D-modellen op Runware. Backlog 19c.

### Toegevoegd

- Schuif **Uitgebreidheid** bij de beschrijving van de hele afbeelding (wens Olaf): *Kort* (een paar woorden), *Normaal* (één zin, zoals voorheen) of *Uitgebreid* (een alinea over wat er te zien is, de compositie, details, kleuren en stijl). Staat bovenaan, met daaronder naast elkaar *Beschrijving opnieuw laten maken* en *Beschrijving verwijderen*, net als bij de zoektermen, onder een eigen tussenkop *Beschrijving van de afbeelding* (wens Olaf); die en *Zoektermen* zijn elk in te klappen, net als *Aanwijzen* en *Tekenen* in *Aanwijzen of tekenen*; *Eerdere beschrijvingen* daarbinnen heeft als derde niveau een kleinere kop; los van het detailniveau van de zoektermen; de stand gaat mee in de vraag, staat bij het overzicht (`beschrijvingsniveau`) en heeft een eigen plek in de cache. API: `beschrijvingsniveau` bij POST `…/inventaris` en `…/inventaris/beschrijving`. Bij *Eerdere beschrijvingen* staat per AI-versie de gebruikte uitgebreidheid (bijv. *uitgebreidheid: Uitgebreid (een alinea)*); bij versies die al in de geschiedenis stonden, is de lengte onbekend en staat er niets (wens Olaf).

## [0.32.10] - 2026-11-06

### Gewijzigd

- *Afbeelding aanvullen met AI*: het onderwerp in de prompt is eerst de naam die je zelf gaf (bijv. *lute*), dan het onderwerp uit de beschrijving, het bijschrift of de zoekterm; nooit meer een interne naam als *klik* of *rechthoek*, dan staat er *an object* (melding Olaf). Ook in de AI-prompt van een groep. Een nieuwe vraag geeft dus een nieuwe aanvulling (en kost in live-modus weer $0,01); bestaande versies blijven.

- *Naar de prullenbak* vraagt altijd om bevestiging, overal (in de lijst, in de vergroter en op de pagina *Objecten*); de keuze *Niet meer vragen* is weg (wens Olaf). In de bewerker staat het object met zijn uitsnede in het venster.

- *Eerdere beschrijvingen* (van de afbeelding, en van een object in *Wat staat hierop?*) zijn een carrousel in plaats van een lange lijst (wens Olaf): één versie tegelijk, met *Vorige* en *Volgende* (ook ← en →), *2 van 5*, en ronde stippen eronder om naar een versie te springen. *Deze gebruiken* en het prullenbakje staan bij de versie. Eén onderdeel voor beide (`VersionCarousel.vue`).

- Elke bevestiging van kosten zegt nu ook wat er gaat gebeuren, boven het bedrag (wens Olaf): zoeken met welke zoektermen, de hele afbeelding laten bekijken of alleen de beschrijving of de zoektermen opnieuw (met het detailniveau), welke objecten beschreven worden, aanwijzen, de vorm in een rechthoek zoeken, en een object beschrijven in de vergroter.

- *Zoektermen*: eerst wat de zoektermen maakt, compact: de schuif *Detailniveau*, en daaronder altijd naast elkaar *Zoektermen opnieuw laten maken* (met het bedrag) en *Alle zoektermen verwijderen*, daaronder de zoektermen zelf als het resultaat, met de melding van het zoeken direct eronder (wens Olaf). De uitleg bij de schuif en over *opnieuw* staat nu in de tooltip. De knoppen heten *Zoektermen opnieuw laten maken* / *Generate search terms again* en *Alle zoektermen verwijderen* / *Remove all search terms* (wens Olaf), en zo heten ook het bevestigingsvenster, de knop erin en de melding daarna. Bij de beschrijving van de afbeelding: *Beschrijving opnieuw laten maken* / *Generate description again* en *Beschrijving verwijderen* / *Remove description* (wens Olaf).

### Opgelost

- De melding na het zoeken telde alles wat de AI vond, ook vondsten die niet als eigen object in de lijst komen (melding Olaf: *2 objecten gevonden* bij één zichtbaar trosje druiven). Nu telt *gevonden* alleen wat rechts en in het beeld staat, en zegt de melding waar de rest bleef: samengevallen met een object dat er al stond (met de naam), al in een groep, in de prullenbak, of verborgen door de minimale zekerheid. API: `nieuw` is alleen wat op de pagina staat, plus `elders`. De objecten waar de melding over gaat, de gevonden objecten en de groepen of objecten waarin een vondst opging, hebben in *Wat je vond* een groene rand (wens Olaf). De lijst schuift naar het eerste van die objecten. De melding heeft een kruisje om hem te sluiten; dan verdwijnen ook de groene randen (wens Olaf). Gingen alle vondsten elders heen, dan is de melding blauw in plaats van geel. Bij *Niets gevonden* staan de andere manieren als opsomming, met een hoofdletter: *Zoek met een ander woord*, *Wijs het object aan* en *Teken een rechthoek*; de laatste twee zetten die manier meteen aan (wens Olaf).

## [0.32.9] - 2026-11-06

### Toegevoegd

- Objecten in *Wat je vond* een eigen naam geven, zoals lagen in Photoshop (wens Olaf): dubbelklik op de naam of klik op het potlood; Enter bewaart, Esc annuleert, leeg geeft de automatische naam terug (die staat grijs in het veld). De naam gaat voor in de lijst, de vergroter en de bevestigingsvensters, en geldt in de AI-prompt van een groep als naam van het object. Niet het bijschrift en niet voor Commons. API: `naam` bij PATCH `…/objecten/{id}`.

## [0.32.8] - 2026-11-06

### Gewijzigd

- Functioneel ontwerp hoofdstuk 18 *Canvas: een speelveld voor uitsneden* (idee Olaf, nice-to-have, niet gepland): uitsneden en transparante beelden combineren tot nieuwe werken, in lagen, met export en bronvermelding; nooit naar Commons. Met Olafs antwoorden op het vragenformulier (18.12). Backlog 25.

## [0.32.7] - 2026-11-06

### Gewijzigd

- *Groeperen: alle … (n)* staat nu in *Wat je vond*, direct onder *Geselecteerde objecten groeperen*, zodat beide manieren van groeperen bij elkaar staan; niet meer onder de zoektermen (wens Olaf). Het werkt voor elke zoekterm met twee of meer losse objecten, ook van *Zoeken*.

## [0.32.6] - 2026-11-06

### Toegevoegd

- Ontwerpvoorstel om het tabblad *Wat staat hierop?* opnieuw in te delen met vier subtabbladen (*Antwoord*, *AI-prompt en bijsturing*, *Beeldt af (P180)*, *Eerder*), met schets en open vragen: `docs/ontwerp-wat-is-dit.md`, backlog 12h. Wacht op akkoord van Olaf; ook op de projectsite.
- In de vergroter zijn de uitsnede en de AI-aangevulde versie te zoomen en te verschuiven zoals in de hoofdviewer: knoppen, een schuif, het muiswiel en slepen, *Ware grootte* en *Passend* (wens Olaf, `ZoomImage.vue`, met dezelfde viewer-module).

### Gewijzigd

- Een groep beschrijven: de opdracht beweegt mee met *Ruimte rond de uitsnede* (melding Olaf). Zonder ruimte: *negeer alles wat verder te zien is*; met ruimte: *beschrijf alleen deze objecten als onderwerp, en gebruik de omgeving alleen als context, bijvoorbeeld een onderschrift*. Zo werkt de schuif weer. Met de schakelaar *Alleen deze objecten* (standaard aan) zet je de groepsopdracht uit; dan beschrijft de AI de groep als een gewone uitsnede. API: `alleen_groep` bij POST `…/beschrijving`.
- Een groep beschrijven: de eerdere beschrijvingen van de objecten erin gaan mee als context (wens Olaf): per object het onderwerp en de beschrijving in het Engels, en de tekst die erin en eromheen gelezen is, gemarkeerd als eerdere AI-antwoorden die fout kunnen zijn. Ze staan ook in de rij *AI-prompt*. Een antwoord van voordat een object beschreven was, wordt niet hergebruikt.
- Het grote venster (*groot bekijken*) gebruikt zijn hele hoogte voor het beeld, zodat *Passend* bij het openen het beeld echt passend maakt; eerst bleef het beeldvlak laag en het beeld klein (melding Olaf).
- In het grote venster staat boven de tekstvelden: *Heeft de AI tekst gemist, of las hij iets verkeerd? Vul het hier zelf in of verbeter het, met Bewerken.* (wens Olaf).
- De link onder *wat de AI ziet* zegt nu waar het om gaat (vraag Olaf): *groot bekijken en de tekst die de AI las (2) controleren* als de AI tekst in of rond het beeld las, *groot bekijken; de AI las geen tekst* als dat niet zo is (met uitleg dat je gemiste tekst daar zelf invult), en alleen *groot bekijken* vóór de eerste beschrijving.
- De automatische opdracht bij het beschrijven van een groep is nu zichtbaar (vraag Olaf): bij *AI-bijsturing* (*AI modifiers*) staat de **AI-prompt** die de app zelf toevoegt, cursief, met de objecten als pillen, als rij zoals *Bijschrift*, altijd zichtbaar in het tabblad *Wat staat hierop?* (wens Olaf), en onder het antwoord staat waarnaar gekeken is. Onder de uitsnede staat bij *Bron* waaruit de groep bestaat.
- Het venster *Groep opheffen* noemt de objecten zoals de lijst ze noemt (uit hun beschrijving of bijschrift), niet meer met hun korte zoekterm (melding Olaf). De namen zelf gingen nooit verloren: na het opheffen staan ze in de lijst zoals voor het groeperen.
- De AI-aangevulde versie heeft een doorzichtige achtergrond op een schaakbord, zoals de uitsnede: het wit dat met de rand verbonden is, wordt doorzichtig; wit binnen het onderwerp en alles binnen de vorm van de uitsnede blijft (wens Olaf). Ook de download is doorzichtig.
- Een groep aanvullen met AI: het onderwerp in de vraag aan Muse Image is de beschrijving of de naam van de groep, of anders de namen van de objecten erin, niet meer het woord *groep*.
- In het tabblad *AI-aangevuld* staat ook de **AI-prompt**, precies zoals die naar Muse Image ging (in het Engels; nu bewaard als `prompt`), cursief met het onderwerp als pil. Dat de app daarna de witte achtergrond doorzichtig maakt, staat er los onder, want dat hoort niet bij de prompt (wens Olaf).
- In het tabblad *AI-aangevuld* staan *Bron* en *Resolutie* in dezelfde stijl als onder de uitsnede (wens Olaf).

## [0.32.5] - 2026-11-06

### Toegevoegd

- De AI-aangevulde versie heeft in de vergroter een eigen tabblad *AI-aangevuld*, na *Uitsnede*, als er een is (wens Olaf). Na het aanvullen gaat de vergroter er vanzelf naartoe.
- De download van de AI-aangevulde versie heet in het Engels, zoals de rest van de bestandsnaam: *… (AI-augmented).png* (wens Olaf).
- Onder de AI-aangevulde versie staat de resolutie, naast die van de uitsnede, bijv. *Resolutie: 1536 × 1056 px (de uitsnede: 2754 × 1897 px)* (wens Olaf).
- Het venster bij *Weghalen* van de AI-aangevulde versie zegt nu wat er gebeurt: niet naar de prullenbak, het beeld blijft 30 dagen bewaard en is met *Afbeelding aanvullen met AI* gratis terug te halen (wens Olaf).
- Schakelaar *Toon wat de AI invulde* (wens Olaf): een magenta laag over de aangevulde versie op de plekken waar de uitsnede geen vorm had en de AI iets tekende. Bij benadering, want de AI tekent het hele beeld opnieuw. API: GET `…/objecten/{id}/aangevuld-ingevuld.png`.

## [0.32.4] - 2026-11-06

### Toegevoegd

- **AI-aangevulde versie** in de vergroter (opdracht Olaf, FO 7.7, backlog 19b): een knop met het bedrag laat Muse Image (`muse-image-1.0`) de witte gaten in een uitsnede invullen, bijv. waar op het origineel iets voor het object stond. Het resultaat staat apart onder de uitsnede, met een AI-merkje en de waarschuwing dat het verzonnen is; het is geen bron en gaat nooit als uitsnede naar Commons. Zonder zoeken op internet, gecachet, $0,01 per beeld in live-modus (eerst een bevestiging); in de proefmodus nagebootst. Downloaden als PNG, bekijken en weghalen. API: GET, POST en DELETE `…/objecten/{id}/aanvulling`, GET `…/aangevuld.png`. Live nog niet geprobeerd (geen betaalde aanroepen zonder opdracht).
- **Groeperen** (wens Olaf, FO 7.4, backlog 12g): van veel kleine objecten één object maken, zoals in PowerPoint. *Groeperen (n)* onder de objecten voor de geselecteerde, en onder de zoektermen *Groeperen: alle waterdruppels (15) · alle bladeren (9)* met één klik per zoekterm. De groep krijgt één kader om alle leden en de vereniging van hun maskers, heet bijv. *groep: waterdruppel (15)* en kan als één uitsnede naar Commons. De leden blijven bewaard: *Groep opheffen* in de lijst zet ze terug, en een nieuwe zoekopdracht zet ze niet los terug. Gratis. API: POST `…/groepen`, DELETE `…/groepen/{id}`.

### Gewijzigd

- Groeperen en *Groep opheffen* vragen eerst om bevestiging in een venster met de objecten erin, elk met een kleine uitsnede (wens Olaf). Bij groeperen kun je een eigen naam geven; leeg laten geeft de voorgestelde naam, die in het grijs in het veld staat (API: `"naam"` bij POST `…/groepen`). Bij opheffen zegt het venster ook als een bijschrift, beschrijving of opgeslagen uitsnede van de groep verloren gaat. De groene meldingen na groeperen en opheffen zijn weg.
- Is de AI-aangevulde versie klaar, dan schuift de vergroter ernaartoe (wens Olaf).
- De knop voor de AI-aangevulde versie heet nu *Afbeelding aanvullen met AI* / *Complete the image with AI* (wens Olaf).
- In *Wat je vond* scrolt op een breed scherm alleen de lijst van objecten: de schuifbalk staat naast de lijst en loopt niet meer door naast de knoppen eronder, die altijd zichtbaar blijven (wens Olaf). Alleen als zelfs een korte lijst niet past, scrolt de kolom zelf.
- Een groep beschrijven (*Wat is dit?*): de vraag aan de AI zegt nu waaruit de groep bestaat, bijv. *lemon (1), bunch of grapes (2)*, en om alleen daarnaar te kijken, niet naar wat verder in het kader te zien is (wens Olaf). Het antwoord onthoudt dat (`alleen_naar`); een eerder antwoord zonder die vraag wordt niet hergebruikt.
- De zekerheidsschuif loopt van de laagste tot de hoogste zekerheid op de afbeelding (wens Olaf): daaronder verandert er niets, daarboven zou alles verdwijnen.
- De knop heet nu *Geselecteerde objecten groeperen (n)* / *Group selected objects (n)* (wens Olaf).
- Backlog 19b: idee *AI-aangevulde versie* van een uitsnede met Muse Image, met de voorwaarden (geen bron, apart gemarkeerd, nooit als uitsnede naar Commons).
- Functioneel ontwerp 7.4 en backlog 12g: *Groeperen* uitgewerkt, met Olafs besluiten (5-11-2026): ook *Groepeer alle …* per zoekterm met één klik, en een groep mag als één uitsnede naar Commons. Nog niet gebouwd.

## [0.32.3] - 2026-11-05

### Toegevoegd

- Schuif **Detailniveau** bij *Beschrijf deze afbeelding* en bij *Zoektermen opnieuw vragen* (wens Olaf): van *Alleen het hoofdonderwerp* (1 zoekterm) via *Hoofdzaken* (ongeveer 3) en *Normaal* (tot 12, zoals voorheen) tot *Veel details* (tot 20 soorten, ook kleine dingen). De stand gaat mee in de vraag aan Muse Spark, staat bij het overzicht (`detailniveau`) en heeft een eigen plek in de cache; *Normaal* houdt de antwoorden van vóór de schuif. API: `detailniveau` in de body van POST `…/inventaris` en `…/inventaris/zoektermen`.
- Schuif **Minimale zekerheid** boven de objecten in *Wat je vond* (wens Olaf): verbergt objecten van de AI-beelddetectie onder de gekozen zekerheid, ook wat al gevonden is, gratis. Verborgen objecten zijn niet geselecteerd en gaan dus niet mee bij opslaan of beschrijven; terugschuiven laat ze weer zien. Onthouden in de browser.

### Gewijzigd

- Een afbeelding uit *Bekeken* opent binnen de app, zonder de pagina opnieuw te laden, zodat je meteen *Het bestand wordt opgehaald van Commons…* en het grijze skelet ziet (wens Olaf). Ctrl-klik opent hem nog steeds in een nieuw tabblad.
- *Niets gevonden voor …* zegt nu hoe je het anders probeert, met twee links (wens Olaf): *zoek met een ander of algemener woord* opent *Zoeken* met de term al ingevuld, *wijs het object aan of teken er een rechthoek omheen* opent *Aanwijzen of tekenen*.
- *Teruggezet uit de prullenbak* noemt het object, met de kleine uitsnede en de naam, zoals de melding bij het weggooien (wens Olaf).
- De melding *Naar de prullenbak* (met Ongedaan maken) en *Teruggezet* staan nu in de kolom *Wat je vond*, boven de lijst van objecten, waar je het object weggooide, en niet meer bovenaan de pagina (wens Olaf).

## [0.32.2] - 2026-11-05

### Toegevoegd

- Wachten op een bestand is zichtbaar (wens Olaf): na *Openen* staat onder de invoer *Het bestand wordt opgehaald van Commons…* met een voortgangsbalk, de seconden en een grijs skelet op de plek van het werkblad. Daarna, tot de afbeelding binnen is, een melding in de beeldkolom (de eerste keer haalt de server het origineel op) over een bewegend skelet; lukt het niet, dan een foutmelding. Zonder beweging bij *verminderde beweging*.

### Gewijzigd

- Functioneel ontwerp: Olafs antwoorden op de vragen bij het dashboard (17.10) en het starttegoed (8.6.6) zijn besluiten. Het dashboard wordt nu gebouwd, vóór OAuth, met de bewerker op `/bewerken`; de voorscan door AI is uitgesteld (te duur bij grote categorieën; backlog 19a). Het starttegoed is eenmalig 100 aanroepen, en een eigen Meta-sleutel gaat altijd voor. Fasering, besluitentabel, backlog 15a en 15c en de overdracht zijn bijgewerkt.

## [0.32.1] - 2026-11-05

### Toegevoegd

- Link naar de projectsite (GitHub Pages) in de footer van de app, tussen Documentatie en API; instelbaar met `PROJECTSITE_URL` (`.env.example`).

### Gewijzigd

- Functioneel ontwerp 8.5 *Werk per gebruiker* (besluit Olaf 5-11-2026): op Toolforge een eigen uitvoermap per ingelogde gebruiker, de cache en de AI-antwoorden gedeeld; met voorstellen voor de mapnaam, werk zonder inloggen, de verhuizing van de lokale mappen, het slot, de bewaartermijnen en de privacyverklaring. Nieuw backlogpunt 13a, bij OAuth (13).
- Functioneel ontwerp hoofdstuk 17 *Dashboard: collecties uit categorieën* (voorstel, op verzoek van Olaf): een categorie openen als raster van miniaturen, per bestand kiezen of er objecten in staan, een voorscan met SAM die de keuze voorstelt, en de gekozen bestanden als werkset één voor één in de bewerker; met schetsen, API, opslag, een volgorde voor de eerste bouw en negen vragen (17.10). Backlog 15a verwijst ernaar. Collecties zijn per gebruiker (besluit Olaf, 5-11-2026; FO 8.5 en 17.7). Merkjes en filters voor afbeeldingen die al bewerkt zijn, door jou in de app of op Commons (met de Mineventory of ander gereedschap), zodat je geen werk dubbel doet (17.4); twee vragen erbij (17.10).
- Functioneel ontwerp 8.6 *Starttegoed en een eigen Meta-sleutel* (voorstel, wens Olaf): op Toolforge ±$0,25 tegoed per ingelogde gebruiker, daarna een eigen sleutel voor de Meta Model API die versleuteld op de server staat en nooit via de API, logs of bestanden terugkomt; met API, beheer, verbruik en zes vragen (8.6.6). Nieuw backlogpunt 15c.
- Overdracht en backlog 12f: de code staat op GitHub; wat overblijft is `.env` bijwerken en de oude map verwijderen (Olaf).

## [0.32.0] - 2026-11-05

### Toegevoegd

- Projectsite voor GitHub Pages (besluit Olaf 5-11-2026: Pages is de documentatie en uitleg, de werkende app komt op Toolforge). `site/index.html` is een tweetalige landingspagina (NL/EN) met een klikbare carrousel van de schermafbeeldingen (pijlen, stippen, toetsen, pauze, vergroten), de functies, de werkwijze, de vergelijking met CropTool en de status per fase. `site/build.py` zet de documentatie (functioneel ontwerp, API, velden per sjabloon, privacy, overdracht, backlog, changelog) om naar webpagina's met menu en inhoudsopgave, met python-markdown in plaats van Jekyll, zodat de `{{…}}`-sjablonen in de docs heel blijven. De GitHub Action `.github/workflows/pages.yml` bouwt en publiceert de site bij elke push naar `main`. Geen externe lettertypen, scripts of CDN's.
- README: badge en alinea over de projectsite.

### Gewijzigd

- De verouderde API-paden van vóór 0.29.0 werken nog tot 0.33.0 (was 0.32.0, die werd de projectsite); OpenAPI, `docs/api.md`, de overdracht en backlog 12e zeggen dat.

## [0.31.4] - 2026-11-05

### Toegevoegd

- README: badges (versie, status, licentie, laatste commit, techniek) en een rondleiding langs de schermen: een geanimeerde carrousel (`docs/screenshots/carrousel.gif`) en een galerij van negen schermafbeeldingen met bijschriften (`docs/screenshots/`).

## [0.31.3] - 2026-11-05

### Gewijzigd

- De map is hernoemd naar `commons-mineventory`, de Python-omgeving opnieuw gemaakt; de GitHub-repo `KBNLwikimedia/commons-mineventory` is openbaar, met CLAUDE.md, de overdracht en de backlog erin (besluit Olaf 5-11-2026). Backlog 12f en `docs/overdracht.md` bijgewerkt.
- `.gitignore` sluit vóór het openbaar maken ook andere `.env.*`-bestanden uit (behalve `.env.example`), logbestanden, testdekking en `desktop.ini`.

## [0.31.2] - 2026-11-05

### Gewijzigd

- Overdracht vóór het hernoemen van de map: `docs/overdracht.md` heeft een paragraaf *Na het hernoemen* (Python-omgeving opnieuw, `.env`, controleren, GitHub-repo aanmaken) en beschrijft de interface van 0.31; CLAUDE.md legt uit waarom het package nog `cutter/` heet; BACKLOG 12f verwijst naar de stappen.

## [0.31.1] - 2026-11-05

### Gewijzigd

- Technische naam `commons-mineventory` in plaats van `commons-cutter` (backlog 12f, stap 1): de URL's in `.env.example` en de standaardwaarden in `cutter/config.py` (broncode, User-Agent), het npm-pakket, het sleeptype in de Bekeken-kolom, het pad in CLAUDE.md, README en het functioneel ontwerp (Toolforge-tool, repo, map). Het Python-package `cutter/` en de `cc-`-voorvoegsels blijven. De map hernoemen en de GitHub-repo aanmaken doet Olaf.

## [0.31.0] - 2026-11-05

### Gewijzigd

- De verouderde API-paden van vóór 0.29.0 werken nog tot 0.32.0; 0.31.0 werd de nieuwe naam (backlog 12e).
- **Nieuwe naam: Commons Mineventory** (besluit Olaf 5-11-2026), met de tagline *Detect objects in a Commons image. Find, cut out and describe them with AI.* / *Detecteer objecten in een Commons-afbeelding. Vind ze, snijd ze uit en beschrijf ze met AI.* De naam staat in de kop, de paginatitels, de teksten, de documentatie, de OpenAPI-titel, de User-Agent (`CommonsMineventory/0.1`), de volgcategorie (*Uploaded with Commons Mineventory*) en de projectpagina (`Commons:Commons Mineventory`). Map, repo, Toolforge-naam en package heten nog `commons-cutter`/`cutter`; backlog 12f.
- **Nieuw logo** (keuze Olaf): een afbeelding met twee gevonden objecten in stippelkaders, en ernaast een lijst: de inventaris. Het vervangt de schaar.
- *Selectie beschrijven* heet nu *Geselecteerde objecten beschrijven*, met een regel eronder die zegt wat de knop doet: alleen geselecteerde objecten zonder beschrijving tellen mee, hoeveel dat er zijn, en waarom de knop uit staat als ze allemaal al beschreven zijn (opnieuw beschrijven gaat per object in de vergroter).
- De uitkomst van *Dubbelingen samenvoegen* en *Geselecteerde objecten beschrijven* staat nu als melding onder die knoppen in plaats van bovenaan de pagina; vindt samenvoegen niets, dan staat er in rood dat er geen dubbelingen zijn (eerst: "0 dubbelingen samengevoegd"), anders in groen hoeveel er zijn samengevoegd; met een X om de melding weg te klikken.
- In de objectenlijst staat bij een object met een beschrijving *beschreven* (met uitleg bij aanwijzen), zodat je ziet welke *Geselecteerde objecten beschrijven* overslaat.
- Het (i) over bewaartermijnen staat niet meer naast de telling van de geselecteerde objecten (daar leek het over de selectie te gaan), maar onder de knoppen voor opslaan, zip en Commons, met het woord *Bewaartermijnen* erbij.

## [0.30.1] - 2026-11-05

### Toegevoegd

- `docs/overdracht.md`: de stand van zaken, de interface in het kort, afspraken die je niet uit de code haalt, werkwijze en valkuilen (zoals testen op een dummy-server), en wat openstaat.

### Gewijzigd

- De verouderde API-paden van vóór 0.29.0 werken nog tot 0.31.0 (eerst stond er 0.30.0); backlog 12e.
- Documentatie bijgewerkt: README (wat de app nu doet), CLAUDE.md (overdracht, testen op een dummy-server, vormafspraken), BACKLOG.md (12d, 12e), functioneel ontwerp (status v0.8).
- *Wat staat hierop?*: de regel bij het bijschrift zegt nu dat het meegaat als je hieronder op *Beschrijf deze afbeelding* klikt.
- In de vergroter heet *De vorm laten vinden* nu *Transparante PNG maken (omtrek vinden met AI, US$ 0,0025)*, met een tooltip met uitleg.
- Een bijschrift dat je in de vergroter typt maar niet opslaat, wordt toch opgeslagen als je naar een ander tabblad gaat (zoals *Wat staat hierop?*, dat het dan meteen gebruikt), naar een ander object gaat of de vergroter sluit.
- De uitleg bij *Bijschrift* in de vergroter staat nu als grijze tekst in het lege invoerveld: "Hint voor de AI: met een bijschrift geeft ‘Wat staat hierop?’ een betere beschrijving." Het (i)-knopje erbij is weg.
- *Aanwijzen of tekenen* geeft nu ook een uitkomst in het paneel, net als *Zoeken*: welk object er gevonden is, dat je op een bekend object klikte (gratis), of dat er op die plek niets is, met een tip; en bij een rechthoek onder welke naam hij is toegevoegd.

## [0.30.0] - 2026-11-05

### Gewijzigd

- *Naar de prullenbak* in de vergroter laat de vergroter open: hij gaat door naar het volgende object van de lijst (aan het eind het vorige), en sluit alleen als er geen objecten meer zijn. Ongedaan maken in de melding blijft.
- Met *Aanwijzen* of *Tekenen* aan blijft de muis een vizier (kruisje), ook boven een kader; eerder werd het daar een handje. Ook de tooltip met de naam van een object blijft dan weg.
- De vergroter heeft in de kop *Vorige* en *Volgende* (ook met ← en →, behalve tijdens het typen), met "3 / 31" ertussen: in de volgorde van de lijst *Wat je vond*; de lijst en het beeld lopen mee. De titel toont de naam zoals de lijst (*boom 2*).
- *Aanwijzen*: een klik telt alleen als een bestaand object als hij op de vorm (het masker) van dat object valt, niet al binnen zijn kader. Een vogel vóór het kader van een boom is nu aan te wijzen. Objecten zonder masker (regio's van Commons, getekende rechthoeken) houden een klik niet meer tegen. De kosten worden daarom bij elke klik vooraf gemeld.
- Meldingen over één object (zoals *Naar de prullenbak verplaatst* met *Ongedaan maken*) passen op één compacte regel: een kleine miniatuur, de naam, de tekst en de acties; de beschrijving staat in de tooltip.
- *Naar de prullenbak* (in de app en op de pagina Objecten) heeft in de bevestiging een vinkje *Niet meer vragen*: met dat vinkje en *Naar de prullenbak* vraagt de app het in dit tabblad niet meer, tot je het sluit (sessionStorage). Ongedaan maken in de melding erna blijft.
- Na een zoekactie staat de uitkomst in het blok waar je zocht (Zoeken, AI-suggesties of Uit Commons): hoeveel objecten er gevonden zijn voor welke term, hoeveel uitgesloten met MIN, of dat er niets is gevonden, met een tip. Eerder kwam dat alleen als melding bovenaan de pagina.
- *Selectie beschrijven* (met het bedrag op de knop) en *Dubbelingen samenvoegen* staan nu onderaan *Wat je vond*, boven *Selectie opslaan*: ze werken op wat je gevonden en aangevinkt hebt. Het blok *Bulk-operaties* in *Objecten zoeken* is vervallen.

### Toegevoegd

- De beschrijving van de hele afbeelding (*AI-suggesties voor deze afbeelding*) is met de hand aan te passen, net als bij een uitsnede: een potloodje achter het Nederlands, het Engels en de gelezen tekst, met Opslaan en Annuleren, *Met de hand aangepast*, *Terug naar de AI-tekst* en *Ongedaan maken*. API: `PATCH …/pagina/{n}/inventaris`.
- *Eerdere beschrijvingen* van de afbeelding: elke versie, van de AI of met de hand, blijft bewaard (hooguit 30), ook bij *Beschrijving opnieuw* of *Verwijderen*; met *Deze gebruiken* terug te zetten (de zoektermen blijven) en per versie te verwijderen. API: `GET …/inventaris/geschiedenis`, `PUT …/inventaris/beschrijving`, `DELETE …/inventaris/geschiedenis/{versie}`.
- Bij de zoektermen naast *alle aan · alle uit* ook *omkeren*.
- De privacyverklaring ook in het Engels (`docs/privacy.en.md`): `/privacy` volgt de taal van de interface, met een link naar de andere taal. Beide bijgewerkt met wat er nu in de browser bewaard wordt (*Bekeken*, *Opzij gezet*, ingeschoven kolommen, uitgezette zoektermen).
- Tweetaligheid nagelopen: in de Engelse interface verschijnt geen Nederlandse tekst van de server meer. Foutmeldingen: in het Nederlands de eigen melding van de server, in het Engels de vertaling van de foutcode (alle codes vertaald, ook de algemene per HTTP-status). Niet-ondersteunde bestanden (`niet_ondersteund_code`), de rechtenredenen in Metadata (`reden_codes`), de controle vooraf (`detail` per waarschuwing) en de kolom Term in het verbruik (bij AI-beschrijvingen het model en het deel) worden nu vertaald.
- De namen bij de kaders in het beeld (en in de tooltip) krijgen dezelfde nummers als in de lijst als een naam vaker voorkomt: *man 1*, *man 2*, … (`numberedNames` in state.js).
- *Eerdere beschrijvingen* (van de afbeelding en van een uitsnede): de hele tekst als popup bij aanwijzen, en *Hele tekst tonen* (klik op de versie) klapt hem uit. Het kopje van elke versie is kleiner.

## [0.29.0] - 2026-11-05

### Toegevoegd

- Bevestigingen kunnen opmaak hebben: alinea's, een vet kopje en een lijst. De bevestigingen van *Bekeken* gebruiken dat: de vraag, dan *Wat blijft*, *Terug naar de afbeelding* en *Echt verwijderen*, met links naar de pagina Objecten en de Prullenbak. De M-id is een link: een klik opent de afbeelding weer (in de invoerbalk) en zet hem terug bij Bekeken.
- *Bekeken*: een gebied **Opzij gezet** onderaan de kolom, met een kop die in- en uitklapt (onthouden). Het prullenbakje bij een afbeelding zet die daar neer, zonder bevestiging; slepen kan ook, in beide richtingen. In *Opzij gezet* zet de pijl omhoog een afbeelding terug en haalt het prullenbakje hem helemaal van de lijst (na een bevestiging). Een afbeelding weer openen zet hem ook terug. De lijst houdt nu 50 afbeeldingen bij. De link onderaan heet *Hele lijst wissen (Bekeken én Opzij gezet)*, zodat duidelijk is dat beide gebieden leeg gaan.
- Uitleg van het verschil tussen een *object* (wat er gevonden is, alleen gegevens) en een *uitsnede* (het beeldbestand dat je ervan opslaat): in het infovenster van *Wat je vond*, bij de bewaartermijnen, op de pagina Objecten, in de bevestigingen van de prullenbak en van de lijst *Bekeken*, en in README, functioneel ontwerp (*Begrippen*) en docs/api.md. De bevestiging bij *Bekeken* zegt ook hoe je terugkomt bij de afbeelding (de M-id in de invoerbalk, of via de pagina Objecten).
- Een afbeelding uit de lijst *Bekeken* halen (of de lijst wissen) vraagt eerst een bevestiging, met de uitleg dat alleen de vermelding verdwijnt: afbeelding, objecten, beschrijvingen en uitsneden blijven, en objecten verwijder je via de Prullenbak.
- Elke kolom (Bekeken, Beeld, Objecten zoeken, Wat je vond) schuift met de pijl in zijn kop weg tot een smalle strook met de naam (en het aantal); een klik op de strook opent hem weer. Het beeld neemt de vrije ruimte; is het beeld ingeschoven, dan de eerste open kolom. Onthouden in de browser; op smalle schermen niet van toepassing.
- Een kolom *Bekeken* helemaal links: de afbeeldingen die je in deze browser opende, met miniatuur, de huidige gemarkeerd. De breedte is te verslepen. *Laatst bezocht* staat daardoor niet meer boven de objecten. Op smalle schermen is de kolom verborgen.
- *AI-suggesties voor deze afbeelding*: beschrijving en zoektermen elk apart opnieuw vragen of verwijderen. De eerste vraag blijft één aanroep voor beide (het goedkoopst). Daarna staat onder de beschrijving *Beschrijving opnieuw* en onder de zoektermen *Zoektermen opnieuw*, elk met het bedrag: één nieuwe, betaalde aanroep voor alleen dat deel, het andere deel (en je vinkjes) blijft staan. *Verwijderen* per deel is gratis en vraagt eerst om bevestiging; gevonden objecten blijven. Dit vervangt *Opnieuw om suggesties vragen*. API: `POST …/inventaris` met `deel`, `DELETE …/inventaris?deel=`.
- *AI-suggesties voor deze afbeelding*: een vinkje in elke zoekterm om die wel of niet mee te nemen met *Alle objecten detecteren* (dan *Gekozen termen detecteren (n)*, met het bedrag voor alleen die termen), met *alle aan* en *alle uit*. Uitgezette termen worden doorgestreept; de keuze wordt per bestand en pagina in de browser onthouden.

### Gewijzigd

- De API is helemaal RESTful (docs/api.md, *Afspraken* en *Verouderde paden*): een object heet `…/pagina/{n}/objecten/{object_id}` (meervoud, zoals de lijst); een eerdere beschrijving terugzetten is `PUT …/beschrijving` met `{"versie"}`; één versie verwijderen `DELETE …/beschrijving/geschiedenis/{versie}`; dubbelingen samenvoegen `POST …/pagina/{n}/samenvoegingen`; de controle vooraf een `GET …/commons/controle?objecten=pagina:id,…`; een deel van het paginaoverzicht `POST` of `DELETE …/inventaris/{deel}`. De oude paden werken nog tot 0.30.0, met `Deprecation: true` en een `Link` naar het nieuwe pad, en staan in OpenAPI als `deprecated`.
- Nieuwe volgorde van de kolommen, van links naar rechts in de volgorde van het werk, zoals in de Delpher Uitsnijder: beeld, *Objecten zoeken* (het detectiepaneel, eerst *Zoeken en bewaren*), *Wat je vond* (de objecten). De knoppen *Selectie opslaan*, *Downloaden (zip)* en *Naar Commons…* staan nu onder de objecten en blijven in beeld als de lijst scrollt. Op een telefoon: tabbladen Beeld, Detectie, Objecten.
- *AI-suggesties voor deze afbeelding* in de volgorde van het werk: eerst de vraag (met uitleg en bedrag), dan het antwoord van de AI in een eigen kader, dan de zoektermen met *Alle objecten detecteren*, dan wat er gevonden is, en als laatste *Opnieuw om suggesties vragen* met zijn uitleg. Uitleg is in het hele detectiepaneel kleiner en grijs (`cc-uitleg`), zodat die niet meer op een AI-resultaat lijkt.
- *AI-suggesties voor deze afbeelding*: boven de zoektermen staat nu dat je met een zoekterm laat zien waar dat op de afbeelding staat (met de kosten per term), en *Alle objecten detecteren* staat direct achter de zoektermen in plaats van eronder.

### Opgelost

- Boven het beeld stonden twee percentages naast elkaar (de huidige zoom en de knop *100%*). De knop heet nu *Ware grootte*; het percentage is de huidige zoom.
- *Maskers*, *Kaders* en *Namen* boven het beeld zijn uitgeschakeld zolang er geen objecten zijn.
- Een knop die breder is dan een smalle kolom (zoals *Alle objecten detecteren* met het bedrag) werd aan beide kanten afgekapt; de tekst loopt nu door op een volgende regel.

## [0.28.0] - 2026-11-04

### Toegevoegd

- Metadata: het werk op Wikidata zoals `{{Artwork}}` het op Commons toont. Het item komt uit `|wikidata=` in het sjabloon of, als dat er niet is, uit *digitale weergave van* (P6243) in de gestructureerde gegevens van het bestand, zoals `{{Artwork}}` zelf doet. Getoond worden titel, maker, datum, beschrijving, soort object, onderdeel van, beeldt af, materiaal, afmetingen, collectie, inventarisnummer, locatie, plaats van vervaardiging en links. Datum en maker uit dat item gaan nu ook mee in het Commons-concept als het bestand zelf ze niet heeft.
- Een kop boven de linker- en de rechterkolom: *Wat je vond* en *Zoeken en bewaren*, met één regel uitleg en een (i)-venster dat opsomt wat je in die kolom kunt doen (`ColumnHeader.vue`).
- Een tagline in de kop van de pagina: "Objecten vinden, uitsnijden en beschrijven" (Engels: "Find, cut out and describe objects"), vóór "werkt met Wikimedia Commons"; ook als beschrijving van de pagina (`<meta name="description">`).
- Functioneel ontwerp 9.7 (voorstel, nog niet gebouwd): *beeldt af* en caption voor de hele afbeelding, in een eigen venster; backlogpunt 15b.

### Gewijzigd

- *Selectie beschrijven* is uitgeschakeld zolang er geen aangevinkte objecten zonder beschrijving zijn, en toont hoeveel het er zijn; *Dubbelingen samenvoegen* is uitgeschakeld bij minder dan twee objecten. Een korte regel zegt wat je eerst moet doen.

### Verwijderd

- De knop *Slim detecteren* in *Bulk-operaties*: eerst AI-suggesties vragen en dan *Alle objecten detecteren* doet hetzelfde.
- De knop *Alles detecteren* in *Bulk-operaties*: *Alle objecten detecteren* bij de AI-suggesties doet hetzelfde, met termen die bij de afbeelding passen in plaats van een vaste lijst. In de API blijft `modus: "alles"` bestaan.

## [0.27.2] - 2026-11-04

### Opgelost

- De opruimtaak (`flask --app app opruimen --echt`) schreef `objecten.json` zonder het slot van de app. Als je op hetzelfde moment in de app iets op die pagina wijzigde, kon die wijziging verloren gaan. De app en de opruimtaak delen nu één slot dat ook tussen processen werkt (`cutter/slot.py`, een slot op `uitvoer/.slot`; ook voor meerdere workers op Toolforge). Alleen tellen (zonder `--echt`) wacht niet op het slot.

## [0.27.1] - 2026-11-04

### Toegevoegd

- *Eerdere beschrijvingen*: een prullenbakje per versie om die (na bevestiging) te verwijderen. Een AI-antwoord dat nog in de cache staat, blijft voor dit object weg; de cache zelf blijft. API: `DELETE …/beschrijving/geschiedenis?versie=…`.

### Opgelost

- De knop *Deze gebruiken* in *Eerdere beschrijvingen* werd bij een lange tekst afgekapt; de knoppen houden nu hun volle breedte.

## [0.27.0] - 2026-11-04

### Toegevoegd

- *Eerdere beschrijvingen* is nu versiebeheer, voor AI-antwoorden én je eigen aanpassingen: elke keer dat je een tekst met de hand wijzigt (onderwerp, naam, beschrijving, tekst in of rond het beeld; ook in de lightbox en op het tabblad Commons-concept), gaat de versie zoals die was eerst naar de geschiedenis. Elke versie heeft een eigen tijd (`bewerkt_op` voor een aanpassing, tot op de milliseconde) en is met *Deze gebruiken* terug te zetten. De lijst toont "met de hand aangepast op …" en ook de tekst in en rond het beeld. Een wijziging die niets verandert, maakt geen nieuwe versie. API: de geschiedenis geeft per versie `versie`; terugzetten met `{"versie": …}`.
- `{{Art Photo}}` wordt overgenomen als `{{Art Photo}}` (viel terug op `{{Information}}`): kunstenaar, plaats, fotograaf, fotodatum en beide licenties gaan mee, de beschrijving van de hele foto niet; de titel wordt de caption van de uitsnede.

### Gewijzigd

- Eén regel voor "hetzelfde beeld": *Alles detecteren*, *Dubbelingen samenvoegen* en het opslaan gebruiken nu allemaal `same_picture` (ook een kleiner kader dat bijna helemaal in een groter ligt); regio's van Commons worden nooit samengevoegd. *Alles detecteren* gebruikte eerder alleen de overlap (IoU).
- Eén functie haalt labels en beschrijvingen van Wikidata op (`_wikidata_entities`), in plaats van drie bijna gelijke lussen; de verzoeken zelf zijn ongewijzigd.

## [0.26.0] - 2026-11-04

Backlog 12c: de open punten uit de code-review.

### Beveiliging

- Budget: een betaalde aanroep boekt zijn kosten vooraf en houdt die vast zolang hij loopt (`Verbruik.reservation`), zodat gelijktijdige vragen samen de daglimiet of het dagbudget niet meer kunnen overschrijden. SAM-aanroepen geven nu ook hun prijs mee aan de controle (het budget werd eerder pas achteraf bewaakt). Hooguit 20 zoektermen per opdracht (`too_many_terms`).
- Op een server (niet in debug-modus) zijn het verbruikslog (met gebruikersnamen) en het legen van de hele prullenbak alleen voor ingelogde gebruikers op de toegangslijst, tot OAuth de gebruikers scheidt. Lokaal verandert er niets.

### Opgelost

- Foute invoer geeft een nette 400 in plaats van een 500: NaN of oneindig in een punt, rechthoek of minscore, een punt zonder x of y, een lijst id's die geen lijst van teksten is, een verkeerd object bij het legen van de prullenbak.
- Vreemde gegevens van Commons worden overgeslagen in plaats van een fout te geven: een regio als `1.2.3` of `nan`, een bestandsnotitie met `dimx=nan`.
- `objecten.json` en `bestand.json` worden atomisch geschreven (eerst een tijdelijk bestand): een crash laat nooit een half bestand achter.
- Zoeken op Wikidata: een laat antwoord op een oudere vraag overschrijft geen nieuwer resultaat meer, en een lopende zoekopdracht stopt als het venster sluit of een ander object opent.
- Bij het sluiten van de vergroter stoppen alle timers, en de viewer kijkt niet meer naar de grootte van een element dat weg is.
- Pagina *Objecten*: een gekozen bron of bestand zonder objecten meer (alles naar de prullenbak) valt uit de keuze; de lijst liep daardoor vast.

### Gewijzigd

- Sneller: het grotere beeld van *wat de AI ziet* (lightbox) wordt één keer gemaakt en daarna uit de cache gehaald; het opzoeken van eerdere beschrijvingen doorzoekt de hele cache hooguit eens per minuut; het verbruikslog wordt alleen opnieuw gelezen als het veranderd is.
- Minder dubbele code: één Wikidata-zoeker voor alle zoekvelden (`frontend/wikidata.js`), één hulp voor de hoogte van tekstvakken (`frontend/autosize.js`), één onderdeel voor *opgeslagen, nog … dagen* (`SavedLabel.vue`), de prijs van een SAM-aanroep op één plek (van de server, `sam_usd`), één functie voor de tekst van een modelantwoord.
- Toegankelijkheid: de knoppen per object en per bezocht bestand noemen het object of bestand in hun naam, de huidige pagina heeft `aria-current="page"`, de tabbladen op de telefoon werken met de pijltjestoetsen, Home en End, en de kolommen zijn gekoppeld aan hun tabblad; de knop + bij de categorieën heeft een naam.

## [0.25.0] - 2026-11-04

Uit een kritische review van code en documentatie (4-11-2026).

### Beveiliging

- Zonder `FLASK_SECRET_KEY` gebruikt de app een willekeurige sleutel per proces in plaats van een vaste, en een sessiecookie telt (tot OAuth) niet meer als login. Wie de vaste sleutel kende, kon eerder een cookie met een gebruikersnaam ondertekenen en betaalde aanroepen doen.
- CSRF: verzoeken die iets veranderen of geld kosten (POST, PATCH, DELETE) komen alleen nog van de eigen pagina's van de app (Origin en Sec-Fetch-Site) en moeten JSON zijn. Een andere website kon de browser eerder een betaalde vraag laten doen (code `cross_site`, 403; `not_json`, 415).
- Wikitekst-injectie: vrije tekst in het Commons-concept (AI-teksten, captions, beschrijving, inscripties) staat er nu letterlijk in, met de wikitekens als HTML-entiteit. Tekst als `}}`, `[[Category:…]]`, `{{subst:…}}`, `~~~~` of `__NOINDEX__` kan geen sjabloon, categorie of handtekening meer toevoegen. Sjablonen uit het origineel (zoals `{{Creator:…}}`) blijven werken. Categorienamen worden gecontroleerd.
- De configuratie in de pagina escapet `<`, `>` en `&`, zodat tekst uit de URL het script niet kan afsluiten. Taallinks geven geen Flask-interne parameters (`_external` …) door.
- De opschoner van de Commons-weergave laat geen `position`, `z-index` of `transform` meer door (geen elementen over de app heen) en ziet CSS-escapes.
- Prompt-injectie: de tekst die het paginaoverzicht las, kan de markeringen van zijn eigen blok niet meer bevatten; elk tekstveld van een AI-antwoord is hooguit 4000 tekens.
- Strengere controle van een concept-PATCH (datum, maker, gekozen, talen van caption en beschrijving, `bron`) en van de M-id bij definitief verwijderen.

### Opgelost

- Commons-concept: een wijziging die nog opgeslagen moest worden, kon bij snel wisselen van object op het nieuwe object terechtkomen; nu gaat die naar het juiste object, en herladen gooit geen niet-opgeslagen wijziging meer weg. Dezelfde wijziging wordt niet meer twee keer verstuurd.
- Na Broncode → Weergave stonden de potloodjes en *[bewerken]* er niet meer.
- *Ongedaan maken* na *Naar de prullenbak* zette het object terug in het bestand dat op dat moment open was, niet in het eigen bestand.
- Het paginaoverzicht van een pagina die je net verliet, kon op de nieuwe pagina verschijnen.
- De vergroter wist bij een ander object ook de zoekopdracht en foutmelding van het vorige.

### Verwijderd

- Ongebruikte vertalingen, CSS-regels en code (onder meer een dubbele regel en de Wikidata-beschrijving van het oude formulier).

### Gewijzigd

- Documentatie bijgewerkt tot 0.24.2: README (functies), CLAUDE.md (stand, techniek, beheerpaneel), BACKLOG (nummering, gedane punten, open punten uit de review), functioneel ontwerp, privacyverklaring (wat naar Meta en Wikidata gaat), `.env.example` en de OpenAPI-beschrijving (bodies zoals de code ze leest).

## [0.24.2] - 2026-11-04

### Gewijzigd

- Lightbox: het tekstvak bij *Aanpassen* is zo hoog als de tekst die erin staat (een korte tekst geeft een laag vak), en hooguit zo hoog als het venster; een lange tekst scrolt.

## [0.24.1] - 2026-11-04

### Gewijzigd

- Commons-concept: het potloodje bij *Inscriptions* opent nu een venster op hetzelfde tabblad om *Tekst in het beeld* en *Tekst rond het beeld* te bewerken, in plaats van naar *Wat staat hierop?* te springen. De tekst wordt bij de beschrijving van het object opgeslagen, dus beide tabbladen tonen dezelfde tekst.

## [0.24.0] - 2026-11-04

### Gewijzigd

- Commons-concept, nu net als een bestandspagina op Commons: twee tabbladen, *Bestandsinformatie* en *Gestructureerde gegevens*. Op *Bestandsinformatie* staat bovenaan het kader *Captions* met *Bewerken* rechts, dan de weergave met *[bewerken]* achter de kop Summary (beschrijving, datum en maker in één venster) en bij Licensing de opmerking *van het origineel*; de potloodjes per rij blijven. Daaronder de categorieën. Op *Gestructureerde gegevens* staan de uitspraken, met 'beeldt af' (P180) bovenaan en bewerkbaar, ook als er nog geen item is: zoals op Commons met het zoekveld *Zoek om items toe te voegen*. Op *Gestructureerde gegevens* heeft elke uitspraak die van het origineel komt (auteursrechtenstatus, licentie, maker, datum van creatie, collectie) rechts *Bewerken*, zoals op Commons: je past alleen de waarden aan (een Wikidata-item via zoeken, een datum als 1708, 1708-02 of 1708-02-28, bij de maker ook 'onbekend'), haalt er een weg of voegt er een toe; de kwalificaties van het origineel blijven, nieuwe kwalificaties of bronnen kunnen niet. De feiten van het bestand zelf (type, MIME-type, checksum, grootte, afmetingen) zijn niet te bewerken. Een melding zegt dat verder verfijnen na de upload op Commons zelf gebeurt. API: veld `sdc_waarden` in het concept. Weergave en Broncode staan weer naast elkaar. *Formaat* (JPG/PNG) staat nu rechts naast de bestandsnaam. Per tabblad een knop *Broncode* om de wikitekst of JSON te zien (alleen lezen).

## [0.23.0] - 2026-11-04

### Toegevoegd

- Commons-concept: je bewerkt de uitsnede nu op de Commons-pagina zelf. In de weergave zoals Commons die toont, heeft elke rij die uit het concept komt een potloodje (Description, Title, Date, Author/Maker); dat opent een klein venster met *Opslaan* en *Annuleren*, waarna Commons de weergave opnieuw maakt. Het potloodje bij *Inscriptions* gaat naar *Wat staat hierop?*. De categorieën staan eronder in een balk zoals op Commons, met × om weg te halen, *Terugzetten* en een veld om er een toe te voegen. In de gestructureerde gegevens pas je de captions aan met een potloodje, haal je een 'beeldt af'-item weg met × en zoek je er een bij. Het aparte formulier (Caption, Beschrijving, Datum, Maker, Inscripties, Categorieën, Beeldt af) is weg; bovenaan staan nog Bestandsnaam, Formaat en de rechten. De broncode (wikitekst en JSON) blijft alleen-lezen. Rijen van de informatiesjablonen houden daarvoor hun id (`fileinfotpl_…`) in de opgeschoonde HTML.
- *Voorstellen voor 'beeldt af' (P180)*: het zoekveld geeft suggesties terwijl je typt (na twee letters en een korte pauze): Wikidata-items met Q-nummer en beschrijving. Kies er een en hij komt in *beeldt af* van het Commons-concept. Enter of *Zoeken* toont alle treffers als lijst. De suggesties staan compact (kleine letter, één regel per item), en zolang ze open zijn is er ruimte onder het blok, zodat ze onderaan de vergroter passen.
- Commons-concept: een blok *Inscripties* (na Datum en Maker) toont welke gelezen teksten als `{{Inscription}}` meegaan (type `text` en `caption`) en waar: in `inscriptions` of, bij `{{Information}}` en `{{Book}}`, als extra rij in `other fields`. Met een link naar het sjabloon en naar *Wat staat hierop?* om de tekst aan te passen.
- Staat de muis in het beeld op een object waarvan de rij in de objectenlijst buiten beeld staat, dan scrolt de lijst mee tot die rij zichtbaar is (alleen de lijst, niet de pagina; na een korte pauze, zodat de lijst niet springt als je de muis over het beeld beweegt).

## [0.22.1] - 2026-11-04

### Gewijzigd

- *Wat staat hierop?*: in plaats van één knop *Tekst aanpassen* heeft elk veld een eigen potloodje, achter de tekst: Onderwerp (nl en en samen), Naam, Beschrijving (nl en en samen), Tekst in het beeld en Tekst rond het beeld. Het veld wordt ter plekke bewerkbaar, met *Opslaan* en *Annuleren* (Esc). *Naam* is nu ook met de hand aan te passen (ook via de API). Het tekstvak is meteen even hoog als de tekst, en heeft bij één veld geen extra label. *Ongedaan maken*, *Terug naar de AI-tekst* en *Beschrijving wissen* blijven.
- Het linkje onder het voorbeeld heet nu *groot bekijken, tekst controleren en aanpassen*.
- *Voorstellen voor 'beeldt af' (P180)*: de kop linkt naar P180 op Wikidata, en er is een zoekveld om zelf naar Wikidata-items te zoeken (gratis, alleen lezen). Een gevonden item voeg je met + toe aan *beeldt af* in het Commons-concept. Het blok staat er nu ook als de AI geen voorstellen gaf.

## [0.22.0] - 2026-11-04

### Toegevoegd

- Commons-concept: *Tekst in het beeld* en *Tekst rond het beeld* gaan mee naar Commons in `inscriptions`, met het sjabloon `{{Inscription}}` (type `text` voor de tekst in de uitsnede, `caption` voor de tekst eromheen op het origineel), regelovergangen behouden. `{{Information}}` en `{{Book}}` hebben geen inscriptions-veld; daar wordt het een extra rij *Inscripties* in `other fields`.
- Lightbox: bij *Aanpassen* is het tekstvak bijna zo hoog als het venster en blijft het beeld even groot, zodat je de tekst ernaast kunt blijven lezen. Komt het grote beeld niet binnen, dan staat er een melding met *Opnieuw proberen* in plaats van een gebroken afbeelding.
- Vergroter: in de kop, op alle drie de tabbladen, "Uitsnede uit" met de naam van het origineel als link naar de bestandspagina op Commons.
- Hoofdviewer: een zoomschuif naast de knoppen − en +, van 2 tot 300%. De schuif is logaritmisch, zodat elke stap even groot voelt, ook bij een klein percentage.
- *Wat staat hierop?*: klik op het voorbeeld *wat de AI ziet* (of op *groot bekijken*) voor een lightbox met dat beeld in een veel grotere resolutie (tot 3000 pixels), passend in het venster, op 100%, of met een zoomschuif van 10 tot 400%. Net als in de hoofdviewer zoomt het scrollwiel rond de muis en verplaats je het beeld door te slepen. Beide teksten zijn daar ook met de hand aan te passen (*Aanpassen*, dan *Opslaan* of *Annuleren*), terwijl je naar het beeld kijkt; dat werkt als *Tekst aanpassen* in de vergroter, met *Ongedaan maken* en *Terug naar de AI-tekst*. Ernaast staan *Tekst in het beeld* en *Tekst rond het beeld* die de AI las, zodat je ze op het beeld kunt controleren. De API geeft de grotere versie met `invoer.jpg?max=` (tot 4000 pixels); het model zelf krijgt altijd 1024.

## [0.21.2] - 2026-11-04

### Gewijzigd

- Vergroter, tabblad *Uitsnede*: zolang de uitsnede nog gemaakt wordt (bij een groot origineel kan dat even duren), staat er een voortgangsbalk met de tekst "De uitsnede wordt gemaakt in volledige resolutie…". Ook na het wisselen tussen PNG en JPG. Lukt het laden niet, dan staat er een foutmelding in plaats van een leeg vak.

## [0.21.1] - 2026-11-04

### Gewijzigd

- "Opgeslagen, *nog … dagen*" staat in de objectenlijst en op de pagina *Objecten* in een kleinere letter; de resterende periode staat cursief en vet, zodat die opvalt (in de laatste week in oranje). Zo ook in de vergroter.
- Pagina *Objecten*: onder elk object staat "Uitsnede uit" met de naam van het origineel (zonder "File:"), als link naar de bestandspagina op Commons; zo ook in de prullenbak.

## [0.21.0] - 2026-11-04

### Toegevoegd

- Uitsneden uit originelen boven 100 megapixel (FO 5.4): de app leest zo'n origineel met libvips (`pyvips[binary]`, nieuw in `requirements.txt`) stuk voor stuk, in volledige resolutie, in plaats van het te weigeren. Detecteren gebeurt op de verkleinde versie, zoals altijd. JPEG, PNG en (meerpagina-)TIFF; 16-bits, grijs en CMYK worden 8-bits sRGB. De bestandsregel meldt het bij zo'n groot bestand. Gemeten: een uitsnede uit een JPEG van 150 megapixel piekt op ongeveer 100 MB in plaats van ongeveer 450 MB. Zonder pyvips weigert de app zulke bestanden, zoals voorheen.
- Bij elke opgeslagen uitsnede staat hoe lang die nog bewaard wordt: "opgeslagen, nog 23 dagen" in de objectenlijst en op de pagina *Objecten*, met de datum in de tooltip, en in de laatste week in oranje. In de vergroter staat het onder *Opgeslagen*, met de (i) over de bewaartermijnen. De API geeft het als `opgeslagen.verloopt` en `opgeslagen.laatst_gebruikt`, gerekend zoals de opruimtaak dat doet.

### Verwijderd

- Snel zoeken ook uit de code: de API-modus `categorie`, de twaalf vaste groepen in `cutter/prompts.py`, `snel_zoeken` in de paginaconfiguratie en de vertalingen `quick.*`. De AI-suggesties per afbeelding vervangen het (zie 0.11.0). `docs/api.md`, het FO, de OpenAPI-beschrijving en de backlog zijn bijgewerkt.

## [0.20.0] - 2026-11-04

### Gewijzigd

- Commons-concept, sjabloon van het origineel (besluiten van Olaf, `docs/artwork-velden.md`): een uitsnede is een detail van hetzelfde object. Wat over het object gaat, gaat mee: ook `object type`, `department`, `place of creation`, `place of discovery`, `notes`, en bij KB-prenten `publisher` en `place of publication`. Wat over het hele beeld of de maten gaat, niet: `dimensions`, `depicted people`, `depicted place`, `exhibition history`. Nieuw voor de uitsnede: `depicted part` (nl/en) en `inscriptions` (de tekst in beeld). Uit `other_fields` gaan de rijen over het object mee (bijv. *Binder/bindery*), die over het beeld niet. De velden staan in de volgorde van de documentatie.
- Aliassen uit de documentatie worden herkend (`year`, `publication date`, `technique`, `material`, `size`, `gallery`, `museum`, `id`, en bij `{{Artwork}}` en `{{Photograph}}` `location`), in de spelling van het origineel.
- `{{Map}}` wordt overgenomen zoals `{{Artwork}}`: kaartdatum, drukdatum, plaats, blad en schaal gaan mee, het middelpunt (`latitude`, `longitude`) en de legenda niet. `{{Photograph}}` houdt ook `camera coord`, `{{Book}}` ook `wikisource`.
- Categorieën: een uitsnede van een bestand uit *Media contributed by Koninklijke Bibliotheek* komt in *Cut-outs from media contributed by Koninklijke Bibliotheek*, een uitsnede uit *Media from Delpher* in *Cut-outs from media from Delpher*; de partnercategorie zelf gaat niet mee. Dat loopt via het partnersjabloon in `source`, met de bestaande parameter `category=`: `{{Koninklijke Bibliotheek|category=[[Category:Cut-outs from media contributed by Koninklijke Bibliotheek]]}}` (en zo ook `{{Delpher}}`). De vermelding van de partner blijft dus staan.

### Gewijzigd

- `docs/artwork-velden.md`: per veld van `{{Artwork}}`, `{{Photograph}}` en `{{Book}}` wat het Commons-concept nu doet en een voorstel (overnemen, opnieuw invullen of weglaten), met een steekproef van 596 KB-bestanden op Commons en de besluiten van Olaf.

## [0.19.0] - 2026-11-04

### Toegevoegd

- Op een telefoon (smaller dan 48rem, ongeveer 770 pixels) zijn de drie kolommen tabbladen: *Objecten*, *Beeld* en *Detectie* (FO 10.5), in een balk die bovenaan blijft staan. *Beeld* is het eerste. Op grotere schermen verandert er niets.

### Gewijzigd

- In de uitlegpopups kan tekst vet staan; in *Hoe lang wordt dit bewaard?* staan de termijnen, "geen archief" en "blijft altijd" vet.

## [0.18.0] - 2026-11-04

### Toegevoegd

- Opruimtaak voor de bewaartermijnen (FO 12.1): `flask --app app opruimen` telt wat weg zou gaan, `--echt` verwijdert het. Originelen en de Commons-cache na 7 dagen, niet-geüploade uitsneden en maskers na 30 dagen, detecties en beschrijvingen na 1 jaar, telkens vanaf het laatste gebruik. Het verbruikslog blijft altijd. De app zet bij elk lezen de toegangstijd van het bestand, zodat de termijn vanaf het laatste gebruik telt.
- De bewaartermijnen staan in de interface: een (i) met popup *Hoe lang wordt dit bewaard?* naast het aantal objecten boven *Selectie opslaan*, en op de pagina *Objecten* een regel dat opgeslagen uitsneden na 30 dagen zonder gebruik verdwijnen. De termijnen komen uit de configuratie (`bewaren` in de paginaconfiguratie).

### Gewijzigd

- *Bijsnijden in CropTool* staat niet meer in de vergroter: CropTool nam het kader uit de link niet over en toonde de hele afbeelding. In het detectiepaneel staat nu onderaan een uitklapblok **Bijsnijden in CropTool** (standaard ingeklapt, met uitleg en een info-popup), met een knop die het hele bestand in CropTool opent. Met het logo van CropTool2 (het Codex-icoon *cut*, dat CropTool2 zelf ook gebruikt). Alleen bij afbeeldingen van één pagina.

## [0.17.0] - 2026-11-04

### Toegevoegd

- Staat de muis op een kader in het beeld (of op een rij in de objectenlijst), dan krijgt die rij in de lijst een rand in de kleur van het kader: rood voor geselecteerd, blauw voor gevonden maar niet geselecteerd, en zo verder volgens de kleurenlegenda.

- Vergroter, tabblad *Uitsnede*: link **Bijsnijden in CropTool**, die CropTool opent met het kader van het object al geselecteerd (parameters `title`, `left`, `top`, `width`, `height` uit de README van CropTool). Alleen bij enkele afbeeldingen; bij PDF, DjVu en meerpagina-TIFF niet, omdat het kader daar in pixels van een gerenderde pagina staat.

- *Wat staat hierop?*: de knop *Beschrijf deze afbeelding* staat nu onder *AI-bijsturing*, zodat je eerst bijstuurt en dan vraagt.

## [0.16.0] - 2026-11-04

### Toegevoegd

- AI-suggesties voor deze afbeelding: Muse Spark leest nu ook de tekst in en onder de afbeelding (bijvoorbeeld het rijmpje onder een prent) en neemt die letterlijk over. Die staat onder de samenvatting. Het overzicht heeft versie 3 (veld `tekst`); een bestaand overzicht heeft dat veld niet, *Opnieuw om suggesties vragen* (betaald) haalt het op.
- *Wat staat hierop?*: de tekst die het overzicht in en onder de hele afbeelding las, gaat als context mee naar de beschrijving van elke uitsnede (bijvoorbeeld het rijmpje dat over het plaatje gaat). Muse Spark gebruikt hem om de uitsnede te benoemen en beschrijven, en om tekst in of rond de uitsnede beter te lezen. Een vraag met paginatekst is een andere vraag dan zonder (eigen cache); de beschrijving onthoudt of hij gebruikt is (`paginatekst`).

### Opgelost

- Een object aan- en uitvinken terwijl de muis op de rij in de lijst staat, maakte het masker in het beeld lichter: het object verloor zijn markering "onder de muis" en werd daardoor net als de andere objecten gedimd. De markeringen blijven nu staan, ook als het beeld na het antwoord van de server opnieuw wordt getekend.

## [0.15.0] - 2026-11-04

### Toegevoegd

- Detectiepaneel: naast elke kop (AI-suggesties, Uit Commons, Zoeken, Aanwijzen of tekenen, Bulk-operaties) een info-icoontje dat een popup met uitleg opent: wat het doet, wat het kost en waar je op let.

- Een klein Wikimedia Commons-logo rechts in de kopregel, met een link naar Commons (het logo komt uit Codex en staat in de app zelf; er wordt niets van Wikimedia geladen).

### Gewijzigd

- *Wat staat hierop?*: de uitleg bovenaan heeft een tweede alinea over *AI-bijsturing* (een aanwijzing of meer ruimte rond de uitsnede): je krijgt er een beter resultaat mee, en je kunt het ook meteen instellen, nog voor de eerste vraag.

## [0.14.1] - 2026-11-04

### Gewijzigd

- De bovenkant van de pagina is compacter: het invoerveld en het geopende bestand staan naast elkaar (op een smal scherm onder elkaar), met een kleinere miniatuur. Licentie, rechten en de gegevens van het bestand staan op één regel en *Metadata* is een kleine uitklapregel. Een lege meldingenlijst neemt geen ruimte meer in.

## [0.14.0] - 2026-11-04

### Toegevoegd

- Maskers zijn duidelijker zichtbaar (minder doorzichtig).
- Boven het beeld een uitklapblok *Kleurenlegenda* (standaard ingeklapt, alleen als *Kaders* aan staat, en alleen met de kleuren die op de pagina voorkomen): geselecteerd, gevonden maar niet geselecteerd, nieuw (uit de laatste zoekactie), regio die al op Commons staat, met de hand getekende rechthoek, uitgesloten, en dikker voor gekozen of onder de muis. De tooltip van een nieuw object zegt "nieuw".
- In de balk boven het beeld drie vinkjes, zoals in de Delpher Uitsnijder: **Maskers** (de vorm van elk object), **Kaders** (de rechthoeken; verborgen blijven ze aanklikbaar) en **Namen**. De keuze wordt in deze browser onthouden. **Namen** zet de naam van elk object boven zijn kader (de score staat in de tooltip), in de kleur van dat kader. Regio's van Commons hebben hun naam altijd.

### Gewijzigd

- Detectiepaneel: *AI-suggesties voor deze afbeelding* staat nu bovenaan, als eerste optie (boven *Uit Commons* en *Zoeken*); *Zoeken* is standaard ingeklapt. *Aanwijzen* en *Rechthoek tekenen* zijn samengevoegd tot één uitklapblok *Aanwijzen of tekenen* (standaard ingeklapt), met beide schakelaars onder elkaar.

## [0.13.2] - 2026-11-04

### Gewijzigd

- Alle uitklapblokken in de app (Codex *Accordion*: het detectiepaneel, de vergroter, de proefweergave, *Laatst bezocht*, …) klappen nu vloeiend open en dicht, eerst versnellend en dan afremmend (0,35 seconde), in plaats van in één keer; niet bij 'minder beweging' in het systeem (`frontend/accordion-motion.js`).
- *Wat staat hierop?*: het voorbeeld van wat de AI ziet vliegt nu boven alles uit naar *AI-bijsturing* en terug, tegelijk met het uit- en inklappen, zodat het onderweg niet wordt afgesneden.

## [0.13.1] - 2026-11-04

### Gewijzigd

- *Wat staat hierop?*: zodra *AI-bijsturing* openklapt, glijdt het voorbeeld van wat de AI ziet vloeiend mee naar dat blok (0,6 seconde, eerst versnellend en dan afremmend, niet bij 'minder beweging' in het systeem), naast de aanwijzing en de schuifregelaar; dichtklappen zet het weer bovenaan.

## [0.13.0] - 2026-11-04

### Gewijzigd

- *Wat staat hierop?* opnieuw ingedeeld, met één vaste volgorde voor de eerste en elke volgende vraag:
  1. rechts bovenaan de uitsnede zoals de AI hem ziet (rood kader, met de gekozen ruimte; ook vóór de eerste vraag); links het antwoord (of vooraf een korte uitleg wat je krijgt, met het bijschrift dat meegaat), met de acties voor dat antwoord op één regel: *Tekst aanpassen*, *Terug naar de AI-tekst*, *Ongedaan maken*, en rechts *Beschrijving wissen*;
  2. één knop om de AI te vragen, met de kosten: de eerste keer de hoofdknop *Beschrijf deze afbeelding*, daarna *Beschrijf deze afbeelding opnieuw*; ernaast staat welke bijsturing meegaat (bijv. "met ruimte 0% · aanwijzing …");
  3. ingeklapt: *AI-bijsturing* (aanwijzing, ruimte, wat de AI ziet; de kop toont de huidige keuze), *Eerdere beschrijvingen*, en *Model, kosten en kwaliteit*. Daartussen de suggesties voor *beeldt af*.

## [0.12.0] - 2026-11-04

### Toegevoegd

- *Wat staat hierop?*: blok **Eerdere beschrijvingen**: elke beschrijving die vervangen werd (door een nieuwe vraag, terugzetten of wissen) blijft bewaard, met tijd, model, aanwijzing en ruimte; ook antwoorden die nog in de cache staan komen erin, zodat varianten van vóór deze versie terug te halen zijn. *Deze gebruiken* zet er een terug (gratis); de huidige gaat dan de lijst in. API: `GET …/beschrijving/geschiedenis` en `POST …/beschrijving/terugzetten`.
- *Wat staat hierop?*: de aanwijzing en de ruimte rond de uitsnede staan samen in een eigen blok **AI-bijsturing**, met de voorbeeldweergave van wat de AI ziet en de knoppen om (opnieuw) te beschrijven (de losse miniatuur van de uitsnede naast de beschrijving is weg); de aanwijzing werkt nu ook bij de eerste vraag.
- *Wat staat hierop?*: *Tekst rond het beeld* en *Tekst in het beeld* zijn nu ook met de hand aan te passen (*Tekst aanpassen*) en met een prullenbakje te verwijderen, met *Ongedaan maken* en *Terug naar de AI-tekst*, net als onderwerp en beschrijving.
- *Wat staat hierop?*: rechts staat nu **wat de AI ziet**: de uitsnede (rood kader) met de ruimte eromheen die naar het model gaat, en een schuifregelaar *Ruimte rond de uitsnede* van 0 tot 100% (standaard 25%). Minder ruimte houdt andere dingen buiten beeld (zoals een tweede kind), meer ruimte geeft context (zoals tekst rond het beeld). Geldt voor de volgende vraag; de gekozen ruimte wordt bewaard bij de beschrijving. API: `marge` in de POST, en `GET …/beschrijving/invoer.jpg?marge=` (gratis).
- *Wat staat hierop?*: een veld *Aanwijzing voor de AI (optioneel)* bij *Beschrijf deze afbeelding opnieuw*, bijvoorbeeld "alleen de jongen". De aanwijzing gaat als aparte opdracht mee in de vraag aan het model (niet als bijschrift, niet naar Commons), wordt bewaard bij de beschrijving en staat in *Model, kosten en kwaliteit*. Een andere aanwijzing is een andere vraag, dus geen antwoord uit de cache. API: `aanwijzing` in de POST.

### Gewijzigd

- *Wat staat hierop?*: de knop *Opnieuw vragen* heet nu *Beschrijf deze afbeelding opnieuw* / *Describe this image again*.

## [0.11.1] - 2026-11-04

### Gewijzigd

- *Opnieuw vragen* bij de AI-suggesties heet nu *Opnieuw om suggesties vragen* / *Ask for suggestions again*. Bij één object in de prullenbak staat er "1 staat in de prullenbak" (was "1 are").

## [0.11.0] - 2026-11-04

### Toegevoegd

- *AI-suggesties voor deze afbeelding*: elke zoekterm toont hoeveel objecten ermee op de afbeelding staan, en een regel eronder telt het op ("12 objecten gevonden met 6 van de 11 zoektermen"), met hoeveel er in de prullenbak staan. De tooltip van een zoekterm noemt verwacht, gevonden en in de prullenbak. De pagina-API geeft daarvoor `prullenbak_termen`.
- Objectenlijst: naast *Alle* en *Geen* nu ook *Omkeren* (selecteert wat niet geselecteerd was, en andersom).

### Gewijzigd

- *Prullenbak legen*: de knop in de bevestiging heet nu *Definitief verwijderen* / *Delete permanently*; bij één object staat er geen "1 objecten" meer.
- De bron *met de hand getekend* heet nu *met de hand getekende rechthoek* / *hand-drawn rectangle* (facet, objectenlijst, vergroter).
- Pagina *Objecten*: de facetten (bron, bestand, alleen opgeslagen) staan in een kolom links, onder elkaar; de knop *Naar de prullenbak* onder elk object is een klein prullenbakje.

### Verwijderd

- Het blok *Snel zoeken* (vaste groepen zoals wapens, portretten, schepen) is weg uit het detectiepaneel: op Commons staan duizenden soorten objecten, dus een vaste lijst klopt voor veel afbeeldingen niet. De *AI-suggesties voor deze afbeelding* (nu standaard open) doen dit per afbeelding. De API-modus `categorie` en *Alles detecteren* blijven bestaan.

### Opgelost

- De tooltip in het beeld toont de AI-beschrijving nu in de taal van de interface (was altijd Nederlands).

## [0.10.0] - 2026-11-04

### Toegevoegd

- De objectenlijst staat op alfabet (bij gelijke naam van boven naar beneden). Namen die vaker voorkomen krijgen in de lijst een nummer (*house 1*, *house 2*); dat nummer staat alleen in de lijst, niet in de vergroter en niet in het Commons-concept.
- *AI-suggesties voor deze afbeelding*: knop **Alle objecten detecteren (n)** zoekt alle voorgestelde termen in één keer met de AI-beelddetectie (één aanroep per term, met de kosten op de knop en een bevestiging vooraf). Dat is nu de hoofdknop; *Opnieuw vragen* staat ernaast.
- Pagina *Objecten*: elk object heeft een knop *Naar de prullenbak*; een nieuw facet *Bestand*; en een knop die alles wat de filters tonen in één keer naar de prullenbak verplaatst (*Getoonde objecten naar de prullenbak (n)*, met bevestiging). Daarna een melding met *Ongedaan maken*.
- De melding *Naar de prullenbak verplaatst* toont welke uitsnede het was: een miniatuur, de naam en de beschrijving (of het bijschrift).

### Opgelost

- *Opnieuw vragen* bij de AI-suggesties stelde de vraag niet opnieuw: de app kreeg steeds het opgeslagen antwoord terug (gratis, maar zonder nieuwe suggesties). Nu stuurt de knop `opnieuw: true` en vraagt hij het model echt opnieuw, na de bevestiging van de kosten. De uitleg eronder zegt dat dat weer geld kost en dat het antwoord op het vorige kan lijken.

## [0.9.1] - 2026-11-04

### Gewijzigd

- README, CLAUDE.md, BACKLOG.md, het functioneel ontwerp (v0.5), `docs/api.md` en `docs/privacy.md` bijgewerkt naar de stand van 0.9.0: bewerkbare AI-teksten, AI-merkjes, de modelkeuze als code, de proefweergave zoals op Commons, de extra SDC en de regio op het origineel als voorbeeld.

## [0.9.0] - 2026-11-04

### Gewijzigd

- Het AI-merkje bij *AI-suggesties voor deze afbeelding* staat nu achter de samenvatting van het AI-paginaoverzicht, in plaats van in de kop.
- *AI-suggesties voor deze afbeelding*: het AI-paginaoverzicht geeft soort en samenvatting nu ook in het Engels (`paginasoort_en`, `samenvatting_en`), schuin onder het Nederlands, zoals in de vergroter. Een bestaand overzicht heeft alleen Nederlands; *Opnieuw vragen* haalt beide talen op (nieuwe cacheversie).
- *Wat staat hierop?*: ook bij *Soort* staat het AI-merkje, met uitleg dat soort en zekerheid door het taalmodel zijn gekozen en dat de zekerheid geen gemeten score is.

## [0.8.0] - 2026-11-04

### Toegevoegd

- *Wat staat hierop?*: een AI-merkje (robot, "AI") bij onderwerp en beschrijving. Een klik opent een venster dat uitlegt dat een taalmodel de tekst schreef, wat er mis kan gaan en wat je moet controleren; ook of de tekst met de hand is aangepast. Hetzelfde merkje staat bij *AI-suggesties voor deze afbeelding* zodra er een AI-paginaoverzicht is, en bij *Bron: AI-beelddetectie* op het tabblad *Uitsnede* (met uitleg over de detectie: vorm, label, de score van dit object, wat je controleert).

### Gewijzigd

- *Wat staat hierop?*: soort en zekerheid (bijv. *tekening*, *hoog*) staan nu in de taal van de interface (*drawing*, *high*). De waarschuwing zegt nu wat je moet controleren: het onderwerp en de beschrijving.
- *Wat staat hierop?*: het blok *Model en kosten* heet nu *Model, kosten en kwaliteit* en bevat de waarschuwing dat een taalmodel zich kan vergissen (stond onder de beschrijving).

## [0.7.0] - 2026-11-04

### Toegevoegd

- Commons-concept, *Proefweergave*: de wikitekst en de gestructureerde gegevens hebben elk een schakelaar **Weergave / Broncode**.
  - *Weergave* van de wikitekst: zo zet Commons hem op de bestandspagina. Commons maakt de HTML (`action=parse`, alleen lezen, gecachet); de server laat alleen veilige tags staan, zonder afbeeldingen, stijlen of scripts, zodat je browser niets van Wikimedia laadt. Alleen opgevraagd als de proefweergave open is. Nieuw: `GET …/object/{id}/commons/weergave`.
  - De gestructureerde gegevens van de uitsnede hebben nu ook *is een* (P31) *digitale afbeelding*, mediatype (P1163, `image/jpeg` of `image/png` naar het formaat), checksum (P4092, SHA-1), grootte (P3575, byte) en hoogte en breedte (P2048/P2049, pixel) van het bestand zoals het geüpload wordt. *Subject has role* (P2868, bijv. *collection highlight*) bij de collectie gaat niet meer mee: dat gaat over het origineel.
  - Nieuw blok *Regio op het origineel*: voorbeeld van wat het origineel bij het uploaden kan krijgen, per *beeldt af*-item een verklaring met de plaats van de uitsnede (P2677 `pct:…`), zoals de regio's op Commons; regio's die het origineel al heeft worden herkend. Dat is een bewerking van het origineel en komt pas in fase 2.
  - Inklapbare blokken (zoals de instelling bij *Collectie*) staan net als op Commons dicht, met *Uitklappen*/*Inklappen*. Het Wikidata-logo en het potloodje (*Edit this at Wikidata*) staan erbij als eigen icoontjes, met de link naar Wikidata; er wordt niets van Wikimedia geladen.
  - *Weergave* van de gestructureerde gegevens: zoals het tabblad *Gestructureerde gegevens* op Commons, met captions, *beeldt af* bovenaan, en elke eigenschap met zijn waarden en kwalificaties, met labels van Wikidata (`sdc_labels` in het concept).

## [0.6.2] - 2026-11-04

### Gewijzigd

- *Model en kosten*: "Contributor-variant" is een link naar Meta's uitleg van de Contributor-modus.
- Commons-concept: de links onder caption en beschrijving (*Bijschrift overnemen*, *Terug naar de AI-beeldbeschrijving*, …) zitten nu in één klein menu (⋯, *Invullen vanuit…*) naast het veld. *Ongedaan maken* staat er alleen direct na zo'n invulling, zolang je het veld nog niet zelf hebt aangepast.
- *Wat staat hierop?*: de knop *Opnieuw tonen (gratis)* is weg; *Terug naar de AI-tekst* doet dat nu, en een gewiste beschrijving komt bij opnieuw vragen gratis uit de cache.
- *Model en kosten* legt in gewone woorden uit waarom een model is gekozen (vrij van auteursrecht, rechtenlabel, …), in het Nederlands en het Engels, in plaats van "auteursrechtstatus Q19652 en een PD-sjabloon". De API geeft daarvoor `reden_code` en `labels` (plan) en `model_reden_code` en `model_reden_labels` (beschrijving).
- Alle knoppen in de app zijn nu blauw (Codex *progressive*), ook de snelzoek- en suggestieknoppen, zoom, de oog-knop en de infoknop. Alleen verwijderen blijft rood; de hoofdactie is gevuld blauw.

## [0.6.1] - 2026-11-04

### Gewijzigd

- In de regel over de live modus zijn de modelnamen links: SAM naar ai.meta.com/sam3, Muse Spark naar het modeloverzicht op dev.meta.ai.
- De knop *Opnieuw vragen* / *Ask again* bij de AI-suggesties is nu blauw en op normale grootte, zodat hij niet lijkt op de voorgestelde zoektermen.
- De uitleg bij *Aanwijzen* noemt Shift-slepen niet meer; tekenen heeft een eigen blok (*Rechthoek tekenen*).
- Het kopje *Suggesties voor deze pagina* heet nu "AI-suggesties voor deze afbeelding" / "AI suggestions for this image".

## [0.6.0] - 2026-11-04

### Toegevoegd

- Een prullenbakje in het veld *Bijschrift* maakt het leeg en haalt het bijschrift direct van het object; "Ongedaan maken" verschijnt dan in hetzelfde veld en zet het terug.

- "Naar de prullenbak" vraagt eerst bevestiging en zegt waar de prullenbak is (pagina Objecten, tabblad Prullenbak); daarna volgt een melding met "Ongedaan maken" en een link naar de prullenbak. `/objecten?tab=prullenbak` opent de prullenbak direct. In de bevestiging zijn "pagina Objecten" en "Prullenbak" links (in een nieuw tabblad).

- Tabblad *Uitsnede*: **Downloaden** (JPG of PNG als bestand, met de naam uit het Commons-concept) en **Bekijken** (in een nieuw tabblad) zijn nu aparte knoppen; `?download=1` op de uitsnede-URL levert een bijlage.

- Commons-concept: na "Bijschrift overnemen", "Bijschrift toevoegen aan de beschrijving" of "Terug naar de AI-beeldbeschrijving" staat onder dat veld "Ongedaan maken", ook als de AI-beschrijving intussen is gewist.

- Zonder AI-beschrijving heet een object naar zijn bijschrift (in plaats van het label van de AI-beelddetectie, bijv. "person"), en toont *Wat staat hierop?* het bijschrift met de uitleg dat het als hulp meegaat.

- Commons-concept: elk item bij *Beeldt af* toont zijn korte beschrijving van Wikidata (in de taal van de interface, anders de andere); zonder Nederlandse of Engelse beschrijving staat dat erbij.

- *Wat staat hierop?*: **Tekst aanpassen** maakt onderwerp en beschrijving van de AI-beeldbeschrijving met de hand bewerkbaar, in het Nederlands en het Engels. Na opslaan staat er "Ongedaan maken"; een aangepaste beschrijving krijgt het label "Met de hand aangepast" en "Terug naar de AI-tekst". API: `PATCH …/object/{id}/beschrijving` (gratis); de AI-tekst blijft bewaard in `ai_origineel`.

- De Q-nummers bij *Suggesties voor 'beeldt af'* en bij *Beeldt af* in het Commons-concept zijn links naar het Wikidata-item (nieuw tabblad).

- De knop om een beschrijving te vragen heet nu "Beschrijf deze afbeelding" / "Describe this image" (was "Wat staat hierop?", gelijk aan de naam van het tabblad).

- De namen die de app zelf aan objecten geeft (*klik*, *rechthoek*, *regio*) volgen nu de taal van de interface: in het Engels *pointed-out object*, *rectangle*, *region*. Voorheen bleef "rechthoek" ook in de Engelse interface Nederlands.

- In de objectenlijst staat voor elk object een kleine uitsnede (96 px breed); een klik erop opent de vergroter.

- Objectenlijst: een regel krijgt een andere achtergrond als de muis erboven staat, en ook als de muis boven die uitsnede in het beeld staat.

- De randen tussen de drie kolommen van het werkblad zijn versleepbaar (ook met de pijltjestoetsen); dubbelklikken zet de breedte terug. De breedtes worden in deze browser onthouden.

### Opgelost

- Wijzigingen aan objecten die tegelijk binnenkomen (bijvoorbeeld uit twee vensters) overschreven elkaar soms. Lezen, aanpassen en wegschrijven van een objectbestand is nu één vergrendelde stap.

## [0.5.0] - 2026-11-03

### Toegevoegd

- Commons-concept: onder caption en beschrijving (nl en en) staat "Terug naar de AI-beeldbeschrijving" zodra het veld afwijkt van wat "Wat staat hierop?" gaf; één klik zet die tekst terug.
- *Wat staat hierop?* opnieuw ingedeeld: de kosten staan op de knoppen zelf ("Opnieuw vragen · ± US$ 0,0004", "Opnieuw tonen · gratis"), de voorstellen voor *beeldt af* zijn een eigen blok met een kop, en model, reden en de kosten van deze beschrijving staan onderaan in een apart blok.
- *Wat staat hierop?*: knop "Beschrijving wissen" (met bevestiging); het antwoord blijft in de cache, opnieuw vragen is dan gratis.

## [0.4.0] - 2026-11-03

### Toegevoegd

- Selectiemodus *Rechthoek tekenen* in het detectiepaneel: met een gewone sleepbeweging kies je zelf een uitsnede (gratis), die een eigen object wordt dat je kunt opslaan en naar Commons brengen. Shift-slepen blijft werken; *Aanwijzen* en *Rechthoek tekenen* zetten elkaar uit.

### Gewijzigd

- Commons-concept: links het rechtenlabel, de bestandsnaam en het formaat als Codex-schakelaar (JPG | PNG, met uitleg), rechts het voorbeeld van de uitsnede, met ruimte onder de tabbalk. Hetzelfde voorbeeld staat ook bij *Wat staat hierop?*.
- Een info-knopje bij *Bijschrift* legt uit wat het bijschrift doet en waar het terugkomt.
- Het bijschrift doet nu meer: het staat in de objectenlijst en de tooltip, "Wat staat hierop?" krijgt het als context mee (een ander bijschrift is een nieuwe vraag), en in het Commons-concept neem je het met één klik over als caption of voeg je het toe aan de beschrijving.
- Dezelfde termen als in de Delpher Uitsnijder: *AI-beelddetectie* (SAM), *AI-beeldbeschrijving* ("Wat staat hierop?", Muse Spark) en *AI-paginaoverzicht* ("Wat staat op deze pagina?"); bij een beschrijving staat dat een taalmodel zich kan vergissen.
- Het tabblad *Uitsnede* heeft bij objecten met een masker een schakelaar PNG | JPG: de transparante vorm of de gewone rechthoek.

## [0.3.0] - 2026-11-03

### Toegevoegd

- Datum en maker van het origineel ook als de wikitekst ze leeg laat: uit de gestructureerde gegevens van het bestand, of uit het Wikidata-item van het werk (`|wikidata=` in `{{Book}}`, `{{Artwork}}` …; P577 of P571, en P170, P50 of P110). Een decennium wordt `{{other date|decade|…}}`, een onbekende maker `{{Unknown|author}}`. Het concept toont waar elke waarde vandaan komt; de metadata van het bestand noemen het werk.

### Gewijzigd

- De wikitekst van een uitsnede gebruikt de parameternamen van het sjabloon van het origineel (`{{Book}}`: `|Date=`, `|Author=`), neemt bij `{{Book}}` de gegevens van het boek en de Wikidata-koppeling over, en schrijft de maker uit het concept weg (die ontbrak bij `{{Artwork}}`).
- Het Commons-concept slaat elke wijziging vanzelf op (ook een Wikidata-item dat je via het zoekveld toevoegt; dat ging eerder verloren zonder Opslaan). De knop Opslaan is vervallen.
- De tabbalk van de vergroter blijft staan als je scrolt.
- Paginatitels zijn nu schreefloos en vet, net als de rest van de app en de Codex-componenten (eerder serif zoals Vector 2022).

## [0.2.0] - 2026-11-03

### Toegevoegd

- `LOKALE_GEBRUIKER`: tot er OAuth is, telt deze Commons-gebruiker als ingelogd, zodat live-modus (SAM en Muse Spark) lokaal te testen is. Werkt alleen als Flask in debug-modus draait; de naam staat dan in de header.

### Gewijzigd

- Rechtenlabel "In orde" heet nu "Geen rechtenbezwaren" (Engels: "No rights concerns"). Alle rechtenlabels zijn Codex-chips in dezelfde stijl als de licentie, met de uitleg in een tooltip; de licentiechip is neutraal.
- Bevestigingen (kosten, definitief verwijderen, prullenbak legen) zijn een Codex-dialoog in plaats van het venster van de browser, en liggen boven de vergroter. "Opnieuw tonen" komt uit de cache en vraagt geen bevestiging meer.
- De knop "Terug naar het voorstel" in het Commons-concept heet nu "Automatisch concept terugzetten" en vraagt eerst bevestiging, omdat hij alle eigen wijzigingen weggooit, ook gekozen Wikidata-items.
- *Laatst bezocht*: de app onthoudt (per browser) welke bestanden je hebt geopend, met de pagina. Op de lege startpagina staat de lijst; bij een open bestand bovenaan de linkerkolom. Een startpagina zonder parameters opent het bestand dat het laatst open was.
- Wachten op SAM of Muse Spark toont een voortgangsbalk met de verstreken seconden direct onder de knop waarop je klikte.
- Op elke pagina behalve de startpagina staat een link "Terug naar de Commons Cutter", naar het bestand dat het laatst open was.
- De vergroter is te verplaatsen (titelbalk slepen) en groter of kleiner te maken (aan een rand of hoek trekken); de plek wordt onthouden, dubbelklik op de titelbalk zet hem terug in het midden.
- Het Commons-concept toont bovenaan de uitsnede zoals die naar Commons gaat, als JPG of als transparante PNG.
- Wachten op "Wat staat hierop?" toont een voortgangsbalk met de verstreken seconden.
- Het blok *Uit Commons* in het detectiepaneel verschijnt alleen als Commons voor deze pagina regio's of bestandsnotities heeft.

## [0.1.0] - 2026-11-03

Fase 1: lokaal, zonder kosten (BACKLOG 3 t/m 12).

### Toegevoegd

- Skelet overgenomen uit de Delpher Uitsnijder in het package `cutter/`: Flask-app, configuratie uit omgevingsvariabelen (`.env.example`), bestandscache met verlooptijd, `DummyDetector`, `MetaSamDetector` (alleen getest met fixtures, nu ook met boxprompts), maskers, prompts met EN/MIN, verbruikslog met daglimiet per gebruiker, algemene daglimiet en dagbudget.
- Commons-adapter: invoer normaliseren (bestandspagina, `index.php`, `curid`, upload.wikimedia.org en thumbnails, titel met of zonder `File:`/`Bestand:`, M-id), imageinfo, wikitekst, SDC, categorieën, PDF/DjVu/TIFF met pagina's, origineel één keer ophalen en bewaren. Eigen User-Agent, `maxlag=5`, ongeveer één verzoek per seconde, cache.
- Licentie en rechtenlabels uit wikitekst, extmetadata en SDC: merk, persoonlijkheidsrechten, origineel ter discussie (uploaden uit), alleen in de VS vrij, naamsvermelding verplicht, in orde; publiek domein voor de keuze van het Contributor-model.
- Frontend met Vite, Vue 3 en Codex 2.6 via npm; Flask laadt de bestanden van de Vite-devserver of via het manifest uit `static/dist/`. De viewer uit de Delpher Uitsnijder als gewone JS-module, met Shift-slepen voor een rechthoek. Vitest.
- Tweetalige interface (Nederlands en Engels) uit `frontend/i18n/`, gedeeld door Jinja en Vue; taal via `?uselang=`, de sessie of de browser.
- Detectiemodi met de dummydetector: zoekterm, Snel zoeken met twaalf Commons-groepen, Aanwijzen, Alles detecteren, Slim detecteren, Dubbelingen samenvoegen, paginaoverzicht.
- Uit Commons: de regio's uit *beeldt af* (P180 met P2677, `pct:` en pixels) en de bestandsnotities (`{{ImageNote}}`) als losse, gele objecten; nooit samengevoegd; optioneel een masker via een SAM-boxprompt.
- Opslaan in de volledige resolutie van het origineel (JPG kwaliteit 95, en bij een masker een transparante PNG), zip met `LEESMIJ.txt` en de wikitekst per uitsnede, `/objecten` met facetten en prullenbak.
- "Wat staat hierop?" met de context van Commons, antwoorden in het Nederlands en Engels en `wikidata_suggesties`; gratis Wikidata-zoeken voor *beeldt af*. Alleen dummy en fixtures.
- Commons-concept per object (bestandsnaam met het Engelse onderwerp voorop, hooguit 240 bytes; wikitekst met `{{Extracted from}}`, de licentie van het origineel en de volgcategorie; SDC), keuzemenu op `/commons`, controle vooraf (alleen lezen op Commons) en proefweergave. Geen upload.
- REST-API onder `/api/v1` met OpenAPI, `docs/api.md` op `/docs`, `/privacy` (concept), `/changelog`, `/sitemap`, `robots.txt`.
- Tests: Python met opgenomen Commons-antwoorden (`tests/record_commons.py`) en Vitest voor de frontend.
- Functioneel ontwerp (`docs/functioneel-ontwerp.md`), met de besluiten van Olaf van 3 november 2026 en de open vragen.
- README, CLAUDE.md, BACKLOG en deze changelog.

### Gewijzigd

- De app heet nu **Commons Cutter** (`commons-cutter`), in plaats van Commons Uitsnijder. Tool, repo en map krijgen dezelfde Engelse naam.
- FO v0.4: de tweede ronde besluiten van Olaf (3 november 2026) verwerkt.
- Bewaartermijnen op Toolforge vastgelegd (FO 12.1).
- De rol van de Upload Stash beschreven: alleen een controlestap vóór het publiceren (FO 9.1).
- Ontwerp van het beheerpaneel (FO 8.4): beheerders op Wikimedia-account, toegangslijst met aanvragen, limieten, noodknoppen en een logboek.
