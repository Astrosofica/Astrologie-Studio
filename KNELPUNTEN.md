# Knelpunten

Hier staan fouten die zijn nagemeten maar nog niet verholpen. Eén kop per knelpunt, met de meting
erbij: een vermoeden hoort er niet in, een getal wel. Is iets opgelost, dan gaat de kop eruit, komt er
een regel onder *Opgelost* met de datum, en staat het verslag in `STATUS.md`.

**Open op dit moment: niets in het tijdvak.** De transits én de progressies hebben sinds 29 november 2026
dezelfde behandeling: een zoneveld met IANA-controle, een grens op plaatselijke middernacht, `t/m`
inclusief, en de datum of tijd van elke regel in die zone. Het verslag met de cijfers staat in
`STATUS.md`.

Twee dingen staan er los van en zijn een eigen ronde: de **geboortetijd als getal** door de keten (het
solaarvenster rondt op hele seconden af; één seconde is in de progressieve kaart 3,39° in de Ascendant),
en `get_offset`, dat de offset opzoekt met de kloktijd als UT — 68 zone-dagen per jaar scheelt dat een
uur in het **label**, niet in het moment, en het raakt ook de horoscoop. Allebei eerst meten, dan pas
aanraken.

De punten hieronder zijn het **verslag van de meting**: ze zijn op **29 november 2026 verholpen**. De
koppen zeggen dus wat er misging, niet wat er nu staat.

### De twee datumvelden van het tijdvak doen niet wat het datumveld van de horoscoop doet

**Meting** (schil op poort 8090, proefhoroscoop 14-03-1985): `14031985` in het geboortedatumveld wordt
na het verlaten van het veld **`14-03-1985`**; `30.11.2026` in *Van* blijft na het verlaten van het veld
**`30.11.2026`**. Er komt geen standaardvorm, geen markering en geen melding; een onleesbare datum wordt
pas bij *Berekenen* gemeld (de schil antwoordt dan "De datum bij Van is niet te lezen (DD-MM-JJJJ).").

**Oorzaak:** het formulier keurt alleen de velden in `KEURVELDEN` (`datum`, `tijd`) via `/api/invoer`.
De velden `tr-van`/`tr-tot` hebben geen luisteraar, en `pr-van`/`pr-tot` in de progressies evenmin.
De lezer in de kern aanvaardt die schrijfwijzen wél, dus de lijst klopt — alleen zie je het pas achteraf.

**Besloten (T68):** dezelfde keuring als het geboortedatumveld — de standaardvorm komt erin zodra je het
veld verlaat, en zolang de datum te lezen is gebeurt dat zonder melding.

### De periodevelden worden stil overschreven door andere bediening

**Meting** (zelfde schil): met `30-11-2026` en `31-12-2026` in de velden en één transitplaneet
aangevinkt, worden de velden bij de eerstvolgende selectiewijziging die op één lichaam uitkomt
**`01-01-2026` / `31-12-2045`** (de standaardperiode van Saturnus, 20 jaar). De lengteknop *1 jaar*
zet ze op **`01-01-2026` / `31-12-2026`**, en met *begin bij: vandaag* op **vandaag / vandaag + 1 jaar**.
Beide zonder melding; de ingetypte datum is weg.

**Dit is de waarschijnlijke verklaring voor "startdatum wordt genegeerd", maar de berekening is het
niet.** Een rechtstreekse berekening met `van=30-11-2026` respecteert de startdatum exact: eerste regel
22-12-2026, eerste groep "december 2026", en de schil meldt `van_jd 2461374.5` = 30-11-2026 00:00 UT.
Een storing in de rekenkern of in de route `/api/transits` is dus niet gevonden.

**Besloten (T68):** wat de gebruiker zelf typt wordt nooit stil overschreven. De lengte- en
begin-knoppen mogen de velden vullen — dat is hun belofte, en ze vullen niet meer dan een invoerveld —
maar het tijdvak dat zich automatisch zet zodra er precies één lichaam aanstaat, schrijft alleen zolang
de velden nog de vorige standaard bevatten.

### De daggrenzen van het tijdvak zijn UT, niet de zone van de horoscoop — en dit was de 29e

**Meting:** `Van 30-11-2026` wordt **30-11-2026 01:00** bij een Utrechtse horoscoop (hetzelfde bij
*Tot*: 31-12-2026 01:00), en **29-11-2026 19:00 EST** bij een horoscoop van New York. Dat laatste zijn
letterlijk de regels van de 29e die Jan op zijn laptop zag. Het eerste uur van de begindag valt weg, en
de laatste dag vrijwel helemaal: over 31-12-2026 vallen in dit voorbeeld twee doorgangen **buiten** het
venster die er met de kloktijd van de horoscoop in horen — Maan halfvierkant Saturnus 03:22 en Maan
oppositie Venus 20:35.

**Oorzaak:** de schil leest de datum als `julian_day_ut(jaar, maand, dag, 0.0)`, dus middernacht UT.
De lijst toont wél de kloktijd van de horoscoop (UT + `offset_sec`), dus veld en lijst gebruiken niet
dezelfde dagrens.

**Besloten (T68):** de daggrens volgt de zone van het tijdvak, en *t/m* neemt de laatste dag mee.

### De zone van de tijd staat nergens bij de lijst, en het tijdvak heeft geen eigen zoneveld

**Meting:** de kolomkop zegt alleen **Tijd**, en op het scherm en op het afgedrukte vel staat nergens
bij welke zone die tijd hoort. De schil rekent per regel wél de offset en het label uit en stuurt ze
mee (Utrecht 01-11-2026: UT 03:17 → 3600 s → **MET**; Utrecht 01-07-2026: UT 04:08 → 7200 s →
**MEZT**; New York: **EDT**). De afkorting per regel kost bij 13 px **+24 tot +36 px** in de
tijdkolom; dezelfde afkorting met offset erbij **+51 px**. Boven de lijst kost de hele regel
"tijden in de zone van New York (EST/EDT)" **238 px**.

**Besloten (T68):** een tijdzoneveld in het formulier (keuzelijst bestaat al), standaard de zone van de
horoscoop en per horoscoop onthouden; de afkorting per regel zonder offset; de zone met IANA-naam en
offset boven de lijst.

### Het rechtermuismenu van de browser zit in het venster (in beraad 2 dec 2026)

**Symptoom (melding van een gebruiker):** rechtsklikken op het wiel en "opslaan als" kiezen levert een
lokale webpagina op in plaats van een tekening. Het wiel is inline SVG (`zetWielBeeld()` zet
`laatste.svg` in `#wielvak`), dus de browser bewaart de pagina - dat is geen fout in de tekening.

**Vastgesteld:** het venster is `msedge.exe --app=<adres>` (`schil/server.py:1970`), dus Chromium zonder
balken **met** het volledige browserrechtermuismenu. Er is in dat venster geen schakelaar voor het menu
of voor de devtools; de enige knop in de pagina is `contextmenu` tegenhouden.

**De prijs van blokkeren:** knippen en kopiëren kan in JavaScript (`execCommand`), plakken niet -
`execCommand("paste")` is geblokkeerd. De enige weg is `navigator.clipboard.readText()`, en die vraagt
één keer toestemming per herkomst (`127.0.0.1:8086`). Ctrl+V blijft altijd werken.

**Twee lagen:** (1) eigen menu in de pagina, met de acties die het programma al heeft, en de browserregels
weg; (2) het venster vervangen door WebView2 (bijvoorbeeld pywebview), waar
`AreDefaultContextMenusEnabled` en `AreDevToolsEnabled` op engine-niveau uit kunnen - dat is een
verbouwing aan de schil, en raakt ook de download van het wiel en de venstertruc in `venster.py`.

**Wat laag 1 niet oplost:** F12 en Ctrl+U blijven werken. Zonder laag 2 is dit dichten dus geen dichte
deur.

**Stand:** in beraad. Weegt een los eindje; eerst kijken of het echt hindert.


---

## Opgelost

### De schil lekte bestandshandles en stopte na een paar uur met rekenen — opgelost 18 nov 2026

Gemeld door Jan op de laptop, 18 nov: elke berekening gaf een 500 met
`swisseph.Error: swisseph.calc_ut: SwissEph file 'seas_18.se1' not found in PATH
'C:\Users\janne\AppData\Local\Temp\_MEI0000619c2\efemeriden\'`, terwijl het programma bleef draaien.

**Het bestand was niet weg.** Op de laptop nagemeten terwijl de fout optrad: de `_MEI`-map bestond,
`efemeriden\seas_18.se1` stond erin, **223004 bytes** — byte voor byte gelijk aan de efemeriden in deze
map — en `[IO.File]::OpenRead(...)` opende het bestand zonder klacht. Storage Sense stond **uit**
(`01 = 0`), dus de opruimer uit het knelpunt van 17 november was het niet. De foutmelding van swisseph
is misleidend: **elke** mislukte `fopen` wordt zo gemeld, ook als het bestand bestaat en leesbaar is.

**Wat er werkelijk misging** (nagemeten op t640, `.se1`-handles via `/proc/self/fd`):

- 50 berekeningen, elk in een eigen thread zoals `ThreadingHTTPServer` ze maakt: **150 open handles**,
  drie per aanvraag, nooit gesloten. Honderd berekeningen in **dezelfde** thread: blijft op 3 staan.
- `set_ephe_path()` opent `sepl` en `semo` meteen en de eerste Chiron-berekening opent `seas`; dat is
  dus één tot drie handles per nieuwe thread. `swe.close()` maakt ze vrij — en werd nooit aangeroepen.
- Een verse thread die het pad **niet** zet rekent op Moshier (SWIEPH-bit uit), dus het pad per thread
  zetten blijft nodig. Dat is precies de opening van het lek.
- Daarmee is ook het "alleen Chiron valt om" verklaard: de twee planeetbestanden passen nog net in de
  tafel, `seas` is de derde `fopen` van de aanvraag en klapt als eerste.

Op Windows loopt de tafel van de C-runtime vol (512 open streams); daarna faalt elke `fopen` en houdt
het op. Op de laptop: proces van 09:32 met **712 handles** om 13:00, terwijl een verse start in de test-VM op
**73** stond — de tafel zat dus vol en het aantal groeide niet meer, omdat een mislukte `fopen` niets
openhoudt. Een tweede run op dezelfde laptop (18:50, de oude 0.6.0) liep op tot **320 → 518 → 593 →
712** en eindigde op **dezelfde 712**: twee runs, hetzelfde plafond. Het groeit dus per aanvraag en
stopt waar de tafel van de C-runtime vol is. **Wanneer het begon is niet meer te meten:** `fouten.log` roteert op grootte en het
zichtbare stuk beslaat ongeveer twaalf minuten.

**De ingreep:** `kern/efemeride.py` heeft `afsluiten()` (`swe.close()` plus de thread-vlag terug), en
`schil/server.py` roept die aan in `Handler.handle_one_request()` — in een `finally`, dus elke route en
elk verzoek, niet alleen `/api/rekenen`. Nagemeten op t640 met de echte schil op een eigen poort: 200
aanvragen over HTTP gaven **0** open `.se1`-handles en een vlak aantal file descriptors, en Chiron kwam
nog steeds uit de echte efemeriden (verschil met een rechtstreekse `calc_ut`: 0,0000 boogseconde,
`meta.efemeride` = "Swiss Ephemeris").

**Ook op Windows nagemeten** (test-VM, de gebouwde `.exe`, 18 nov): 200 aanvragen over HTTP tegen
`/api/rekenen` hielden het aantal handles vlak — 73 bij de start, 74 na tweehonderd berekeningen, geen
enkele fout. Let op: daar is het **startproces** gemeten (het proces dat `Start-Process` teruggeeft); het
werkproces eronder — de eenfile-bundel start er twee — is in de VM niet gevolgd. De metingen op de laptop
hieronder dekken beide processen, dus de conclusie hangt niet op deze ene meting. Het lek zit dus niet in
de rekenkern maar in de schil, en daar is het weg. (Een tweede build van dezelfde bron is 2 kB kleiner; PyInstaller is niet byte-vast. De
bronbestanden zijn hash-gelijk aan `f166561`.)

**De ingreep van 17 november blijft staan** (`runtime_tmpdir` buiten `%TEMP%`): die is niet schadelijk
en beschermt tegen een opruimer die de map wél zou leegmaken. Maar hij was niet de oplossing van dit
knelpunt, en de kop hieronder moet zo gelezen worden: de meting die daar "opgelost" opleverde, keek naar
een ander verschijnsel.

**Bevestigd op de laptop (18 nov, avond):** na het installeren van de nieuwe bundel staan de twee
processen op **195** en **109** handles en stijgen ze niet meer — het patroon van 320 → 518 → 593 → 712
is weg. Het absolute getal ligt hoger dan in de test-VM (73) omdat daar geen browser en geen
vensterbeheer meelopen; wat telt is dat het vlak blijft. Tot die installatie hielp herstarten (een verse
thread-tafel).

De nieuwe bundel nog een keer gevolgd (zelfde laptop, 40 minuten, 19:48): 205 → 203 → 202 → 202 → 202 en
159 → 157 → 157. Het getal schommelt en zakt zelfs een paar handles — dat kan alleen als ze weer
dichtgaan; de oude versie ging tussen twee metingen nooit omlaag (320 → 518 → 593 → 712). Het absolute
aantal verschilt per machine (hier 202/157, in de test-VM 73): de trend is de maat, niet het getal.

**Derde meting, 19 nov (ochtend, dezelfde laptop):** gestart om 08:56 met de klokstand op **NU**. Die
stand vraagt elke twintig seconden een verse berekening aan (`reken(true)` na `/api/nu`), dus ruim
driehonderd in twee uur — dezelfde doorlopende belasting als de run van 18 nov die van 320 naar 712 liep,
en niet een programma dat alleen stilstond. Na 23 minuten, na een uur en na twee uur stond het aantal
handles **gelijk**: werkproces 8504 op 195, startproces 15448 op 150. Nul beweging over twee uur rekenen.

Eén voorbehoud: de pagina moet openstaan, anders tikt de klok niet. Staat het tabblad op de achtergrond,
dan vertraagt de browser de tikken — nog steeds tientallen per uur, maar geen driehonderd. Dat verklaart
hooguit een lagere belasting, niet een bedrieglijk vlakke lijn: bij de oude bundel was elke nieuwe
thread goed voor één tot drie handles, dus ook honderd berekeningen zouden zichtbaar zijn geweest.

### De bundel verloor zijn efemeriden als `%TEMP%` werd opgeruimd — opgelost 17 nov 2026

> **Correctie 18 nov 2026:** dit was niet de oorzaak van de storing op de laptop. De efemeriden stonden
> er nog, keurig leesbaar; de schil lekte bestandshandles en swisseph meldt elke mislukte `fopen` als
> "not found in PATH". Zie het knelpunt hierboven. De ingreep hier (`runtime_tmpdir` buiten `%TEMP%`)
> blijft staan als bescherming, maar verklaart de 500's niet.

Gemeld door Jan, twee keer, alleen op de **laptop**: na verloop van tijd gaf elke berekening een 500 met
`swisseph.Error: swisseph.calc_ut: SwissEph file 'seas_18.se1' not found in PATH
'C:\Users\janne\AppData\Local\Temp\_MEI000027d42\efemeriden\'`, terwijl het programma zelf bleef
draaien. Omdat de klokstand op NU staat, liep het log in stappen van twintig seconden vol.

**Wat de melding zelf weggaf.** In de traceback rekenden de planeten door en viel alleen **regel 144** om —
de Chiron-regel van `posities()`. `sepl` en `semo` waren dus nog leesbaar, `seas` niet.

**Nagemeten op t640** (de echte efemeriden, open bestandshandles via `/proc/self/fd`): swisseph houdt de
drie `.se1`-bestanden open zolang hij ze gebruikt, maar `swe_set_ephe_path()` — dat `initialiseer()` bij
elke nieuwe aanvraag-thread aanroept — **sluit `seas_18.se1` en laat `sepl` en `semo` open**. seas is dus
het enige van de drie dat af en toe niet in gebruik is, en daarmee het enige dat een opruimer kan
wegnemen: precies het bestand uit de foutmelding. Jan kon seas op de desktop niet verwijderen ("in gebruik
door Astrologie Studio") zolang de app het net gebruikte; de opruiming op de laptop trof dus een moment
waarop dat niet zo was. Eén detail bleef openstaan: in een tweede proef, met echte threads, bleef seas ook
na een nieuwe thread open staan — het per-thread-gedrag van pyswisseph is niet helemaal opgehelderd.

**Wélke opruimer het deed is niet gemeten** en hoeft ook niet meer: met de ingreep valt er niets meer weg
te halen. `controle/controle-temp.ps1` staat klaar om het alsnog vast te leggen (tijdstip uit `fouten.log`
naast de laatste run van `SilentCleanup`) en leest alleen.

**De ingreep** (`bouw/astrologie-studio.spec`):
`runtime_tmpdir=r"%LOCALAPPDATA%\Astrologie Studio\runtime"` in plaats van `None`, met de reden erbij in
de kop van de spec. `EXE()` zet die waarde letterlijk in de .exe (geen `abspath`) en de Windows-bootloader
zet omgevingsvariabelen om sinds PyInstaller 4.2; de POSIX-bootloader doet dat niet, wat hier niet uitmaakt.
De module-docstring van de spec is nu een r-string: `\_MEI` gaf anders een `SyntaxWarning` en `\runtime`
een stille carriage return.

**Nagemeten op de desktop van Jan (17 nov 2026):** de bundel meldt bij het starten
`C:\Users\Jan\AppData\Local\Astrologie Studio\runtime\_MEI000021642` en draait op poort 8086. De
uitpakmap staat dus buiten `%TEMP%` en de variabele wordt omgezet.

**Wat er niet is aangeraakt:** de rekenkern, de schil en de uitgave. Het versienummer blijft 0.6.0 tot de
volgende uitgave; afgesproken is 0.6.x voor reparaties en 0.7.0 als milestone (met jaar 3 erbij).

Verslag van de ronde: `STATUS.md`, *De bundel pakt zich uit buiten %TEMP%*.

### De Maan en de Dagpars stonden naast hun graad en de rij raakte de volgorde kwijt — opgelost 16 nov 2026

Gemeld door Jan bij het maken van een voorbeeldtekening voor de cursus (les 2a, "Nog meer
voorbeelden"). De kaart: Madonna, 16 augustus 1958, 7.05 uur, zone 5 west (`Etc/GMT+5`), Bay City,
Michigan, 43,6139 N / 83,8889 W, huizenstelsel Koch.

**De oorzaak was geen ruimtegebrek.** Alle labels samen vragen 81,5° van de 360°. Het ging mis in twee
stappen die beide in de code stonden:

1. `plaats_lichamen` legde de labels als **open rij** vanaf de Ascendant en zette de sluitende afstand
   op nul (`nodig.append(0.0)`), terwijl `_spreid` dat laatste getal nergens gebruikte. Twee buren aan
   weerszijden van de Ascendant — hier Maan en Mercurius, 5,89° uit elkaar en 6,79° nodig — stonden op
   de rij dus 354° uit elkaar en raakten elkaar in het beeld.
2. De reparatielus zag die botsing en verruimde `nodig[min(i, j)]`. Voor een paar over de sluiting is
   dat het gat aan de **andere kant** van de ring: bij Madonna groeide het gat Maan-Dagpars van 6,79°
   naar 45,19° in zestig ronden. De Dagpars schoof daardoor 16,03° op (huis 2 in) en de Maan werd
   14,02° teruggetrokken (huis 12 in, over Pluto en Mercurius heen). De botsing die de lus najaagde was
   er daarna nog: Maan/Pluto en Maan/Zon.

**De ingreep (16 nov 2026, `teken/wiel.py`):** de rij begint bij het **ruimste gat** in plaats van bij
de Ascendant, `_spreid` kent de sluiting nu echt, en de lus verruimt het gat waar het paar zit en stopt
als geen enkel gat helpt (`_gaten_voor`).

**Nagemeten met `controle/naad-en-volgorde.py`** (300 willekeurige kaarten, 1900-2000, Koch):

| | vóór | ná |
|---|---|---|
| volgorde gebroken | 4 van 300 | **0** |
| botsing over in de tekening | 2 | **0** |
| verschuiving > 10° | 16 | **8** |
| verkeerd gat verruimd | 13 kaarten | **0** |

Madonna zelf: 0 botsingen, volgorde goed, grootste verschuiving **3,45°** (was 16,03°); Maan en Dagpars
staan op hun eigen graad in huis 1. Het beste bewijs: het script is nu een **poort** — het sluit af met
code 1 zodra één kaart een gebroken volgorde of een botsing heeft.

Twee dingen die in de eerste beschrijving van dit knelpunt niet klopten, en die hier blijven staan
omdat ze geld kosten als iemand ze opnieuw aanneemt:

- **"Geen leiderlijn en geen tikje"** — die waren er wél: 7 leiderlijnen en 12 tikken in deze kaart. Ze
  zijn alleen zinloos als ze 14° moeten overbruggen. Wie zoekt op een klasse `leiderlijn` vindt niets,
  want de leiderlijn deelt zijn klasse (`lijn`) met de gewone lijnen en is alleen aan zijn dikte (0,8)
  te herkennen.
- **"De groep past niet"** — de lokale krapte-toets die daarvoor was opgesteld (97,3% van de kaarten
  overtreedt hem) meet iets dat er niet toe doet: krappe buren zijn normaal zolang de volgorde klopt.

Verslag van de ronde: `STATUS.md`, *De labelrij begint bij het ruimste gat*.

### `ijk-kaarten.py` viel om op "Noorderknoop" — opgelost 16 nov 2026

`/usr/bin/python3 ijk-kaarten.py` stopte met `KeyError: 'Noorderknoop'` in `pos_van()`, omdat de
verwachtingen in dat script het punt `Noorderknoop` noemen (zo staat het op de afgedrukte bladen) en de
kern het `Noordknoop` noemt. Het kwam niet door de labelwijziging van dezelfde dag: met de
`teken/wiel.py` van vóór die wijziging viel het op precies dezelfde regel om. De ijk op de standen draaide
dus al een tijd niet meer — juist de meting die een verschoven stand had moeten opvangen.

Nu staat er één vertaling (`ANDERE_NAAM = {"Noorderknoop": "Noordknoop"}`) in plaats van overgetypte
namen, en het script loopt door: **Print A 0 punten met een echte afwijking** (grootste 0,94'), Print B
**1 punt**: de Dagpars, 1,28' — dat is geen rekenfout maar een te strenge toets, zie knelpunt 1.

### De transits in de bi-wheel stonden op dezelfde open rij — opgelost 16 nov 2026

**Nagemeten met `controle/biwheel-ruimte.py`** (400 kaarten met willekeurige standen, 1900-2100).
`transitlaag()` sorteerde de standen vanaf de Ascendant en gaf `nodig.append(0.0)` mee. De band is
ruimer dan de radixketen — één glyph per stand op straal 465 vraagt hoogstens 5,3° per paar, samen ± 58°
van de 360° — maar dat helpt niet: het probleem zit niet in de breedte van de labels maar in de
**afstand** tussen twee standen die de Ascendant flankeren, en die kan willekeurig klein zijn.

| | vóór | ná |
|---|---|---|
| paren die raken of kruisen | **4 van 400** (kleinste speling −2,73°) | **0** |
| volgorde gebroken | 0 | 0 |
| grootste verschuiving | gemiddeld 0,83°, hoogst 4,04° | gemiddeld 0,83°, hoogst 4,04° |

**De ingreep:** dezelfde twee regels als in `plaats_lichamen` — de echte sluitingsafstand berekenen (ook
voor het paar laatste-eerste) en de rij bij het ruimste gat laten beginnen. In het slechtste geval
(♂/♃, 1,76° uit elkaar) staan ze nu uit elkaar in plaats van op elkaar, en de prijs is nul: de
verschuiving blijft gelijk, vier glyphs komen net over de drempel van 0,4°.

Eén meting onderweg was misleidend, en dat staat erbij zodat niemand hem opnieuw maakt: met de bestaande
**asdozen** (`tel_botsingen`) lijken 329 van de 400 kaarten een botsing te hebben. Dat is een artefact —
de labels staan schuin op de ring en de dozen niet. Met gedraaide dozen blijven er 3 over. De asdozen
zijn dus geen bruikbare poort voor de band; deze poort toetst de **boogafstand**.

### De PNG-uitvoer van het wiel negeerde de schakelaars — opgelost 16 nov 2026

Gemeld door Jan: de aspecten stonden in het wiel uit, maar in de bewaarde afbeelding (*Beeld → Wiel als
afbeelding opslaan…*) stonden ze er weer. Nagemeten in de app met Madonna: `#laag-aspecten` was op het
scherm `display: none` door de klasse `geen-aspecten` op `#wielvak`, maar de uitvoer nam alleen
`svg.outerHTML` mee — de klasse en de regel uit `20-wiel.css` reizen niet mee in een losse svg, dus daar
verborg niets de laag meer. De afdruk had er geen last van omdat die de svg opnieuw in een eigen
`<div class="wiel geen-aspecten geen-tint">` zet.

**De ingreep** (`schil/static/js/25-wiel.js`, `bewaarWielAlsPng()`): de svg wordt gekloond en elke laag die
op het scherm verborgen is (`[id^="laag-"]` met `display: none` of `visibility: hidden`) krijgt in die
kloon een eigen `display:none` mee. Generiek, dus de tekentint en elke volgende laag doen hetzelfde zonder
de CSS na te bouwen.

**Nagemeten in de app** (poort 8087, Madonna, de echte functie aangeroepen met de download tegengehouden):
met de aspecten uit staat er `<g id="laag-aspecten" ... style="display: none;">` in de uitvoer en toont de
gerasterde PNG geen enkele aspectlijn; met de aspecten aan staat er geen verberging en zitten de **17**
lijnen er weer in. `controle/controle-indeling.py` is 11 van 11.

### De Dagpars in Print B week 1,28' af — en dat was de toets, niet ons cijfer — opgelost 16 nov 2026

Alle punten van Print B zaten binnen de afkapping van één boogminuut, behalve de **Dagpars**: wij
Steenbok 26°11,28', het afgedrukte blad Steenbok 26°10'. Nagemeten:

- **Onze formule klopt.** De dagpars is geen lichaam maar een som: Ascendant + Maan − Zon (bij dag) of
  Ascendant + Zon − Maan (bij nacht). De dagformule geeft 26°11,28' Steenbok, de nachtformule 15°04'
  Boogschutter; het blad zegt Steenbok, dus het dag- of nachtgeval is goed gekozen (Zon in huis 10).
- **Wij rekenen met onafgeronde standen** (`dagpars = (asc + maan - zon) % 360.0`, alle drie recht uit de
  efemeride). Bewijs: uit de drie **afgekapte** getallen van het blad zelf zou 26°11,00' komen; wij komen
  op 26°11,28' — dat verschil van 0,28' is precies het deel dat anders verdwijnt.
- **Het blad laat niet meer zien.** Drie standen die elk op hele minuten zijn afgekapt laten alles tussen
  26°10,00' en 26°13,00' toe. Onze 26°11,28' valt daar middenin; het blad zit met 26°10' op de onderrand.
  En van dat andere programma weten we niet hoe het rekent en afrondt — een net iets andere Ascendant
  door andere coördinaten is al genoeg.

**Daarom (Jan, 16 nov 2026: "we weten immers niet hoe deze andere programma's rekenen en/of afronden …
dus vertrouw jouw eigen cijfers"):** onze standen zijn de waarheid en de afdruk is een tweede mening met
de grofheid van één minuut. In `ijk-kaarten.py` staat nu een marge per punt: 1' voor een gelezen stand
(symmetrisch, want dat programma kan afronden in plaats van afkappen) en **3' voor een opgeteld punt**
zoals de dagpars. Uitkomst: Print A 0 afwijkingen, Print B 0 afwijkingen, met de verschillen er nog
steeds bij vermeld ("binnen de marge (opgeteld punt, 3')", "gelijk (het blad rondt hoger af)"). Een
echte fout valt nog steeds op: pas boven de marge heet het AFWIJKING.
