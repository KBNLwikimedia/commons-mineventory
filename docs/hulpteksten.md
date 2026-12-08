# Hulpteksten in de app: inventarisatie en voorstel

Stand 8 december 2026 (na 0.60.3), op verzoek van Olaf. **Besluit:** Olaf koos het voorstel hieronder; het is uitgevoerd en staat als regel in CLAUDE.md (*Interface*). De tabel beschrijft de stand vóór de omzetting. De aantallen zijn geteld in `frontend/components/*.vue`. De tekstlengtes komen uit `frontend/i18n/nl.json`, zonder opmaak.

## Wat er nu is

| Vorm | Hoe het eruitziet | Aantal | Lengte |
|---|---|---|---|
| **A. Uitleg in beeld** (`cc-uitleg`) | kleine grijze tekst onder een kop, knop of veld | 93 plekken | 49 kort (< 120 tekens), 38 middel (120–300), 6 lang (300+) |
| **B. Hulptekst onder een veld** (Codex `#help-text`) | grijze regel onder een invoerveld | ongeveer 10, vooral in het Commons-concept en de vensters | kort tot middel |
| **C. (i) met een venster** (`InfoDialog.vue`, `FieldInfo.vue`) | (i)-icoontje achter een kop of label; klik opent een venster | 17 plekken | lang, soms met lijsten |
| **D. Uitklapper *Meer uitleg*** (`cdx-accordion`) | inklapbaar blok met uitleg en links | 1 plek (*Beeldt af* van Commons, `DetectionPanel.vue`) | lang, met lijst en links |
| **E. Tooltip** (`v-tooltip`) | tekst bij aanwijzen met de muis | 61 verschillende teksten | 38 kort (< 80 tekens), 16 middel (80–160), 7 lang (160+) |
| **F. Voorbeeld in een leeg veld** (`placeholder`) | grijs voorbeeld in het veld (*bijv. alleen de jongen*) | 19 velden | kort |
| **G. Vaste grijze melding** (`cdx-message type="notice"`) | grijs kader | 2 | kort |

Waar het (i)-venster nu staat:
- achter de koppen van de vijf secties in het rechterpaneel (*Van Commons*, *AI-suggesties*, *Zoeken*, *Aanwijzen of tekenen*, *Naar Commons*);
- achter de kolomkoppen;
- bij de legenda en de facetten;
- op drie plekken bij *Gegevens op Commons*;
- bij CropTool, de soortenlijst en de bewaartermijnen;
- bij de AI-instellingen *Aanwijzing* en *Denkniveau*, zowel voor een uitsnede als voor de hele afbeelding.

Opvallend:
- **Dezelfde soort uitleg krijgt verschillende vormen.**
  - *Aanwijzing* (C) en *Bijschrift* (A, 425 tekens in beeld) zijn allebei uitleg bij een invoerveld. Toch staat de ene achter een (i) en de andere voluit onder het veld.
  - De uitleg bij *Beeldt af* van Commons zit in een uitklapper (D). De uitleg bij *AI-suggesties* staat in beeld (A) én achter een (i) (C).
- **Zes lange teksten in beeld** (300 tekens of meer):
  - het bijschrift (425);
  - *Object of uitsnede?* op de objectenpagina (463);
  - de prompt bij de uitsnede (485);
  - *Naar Commons* (411);
  - de kaders op het origineel (317);
  - het gebruik van een soort (314).

  Daarnaast staat de uitleg onder *Beschrijving opnieuw laten maken* (screenshot 4) bijna voluit in beeld.
- **Zeven tooltips zijn eigenlijk uitleg**, bijvoorbeeld CropTool (244 tekens) en *Gaten invullen* (235). Een tooltip is op een tablet of telefoon niet te lezen, en Codex raadt af er nodige uitleg in te zetten.
- **`InfoButton.vue` wordt nergens meer gebruikt.**

## Voorstel: één regel, in vijf stappen

Deze regel volgt Codex. Hij kijkt naar de *lengte* en de *rol* van de tekst, niet naar de plek in de app.

1. **Tooltip:** alleen de naam of het effect van een knop of icoontje, in één korte regel (ongeveer 80 tekens). Nooit de enige plek van uitleg die je nodig hebt.
2. **Hulptekst onder een veld:** wat je invult en welke grens er is, in één of twee zinnen (ongeveer 150 tekens). Gebruik Codex `#help-text` waar het veld een Codex-veld is, anders `cc-uitleg`.
3. **Inleiding onder een kop:** wat je hier doet, in één zin (ongeveer 150 tekens).
4. **Alles wat langer is:** een (i) achter de kop of het label, met een venster (`InfoDialog`/`FieldInfo`). Daar mogen lijsten, voorbeelden en links in staan. De korte zin uit stap 2 of 3 blijft in beeld.
5. **Uitklappers:** alleen voor inhoud en instellingen (eerdere versies, AI-bijsturing, de prompt), niet voor uitleg. *Meer uitleg* wordt een (i).

Daarnaast:
- Een melding (`cdx-message`) gaat over de situatie van nu, niet over vaste uitleg. De grijze vaste uitleg blijft zoals in FO 10.4.
- Een voorbeeld in een leeg veld (F) mag, naast de hulptekst.

## Wat er dan verandert (op de screenshots van Olaf)

- **Bijschrift** (screenshot 1): in beeld blijft *Niet verplicht. Wat staat er op de uitsnede, in je eigen woorden?* De rest gaat achter een (i): wat de AI ermee doet, en wanneer het naar Commons gaat.
- **Aanwijzing voor de AI** (screenshot 2): voldoet al.
- ***Meer uitleg* bij *Beeldt af*** (screenshot 3): wordt een (i) achter de kop van het blok, met dezelfde lijst en links.
  - Een link in het venster sluit het venster en springt naar de sectie, met `pointTo`.
- ***Beschrijving opnieuw laten maken*** (screenshot 4): in beeld blijft één zin. De uitleg over de vier lengtes, de schuif en de kosten gaat achter een (i).
  - De opsomming onder *AI-suggesties voor deze afbeelding* past al bij stap 3, op de lengte na: drie korte regels met links naar de onderdelen. Die mag blijven.
- **De andere lange teksten in beeld en de zeven lange tooltips** volgen dezelfde regel: een korte zin of korte tooltip, en de rest achter een (i).
- **`InfoButton.vue`** wordt verwijderd.

## Uitgevoerd

- 25 lange teksten in beeld ingekort tot hooguit 200 tekens; bij elf ervan staat de rest achter een (i) (`FieldInfo.vue`).
- *Meer uitleg* bij *Beeldt af* van Commons is een (i) achter de inleiding van dat blok (`InfoDialog.vue`; een link sluit het venster en springt naar de sectie).
- 15 tooltips ingekort tot hooguit 120 tekens, in beide talen.
- `InfoButton.vue` verwijderd.
- De soortenlijst (`KindsInfo.vue`) is zelf het venster achter een (i); haar teksten vallen buiten de regel.
- Een test in `frontend/frontend.test.js` bewaakt de lengtes: tooltip hooguit 120 tekens, uitleg in beeld hooguit 200, in het Nederlands (tooltips ook in het Engels).
