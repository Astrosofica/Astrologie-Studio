#!/usr/bin/env python3
"""Waar komt de verschuiving van de Maan en de Dagpars vandaan, en hoe vaak gebeurt dat?

Aanleiding: het knelpunt in `KNELPUNTEN.md` (Madonna: Maan 14° en Dagpars 16° naast hun graad).
De meting hier toetst twee vermoedens aan de hand van de code zoals hij is:

  1. **De naad.** `plaats_lichamen` legt de labels als een open rij vanaf de Ascendant en zet de
     sluitende afstand op 0 (`nodig.append(0.0)`). `_spreid` gebruikt dat laatste getal nergens, dus
     de twee uiterste labels (net vóór en net ná de Ascendant) worden nooit uit elkaar gehouden.
  2. **De reparatielus.** Botst er daarna nog iets, dan verruimt de lus `nodig[min(i, j)]`. Voor een
     paar dat over de naad heen botst (eerste en laatste label) is dat gat 0 - het gat aan de
     andere kant van de ring.

Uitvoer: per kaart het aantal ronden, welk gat verruimd werd en hoeveel, en de schade in de tekening.
Daarna dezelfde reeks met de tegenproef: begin de rij bij het ruimste gat in plaats van bij de
Ascendant (dan valt de naad altijd op een plek waar ruimte is) en verruim de lus het gat waar het
paar echt zit.

    /usr/bin/python3 naad-en-volgorde.py [aantal]
"""
from __future__ import annotations

import random
import sys

PROJECT = "/home/hermes/projects/astrologie-studio"
sys.path.insert(0, PROJECT)

from kern import kaart as kern_kaart               # noqa: E402
from teken import wiel                             # noqa: E402

SPEC = wiel.laad_spec()
MATEN = wiel._maten(SPEC)
LICHAAM_HOEK = ("Ascendant", "MC")


def keten(kaart, vanaf_ruimste_gat=False):
    """De rij zoals `plaats_lichamen` hem opbouwt, met de eisen tussen de buren."""
    hoek_van = wiel.maak_mapper(kaart, SPEC)
    lichamen = [p for p in kaart["punten"] if p["naam"] not in LICHAAM_HOEK]
    lichamen.sort(key=lambda p: (p["lengte"] - kaart["ascendant"]["lengte"]) % 360)
    namen = [p["naam"] for p in lichamen]
    basis = [hoek_van(p["lengte"]) for p in lichamen]
    breedtes = [[wiel._breedte(t["tekst"], t["grootte"], SPEC, t["sleutel"], MATEN)
                 for t in wiel._lichaam_tokens(p, SPEC)] for p in lichamen]
    n = len(basis)
    nodig = [wiel._nodig_afstand(breedtes[i], breedtes[i + 1], SPEC) for i in range(n - 1)]
    nodig.append(wiel._nodig_afstand(breedtes[-1], breedtes[0], SPEC))

    start = 0
    if vanaf_ruimste_gat:
        # Het ruimste gat tussen twee buren wordt de naad: daar is niets te verruimen.
        ruimte = [(basis[(i + 1) % n] - basis[i]) % 360 - nodig[i] for i in range(n)]
        start = (ruimte.index(max(ruimte)) + 1) % n
    volgorde = list(range(start, n)) + list(range(0, start))
    return {"namen": [namen[i] for i in volgorde], "basis": [basis[i] for i in volgorde],
            "nodig": [nodig[i] for i in volgorde[:-1]] + [0.0],
            "echt_gat": nodig, "lichamen": [lichamen[i] for i in volgorde]}


def schade(k, hoeken):
    """Verschuiving per label, of de volgorde klopt, en welke paren nog raken."""
    basis = k["basis"]
    verschuiving = [(h - b + 180) % 360 - 180 for h, b in zip(hoeken, basis)]
    # De volgorde klopt als één ronde langs de ring de labels in dezelfde orde tegenkomt. Tel je de
    # stappen op en kom je op 360 uit, dan is het één ronde; kom je op 720 uit, dan is er een label
    # over een buurman heen geschoven en gaat de reeks twee keer rond.
    stappen = [((hoeken[(i + 1) % len(hoeken)] - hoeken[i]) % 360) for i in range(len(hoeken))]
    orde_goed = abs(sum(stappen) - 360.0) < 1e-6
    raak = wiel._botsende_paren(k["lichamen"], hoeken, SPEC, MATEN)
    return {"verschuiving": dict(zip(k["namen"], verschuiving)), "max": max(abs(v) for v in verschuiving),
            "orde_goed": orde_goed, "botsingen": sorted(raak), "rondes": sum(stappen) / 360.0}


def met_lus(k, verruim_goed=False, max_ronden=60):
    """De spreiding plus de reparatielus, met een boekhouding van wat er verruimd wordt."""
    nodig = list(k["nodig"])
    hoeken = wiel._spreid(k["basis"], nodig)
    ronden, verruimd = 0, {}
    n = len(k["namen"])
    while ronden < max_ronden:
        raak = wiel._botsende_paren(k["lichamen"], hoeken, SPEC, MATEN)
        if not raak:
            break
        for a, b in raak:
            i, j = k["namen"].index(a), k["namen"].index(b)
            if verruim_goed:
                gat = min(i, j) if abs(i - j) == 1 else n - 1     # de naad
            else:
                gat = min(i, j)                                    # zoals de code het doet
            nodig[gat] += 0.6
            verruimd[gat] = verruimd.get(gat, 0) + 0.6
        hoeken = wiel._spreid(k["basis"], nodig)
        ronden += 1
    return hoeken, ronden, verruimd


def nu(kaart):
    """De echte code van dit moment: `plaats_lichamen` zoals hij in `teken/wiel.py` staat."""
    hoek_van = wiel.maak_mapper(kaart, SPEC)
    uit, _verschoven = wiel.plaats_lichamen(kaart, SPEC, hoek_van, MATEN)
    hoeken = [h for _, h, _ in uit]
    lichamen = [p for p, _, _ in uit]
    basis = [hoek_van(p["lengte"]) for p in lichamen]
    stappen = [((hoeken[(i + 1) % len(hoeken)] - hoeken[i]) % 360) for i in range(len(hoeken))]
    raak = wiel._botsende_paren(lichamen, hoeken, SPEC, MATEN)
    return {"verschuiving": {p["naam"]: s for p, _, s in uit},
            "max": max(abs(s) for _, _, s in uit),
            "orde_goed": abs(sum(stappen) - 360.0) < 1e-6,
            "botsingen": sorted(raak)}


def kaart_van(naam, jaar, maand, dag, uur, minuut, tz, lat, lon, lmt=False):
    return kern_kaart.maak_kaart(naam, jaar, maand, dag, uur, minuut, 0, tz, lat, lon,
                                 huizenstelsel="K", tijdcorrectie="lmt" if lmt else None)


BEKEND = [
    ("Mata Hari", dict(jaar=1876, maand=8, dag=7, uur=13, minuut=0, tz="UTC", lat=53.2,
                       lon=5.7667, lmt=True)),
    ("Madonna", dict(jaar=1958, maand=8, dag=16, uur=7, minuut=5, tz="Etc/GMT+5", lat=43.6139,
                     lon=-83.8889)),
    ("Jan", dict(jaar=1963, maand=7, dag=19, uur=16, minuut=51, tz="Europe/Amsterdam",
                 lat=51.6736, lon=4.2811)),
]

# De drie standen die dit script naast elkaar zet: de oude lus die `nodig[min(i, j)]` verruimde (gemeten
# met de huidige spreiding, dus na de ingreep van 16 nov 2026 zijn de getallen niet meer die van de oude
# code - die staan in `KNELPUNTEN.md`), de tegenproef waarmee de oorzaak is aangewezen, en de code zoals
# hij er nu staat. `goed is None` betekent: gebruik `plaats_lichamen` zelf.
MODI = (
    ("oude lus die het verkeerde gat verruimt", False, False),
    ("tegenproef: rij vanaf het ruimste gat", True, True),
    ("de echte code nu (teken/wiel.py)", None, None),
)


def toon_kaart(naam, **kw):
    kaart = kaart_van(naam, **kw)
    print(f"\n=== {naam} ===")
    for etiket, vanaf_ruimste, goed in MODI:
        k = keten(kaart, vanaf_ruimste_gat=bool(vanaf_ruimste))
        naad_echt = (k["basis"][0] - k["basis"][-1]) % 360
        if goed is None:
            s = nu(kaart)
            print(f"  {etiket}")
            print(f"    grootste verschuiving {s['max']:5.2f}°   "
                  f"volgorde {'goed' if s['orde_goed'] else 'GEBROKEN'}   "
                  f"botsingen {len(s['botsingen'])}")
        else:
            hoeken, ronden, verruimd = met_lus(k, verruim_goed=goed)
            s = schade(k, hoeken)
            gaten = ", ".join(f"{k['namen'][i]}->{k['namen'][i+1]} +{v:.1f}°"
                              for i, v in sorted(verruimd.items()))
            print(f"  {etiket}")
            print(f"    echte afstand over de naad {naad_echt:5.2f}°   ronden {ronden:2d}   "
                  f"verruimd: {gaten or 'niets'}")
            print(f"    grootste verschuiving {s['max']:5.2f}°   "
                  f"volgorde {'goed' if s['orde_goed'] else 'GEBROKEN'}   "
                  f"botsingen {len(s['botsingen'])}")
        for n_, v in s["verschuiving"].items():
            if abs(v) > 3.0:
                print(f"      {n_:>12} {v:+7.2f}°")


def main():
    for naam, kw in BEKEND:
        toon_kaart(naam, **kw)
    aantal = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    random.seed(20261116)
    kaarten = []
    while len(kaarten) < aantal:
        try:
            kaarten.append(kaart_van("r", random.randint(1900, 2000), random.randint(1, 12),
                                     random.randint(1, 28), random.randint(0, 23),
                                     random.randint(0, 59), "UTC",
                                     random.uniform(-60, 60), random.uniform(-180, 180)))
        except Exception:
            continue

    print(f"\n=== {aantal} willekeurige kaarten (1900-2000, Koch) ===")
    fout = 0
    for etiket, vanaf_ruimste, goed in MODI:
        telling = {"orde": 0, "botsing": 0, "vijf": 0, "tien": 0, "gat0": 0, "ronden": 0}
        for kaart in kaarten:
            if goed is None:
                s, ronden, verruimd = nu(kaart), 0, {}
            else:
                k = keten(kaart, vanaf_ruimste_gat=bool(vanaf_ruimste))
                hoeken, ronden, verruimd = met_lus(k, verruim_goed=goed)
                s = schade(k, hoeken)
            if not s["orde_goed"]:
                telling["orde"] += 1
            if s["botsingen"]:
                telling["botsing"] += 1
            if s["max"] > 5:
                telling["vijf"] += 1
            if s["max"] > 10:
                telling["tien"] += 1
            if 0 in verruimd:
                telling["gat0"] += 1
            telling["ronden"] += ronden
        n = len(kaarten)
        print(f"  {etiket}:")
        print(f"    volgorde gebroken {telling['orde']:3}  botsing over {telling['botsing']:3}  "
              f"verschuiving >5° {telling['vijf']:3}  >10° {telling['tien']:3}  "
              f"gat 0 verruimd {telling['gat0']:3}  (van {n})")
        print(f"    ronden gemiddeld {telling['ronden'] / n:.1f}")
        if goed is None:
            fout = telling["orde"] + telling["botsing"]

    # Als poort: een kaart met een gebroken volgorde of een botsing is een fout, hoe hij er ook uitziet.
    print(f"\nklaar: {'geen enkele kaart met een gebroken volgorde of een botsing' if not fout else str(fout) + ' kaarten fout'}")
    sys.exit(1 if fout else 0)


if __name__ == "__main__":
    main()
