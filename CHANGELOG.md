# Wat er per versie veranderd is

Deze lijst gaat mee in de bronzip en staat ook bij de uitgave op GitHub. Het bewijs achter elke regel
staat in `KNELPUNTEN.md`; de verslagen van de rondes staan in `STATUS.md`.

## 0.6.3 - 3 december 2026

### De kolom Wanneer van de momentopname liep de tabel uit

Sinds 0.6.2 staat de zone-afkorting achter elk tijdstip in de lijst met de standen van nu. De kolom was
nog even breed als de datum van 13 px ("14-02-2030 06:53" = 101 px plus 16 px celrand), maar met "MET"
erachter vraagt de cel 153 px en met "MEZT" 161; de tabel is gecapt op 740 px, dus de afkorting stak
41 px buiten de rechterrand en de rest van de tabel hield zijn lucht. De kolom staat nu op 180 px (de
langste afkorting die het programma kan maken is "GMT+DST", 176 px) en de vulkolom levert de ruimte: van
740 px is nu 692 px inhoud en 48 px lucht. Nagemeten in de browser met de echte stijlen: de tabel is
740 px en zijn eigen breedte, en geen enkele cel vraagt meer dan zijn kolom — ook niet met "GMT+DST".
De gewone transitlijst heeft hetzelfde verschijnsel niet: die kolommen schalen mee met het venster.

## 0.6.2 - 3 december 2026

Het tijdvak van de transits en de progressies rekent nu met de kloktijd van de horoscoop in plaats van
met UT, er is een zoneveld bij het tijdvak, en de inconjunct staat op 2,0° zoals de les zegt. De standen,
de huizen en de aspecten zelf zijn niet veranderd: bewaarde horoscopen en instellingen blijven werken en
oude afdrukken blijven kloppen, behalve dat er bij een inconjunct tussen 2,0° en 2,5° een regel minder
kan staan.

### 1. Het tijdvak begon en eindigde op middernacht UT, niet op de kloktijd van de horoscoop

De schil las *Van* en *Tot* als middernacht UT, terwijl de lijst eronder de kloktijd van de horoscoop
toont. Veld en lijst gebruikten dus niet dezelfde dagrens. Bij een Utrechtse horoscoop begon
30-11-2026 om 01:00 en viel het eerste uur weg; bij een horoscoop van New York kwamen de laatste uren
van de dag ervóór mee (op Jans laptop: regels van de 29e in een tijdvak dat op de 30e begon); en
*Tot 31-12-2026* betekende 31-12 00:00, zodat de laatste dag vrijwel helemaal wegviel en de twee
doorgangen van 31 december die er hoorden niet in de lijst stonden.

Ingreep: `dag_begin_utc()` in `kern/tijd.py` rekent de rand met `zoneinfo` zelf in plaats van met de
omweg van `local_to_utc` (die de kloktijd als UT opzoekt), en *t/m* neemt de laatste dag mee. Gemeten
over alle 599 zones en alle 365 dagen van 2026 scheelt die omweg op **68 zone-dagen een uur**; op 8
zone-dagen bestaat middernacht niet omdat de klok om 00:00 vooruit springt, en daar begint de dag om
01:00 — de eerstvolgende kloktijd, en dus de juiste grens.

### 2. De datum naast een regel was de UTC-datum, met het label van de zone ernaast

`_datum_in_zone()` in `kern/transits.py` en `kern/progressies.py`: één regel hoorde twee zones te
dragen. Bij een kaart van Auckland stonden twee van de drie regels van 2027 op een andere dag dan de
klok daar zei. De datum én de tijd komen nu uit dezelfde zone als het label; het moment zelf blijft UT
en verschuift niet.

### 3. Een zoneveld bij het tijdvak, en de zone staat erbij

Het tijdvak heeft een eigen tijdzoneveld (de keuzelijst bestond al), met de zone van de horoscoop als
uitgangspunt. In de lijst krijgt elke regel de afkorting van die zone (MET, MEZT, EDT), en boven de
lijst staat de zone met zijn IANA-naam en offset. Op het scherm en op de afdruk stond nergens bij welke
zone de tijden golden.

### 4. De datumvelden van het tijdvak nemen de standaardvorm over

`14031985` in *Van* of *Tot* werd pas bij *Berekenen* gelezen, en een onleesbare datum gaf daar een
melding. Nu doen die velden hetzelfde als het geboortedatumveld: de standaardvorm komt erin zodra je het
veld verlaat, zonder melding zolang de datum te lezen is. Dat geldt ook voor *Van* en *Tot* bij de
progressies.

### 5. Wat je zelf typt wordt niet meer stil overschreven

Met een eigen tijdvak in de velden zette één selectiewijziging die op één lichaam uitkwam de velden
terug naar de standaardperiode van dat lichaam (bij Saturnus 01-01-2026 t/m 31-12-2045), zonder melding.
De lengte- en beginknoppen mogen de velden vullen — dat is hun belofte — maar het tijdvak dat zich
automatisch zet zodra er precies één lichaam aanstaat, schrijft nu alleen nog zolang de velden de vorige
standaard bevatten.

### 6. De afdrukkop van de transits en de progressies

Het tijdvak staat voluit op een eigen regel, met de selectie en de zone eronder; de lijst begint op de
regel van de zone en de regels zijn ongeveer even lang. Bij de progressies komt de bestandsnaam uit de
lijst.

### 7. De inconjunct van 2,5° naar 2,0°, en de orbs staan nu onder de lijst

De tabel in `kern/aspecten.py` had één getal dat de les tegensprak: de inconjunct stond op 2,5° waar
les 20a en 20b 1-2 noemen. Hij staat nu op 2,0. De rest volgt de les of zit binnen zijn marge
(6 voor 0/90/180, 5 voor 120 bij een lesmarge van 4-6, 4 voor 60 bij 3-4, 2 voor 45/135), dus zonder
die ene regel was de lijst niet naast de les te controleren.

Gemeten op 300 kaarten (`controle/orb-meting.py`): 1,37 → 1,09 inconjuncten per kaart, en 23% van de
kaarten raakt er een kwijt. Verder verschuift er niets: de inconjunct is geen hard aspect, dus de
dominantregel en het meest exacte harde aspect merken er niets van. Kaarten uit de 0.6.x-reeks zijn
op dit punt niet meer regel voor regel vergelijkbaar met wat er op papier ligt.

De orbs staan sinds deze ronde ook onder de aspectenlijst, uit de kaart (`orb_tabel`, dezelfde regel
als `weg_punt`): *"Orb is de speling tot de exacte hoek. Per aspect: …"*. De cursist moet de grens
kunnen zien en navertellen; daarom in de noot en niet achter een tooltip.

De half- en anderhalfvierkant blijven op 2,0°. De vraag of 2,5 daar beter is hoort bij de release van
de instelbare tabel (STATUS, 6 nov 2026) en niet bij deze ingreep.

## 0.6.1 - 19 november 2026

Drie reparaties, geen nieuwe functies. De rekenkern is niet aangeraakt; de standen zijn gelijk aan 0.6.0.

### 1. De schil lekte bestandshandles: het rekenen stopte na een paar uur

`swe_set_ephe_path()` opent `sepl` en `semo`, de eerste Chiron-berekening opent `seas`. `swe.close()`
maakt die weer vrij, en dat werd nooit aangeroepen. `ThreadingHTTPServer` geeft elk verzoek een eigen
thread, dus elke berekening opende een tot drie handles die bleven staan: vijftig aanvragen in eigen
threads gaven 150 open handles, honderd in dezelfde thread drie.

Op Windows loopt de streamtabel van de C-runtime vol bij 512 open streams; daarna faalt elke `fopen`.
Swisseph meldt elke mislukte `fopen` als `SwissEph file 'seas_18.se1' not found in PATH`, ook als het
bestand bestaat en leesbaar is - daarom wees de foutmelding de verkeerde kant op. Het aantal handles
stopte daarna ook met groeien, want een mislukte `fopen` houdt niets open: 712 was het plafond, niet een
tussenstand.

Ingreep: `afsluiten()` in `kern/efemeride.py` (`swe.close()` plus de threadvlag terug), aangeroepen in
`Handler.handle_one_request()` in een `finally`, dus voor elke route en elk verzoek.

Nagemeten: 200 aanvragen over HTTP gaven nul open `.se1`-handles en een vlak aantal file descriptors, en
Chiron kwam nog steeds uit de echte efemeriden (0,0000 boogseconde verschil met een rechtstreekse
`calc_ut`). Op de laptop twee uur met de klokstand op NU (elke twintig seconden een berekening): het
aantal handles bleef gelijk op 195 en 150, waar de oude versie van 320 naar 712 liep en daar stopte.

### 2. De labelrij begon bij de Ascendant: tekens naast hun graad

Twee fouten tegelijk. `plaats_lichamen` legde de labels als open rij vanaf de Ascendant en zette de
sluitende afstand op `0.0`, terwijl `_spreid` dat laatste getal nergens gebruikte. En de reparatielus
verruimde daarna `nodig[min(i, j)]`, wat voor een paar over de sluiting het gat aan de andere kant van de
ring is.

Bij Madonna (16-8-1958, Bay City, Koch) stonden Maan en Mercurius 5,89 graden uit elkaar met 6,79 graden
nodig, maar op 354 graden in de rij. De lus pompte het gat Maan-Dagpars in zestig ronden van 6,79 naar
45,19 graden, waardoor de Dagpars 16,03 graden opschoof (huis 2 in) en de Maan 14,02 graden terug (huis
12 in, over Pluto en Mercurius heen).

Ingreep: de rij begint bij het ruimste gat, `_spreid` kent de sluiting, en de lus verruimt het gat waar
het paar echt zit (`_gaten_voor`) en stopt als geen gat helpt. Dezelfde twee regels staan nu ook in
`transitlaag()`, voor de band van de bi-wheel.

Gemeten met `controle/naad-en-volgorde.py` over 300 kaarten: gebroken volgorde 4 naar 0, botsing 2 naar
0, verschuiving boven 10 graden 16 naar 8, verkeerd gat verruimd 13 kaarten naar 0. Madonna: grootste
verschuiving 3,45 graden, Maan en Dagpars op hun graad. `controle/biwheel-ruimte.py` over 400 kaarten:
rakende paren 4 naar 0, kleinste speling -2,73 naar 0,00 graden. Beide scripts zijn nu een poort: ze
sluiten af met code 1 zodra een kaart faalt.

### 3. De PNG van het wiel negeerde de schakelaars

`bewaarWielAlsPng()` nam alleen `svg.outerHTML` mee. De klasse `geen-aspecten` op `#wielvak` en de regel
in `20-wiel.css` reizen niet mee in een losse svg, dus in de afbeelding verborg niets de laag meer. Nu
wordt de svg gekloond en krijgt elke laag die op het scherm verborgen is (`[id^="laag-"]`) in die kloon
een eigen `display:none` - generiek, dus de tekentint en elke volgende laag doen hetzelfde zonder de CSS
na te bouwen.

### Verder

- De bundel pakt zich uit buiten `%TEMP%` (`runtime_tmpdir`), zodat een opruimer de efemeriden niet
  weghaalt.
- De ijk rekent met een marge per punt: 1 boogminuut voor een gelezen stand, 3 voor een opgeteld punt als
  de dagpars, in plaats van 1 voor alles.

## 0.6.0 - 7 november 2026

De tweede uitgave, met de technieken van beide cursusjaren: het fundament van jaar 1, en van jaar 2
Chiron, de dominante aspecten, de solaar, de transits en de progressies. Zie `STATUS.md`.
