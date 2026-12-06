# Inventarisatie: soorten afbeeldingen in de KB-categorie op Commons

Stand 5-12-2026, voor BACKLOG 18k (de soorten van *Wat staat hierop?* aan Wikidata koppelen en uitbreiden). Gemaakt op verzoek van Olaf.

## Wat er onderzocht is

[Category:Media contributed by Koninklijke Bibliotheek](https://commons.wikimedia.org/wiki/Category:Media_contributed_by_Koninklijke_Bibliotheek): 31.869 bestanden, geen subcategorieën. Alleen gelezen, met een eigen User-Agent, `maxlag=5` en ongeveer één verzoek per seconde.

Drie bronnen:

1. **Titels van alle 31.869 bestanden**: trefwoorden geteld, zoals *atlas*, *prent*, *album amicorum* en *band*. Exact, maar alleen voor wat in de titel staat.
2. **Gestructureerde gegevens van een willekeurige steekproef van 3.000 bestanden** (seed 42):
   - *is een* (P31) van het bestand;
   - *digitale weergave van* (P6243): het werk, zoals een handschrift of atlas, met de *is een* van dat werk op Wikidata;
   - *Beeldt af* (P180).
   Een aantal × 10,6 geeft een ruwe schatting voor de hele categorie (≈).
3. **Wikidata**: labels en *is een* van de 2.413 gevonden items.

Kanttekeningen:

- *Is een* op het bestand zelf zegt weinig: bij 2.971 van de 3.000 bestanden is het *digitale afbeelding*, en bij 864 ook *foto*. Dat betekent: een foto van de scan, niet dat het om een foto als soort afbeelding gaat.
- *Beeldt af* gaat vooral over wat erop staat (boom, paard, schip), niet over wat voor afbeelding het is. Die onderwerpen staan daarom apart, in deel B.
- De Commons-categorieën van de bestanden zijn niet meegenomen: Commons gaf na het ophalen een melding dat er te veel verzoeken waren, en ik ben toen gestopt.
- De aantallen uit de verschillende bronnen overlappen; de rangorde is een schatting.

## Deel A: soorten afbeelding (vorm, techniek, genre, onderdeel van een pagina)

Kolom *In de lijst*: of de huidige vaste lijst (`beschrijving.KINDS`, 20 soorten) deze soort dekt.

| # | Soort | Aanwijzing in de data | Wikidata (uit de data) | In de lijst |
|---|---|---|---|---|
| 1 | Bladzijde uit een handschrift | werk is een handschrift: 502 in de steekproef (≈5.300); 14.852 titels met *folio* of r/v | Q87167 | handschrift |
| 2 | Bladzijde uit een verlucht handschrift, met miniatuur | werk is een verlucht handschrift: 439 (≈4.650) | Q48498 | miniatuur |
| 3 | Bladzijde uit een gedrukt boek | werk is een editie of vertaling: 419 (≈4.450) | Q3331189 | nee |
| 4 | Atlasblad | 3.443 titels; werk is een atlas: 293 (≈3.100) | Q162827 | kaart |
| 5 | Bladzijde uit een getijdenboek | 3.337 titels; werk is een getijdenboek: 308 (≈3.270) | Q727715 | nee (handschrift/miniatuur) |
| 6 | Prent | 3.190 titels (*prent*, *print*); werk is een prent: 39 | Q11060274 | deels (gravure) |
| 7 | Natuurhistorische plaat (vissen, planten, insecten, vogels) | 2.932 titels: Visboeck van Coenen 1.262, Flora Batava 1.008, Nederlandsche vogelen 277, Metamorphosis insectorum Surinamensium 225 | — | deels (dier, plant) |
| 8 | Bijdrage in een album amicorum (vriendenboek) | 2.007 titels; werk is een albumbijdrage: 160 (≈1.700) | Q48755281 (album amicorum: Q457843) | nee |
| 9 | Kroniekblad | werk is een kroniek: 166 (≈1.760) | Q185363 | nee |
| 10 | Blad uit een prentenboek of kinderboek | 1.754 titels; werk is een prentenboek: 88 (≈930) | Q254554 | deels (strip) |
| 11 | Centsprent | 1.284 titels (*catchpenny*) | — | nee |
| 12 | Kaart | 1.050 titels (*kaart*, *map*, *carte*) | — | kaart |
| 13 | Tekstblad met handschrift (bastarda, littera cursiva) | *Beeldt af* Bastarda 48 en littera cursiva 46 (≈1.000) | Q32267, Q21008975 | handschrift |
| 14 | Boekband | 824 titels (*band*, marokijn, kalfsleer, segrijn, saffiaan, prijsband) | Q1125338 | nee |
| 15 | Lijntekening | bestand is een lijntekening: 61 (≈650) | Q365552 | tekening |
| 16 | Wapen, wapenboek | 565 titels; *Beeldt af* heraldisch wapen 51 (≈540); wapenboek 25 | Q14659, Q1675712 | wapen |
| 17 | Illustratie of plaat in een boek | 545 titels (*plaat*, *afbeelding*, *illustratie*); bestand is een boekillustratie: 10 | Q998555 | nee |
| 18 | Gedicht, versje | 544 titels | — | nee |
| 19 | Bladzijde uit een psalter | 427 titels; werk is een psalter: 37 | Q956165 | nee |
| 20 | Gezicht op een stad, kasteel of landschap | 345 titels (*gezicht*, *view*); stedenboek 14 | Q2359829 (stedenboek) | deels (gebouw) |
| 21 | Lied, muziek (chansonnier, liederenhandschrift) | 280 titels; chansonnier 16 | Q11690026 | nee |
| 22 | Sprookjesillustratie | werk is een sprookje: 26 (≈275) | Q699 | nee |
| 23 | Randversiering, plantmotieven | *Beeldt af* plantmotieven 23 (≈245); 143 titels (*border*, *rand*) | Q43116871 | ornament |
| 24 | Initiaal | *Beeldt af* hoofdletter 19 (≈200) | Q98912 | initiaal |
| 25 | Bladzijde uit een incunabel | werk is een incunabel: 18 (≈190) | Q216665 | nee |
| 26 | Kalligrafie | 162 titels | — | nee |
| 27 | Titelpagina | 135 titels | — | nee |
| 28 | Kalenderblad | 108 titels | — | nee |
| 29 | Windroos (op kaarten) | *Beeldt af* 10 (≈105) | Q640047 | nee |
| 30 | Inscriptie | 100 titels | — | nee |
| 31 | Dissertatie, theses | 94 titels | — | nee |
| 32 | Plattegrond | 87 titels | Q18965 | deels (kaart) |
| 33 | Tekening | 74 titels | — | tekening |
| 34 | Portret | 34 titels | — | portret |
| 35 | Brief | werk is een brief: 2 | Q133492 | nee |
| 36 | Advertentie, reclame | 17 titels | — | advertentie |
| 37 | Foto (als soort afbeelding) | 8 titels | — | foto |
| 38 | Schilderij | werk is een schilderij: 1 | Q3305213 | schilderij |

Meer verschillende soorten afbeelding laten de gegevens niet zien: het zijn er ongeveer 38. Van de huidige lijst kwamen *logo*, *grafiek*, *strip* (als zodanig), *persoon*, *gebouw*, *dier* en *plant* niet of nauwelijks als soort voor. Voor de KB-collectie ontbreken vooral boekband, albumbijdrage, atlasblad, centsprent, natuurhistorische plaat, titelpagina, kalligrafie, gedicht, lied en inscriptie.

## Deel B: wat erop staat (de meest voorkomende algemene *Beeldt af*-items)

Om tot 100 te komen: de 62 meest voorkomende algemene items onder *Beeldt af* in de steekproef. Werken, personen en de items die al in deel A staan zijn eruit gelaten. Dit zijn onderwerpen, geen soorten afbeelding: ze horen bij *Beeldt af*, niet bij de soort. Tussen haakjes het aantal bestanden in de steekproef.

39 boom (44) · 40 paard (33) · 41 zeilschip (30) · 42 berg (28) · 43 hond (24) · 44 leeuw (24) · 45 kroon (24) · 46 engel (24) · 47 kind (23) · 48 bloem (22) · 49 vogels (21) · 50 vlag (21) · 51 klimmende leeuw (20) · 52 speer (19) · 53 vissen (18) · 54 aureool (18) · 55 putto (18) · 56 fleur-de-lys (17) · 57 hoed (17) · 58 ei (17) · 59 mythisch wezen (16) · 60 zwaard (16) · 61 toren (15) · 62 ruiter (15) · 63 schaap (14) · 64 vogelnest (14) · 65 mantel (14) · 66 stad (13) · 67 fruit (13) · 68 rivier (13) · 69 planten (13) · 70 zeilboot (12) · 71 dubbelkoppige adelaar (12) · 72 kerkgebouw (11) · 73 mijter (11) · 74 roeiboot (11) · 75 landschap (11) · 76 schip (11) · 77 harnas (11) · 78 jongen (11) · 79 man (11) · 80 laars (10) · 81 tuin (10) · 82 vee (10) · 83 kniebroek (10) · 84 vlinders (10) · 85 slang (10) · 86 tafel (9) · 87 mand (9) · 88 kraag (9) · 89 lint (9) · 90 visser (9) · 91 windmolen (9) · 92 overjas (9) · 93 geestelijke (9) · 94 passer (9) · 95 schoengesp (9) · 96 draak (8) · 97 bos (8) · 98 vrouw (8) · 99 geweer (8) · 100 ezel (8)

## Wat dit betekent voor 18k

- De lijst van soorten zou voor deze collectie vooral **vorm en drager** moeten noemen: bladzijde uit een handschrift of gedrukt boek, atlasblad, prent, boekband, albumbijdrage, titelpagina, enzovoort. Daarnaast de **onderdelen van een pagina**: initiaal, miniatuur, randversiering, wapen, windroos.
- De onderwerpen (deel B, en persoon, dier, plant en gebouw uit de huidige lijst) passen beter bij *Beeldt af*.
- Veel soorten hebben al een Wikidata-item dat de KB zelf gebruikt (kolom *Wikidata*). Die kunnen het begin zijn van de koppeling; de rest moet nog worden opgezocht.
- Ongeveer 40 soorten is ook de grens die in 18k staat voor een lijst waaruit de AI betrouwbaar kiest.
