# Wat er per versie veranderd is

Deze lijst gaat mee in de bronzip en staat ook bij de uitgave op GitHub. Het bewijs achter elke regel
staat in `KNELPUNTEN.md`; de verslagen van de rondes staan in `STATUS.md`.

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
