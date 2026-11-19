#!/usr/bin/env python3
"""Heeft de transitband van de bi-wheel last van dezelfde open rij als de radixlabels?

Aanleiding: `KNELPUNTEN.md` punt 1. Tot 16 nov 2026 sorteerde `transitlaag()` de standen vanaf de
Ascendant en gaf daarna `nodig.append(0.0)` mee — dezelfde blinde sluiting die bij de radixlabels de
fout veroorzaakte. De vraag van Jan: "onderzoek of het biwheel hier ook echt last van heeft, dat heeft
immers meer ruimte".

De band is ruimer dan de radixketen: één glyph (en bij een retrograde lichaam het ℞-teken) op straal
`transit_teken` (465), waar de radix vijf ringen heeft en de eis door de breedste ring wordt bepaald.
Die ruimte helpt alleen niet tegen een klein **gat**: twee standen die de Ascendant flankeren kunnen
willekeurig dicht bij elkaar staan, hoe smal hun labels ook zijn.

Uitvoer: per kaart de kleinste speling tussen twee buren op de ring (negatief = ze raken of kruisen),
voor de oude opzet en voor de code zoals hij nu is. De tweede kolom loopt door de **echte**
`transitlaag()`: `_spreid` wordt onderschept, zodat gemeten wordt wat de app tekent en niet een
namaaksel ernaast.

    /usr/bin/python3 biwheel-ruimte.py [aantal]
"""
from __future__ import annotations

import math
import random
import sys

PROJECT = "/home/hermes/projects/astrologie-studio"
sys.path.insert(0, PROJECT)

from kern import efemeride as kern_efemeride      # noqa: E402
from kern import kaart as kern_kaart              # noqa: E402
from kern import transits as kern_transits        # noqa: E402
from teken import wiel                            # noqa: E402

SPEC = wiel.laad_spec(biwiel=True)
MATEN = wiel._maten(SPEC)


def blok(standen, kaart, spec=SPEC):
    """De blokken en eisen zoals `transitlaag()` ze opbouwt, in de orde vanaf de Ascendant."""
    R, G, MA = spec["stralen"], spec["letters"], spec["maten"]
    hoek_van = wiel.maak_mapper(kaart, spec)
    asc = kaart["ascendant"]["lengte"]
    volgorde = sorted(standen, key=lambda s: (s["lengte"] - asc) % 360.0)
    basis = [hoek_van(s["lengte"]) for s in volgorde]
    r_glyf, grootte = R["transit_teken"], G["lichaam_glyf"]
    marge = MA["token_marge"]
    marge_in = MA.get("retro_marge", marge)

    rijen = []
    for s in volgorde:
        if s.get("hoek"):
            rij = [{"tekst": "AC" if s["naam"] == "Ascendant" else "MC",
                    "grootte": G.get("transit_hoek", 20), "klasse": "hoek", "sleutel": None}]
        else:
            rij = [{"tekst": wiel._fmt.glyf_planeet(s["naam"]), "grootte": grootte,
                    "klasse": "glyf", "sleutel": wiel._maat_sleutel(s["naam"])}]
            if s.get("retrograde"):
                rij.append({"tekst": chr(wiel._fmt.RETRO_GLYPH),
                            "grootte": G.get("transit_retro", G["retro"]), "klasse": "glyf",
                            "sleutel": None})
        rijen.append(rij)

    def breed(rij):
        return (sum(wiel._breedte(t["tekst"], t["grootte"], spec, t["sleutel"], MATEN) for t in rij)
                + marge_in * (len(rij) - 1))

    breedtes = [breed(r) for r in rijen]
    n = len(rijen)
    nodig = [math.degrees(((breedtes[i] + breedtes[(i + 1) % n]) / 2 + marge) / r_glyf)
             for i in range(n)]
    return {"namen": [s["naam"] for s in volgorde], "basis": basis, "nodig": nodig}


def maat(basis, nodig, hoeken):
    """De boogmaat: speling per paar, of de volgorde klopt, en hoe ver elk label opschoof."""
    n = len(hoeken)
    stappen = [((hoeken[(i + 1) % n] - hoeken[i]) % 360) for i in range(n)]
    speling = [stappen[i] - nodig[i] for i in range(n)]
    verschuiving = [(h - b + 180) % 360 - 180 for h, b in zip(hoeken, basis)]
    i_krap = min(range(n), key=lambda i: speling[i])
    return {"min_speling": speling[i_krap], "krap_paar": (i_krap, (i_krap + 1) % n),
            "orde_goed": abs(sum(stappen) - 360.0) < 1e-6,
            "max_verschuiving": max(abs(v) for v in verschuiving),
            "verschoven": sum(1 for v in verschuiving if abs(v) > SPEC["maten"]["keten_drempel"])}


def voor(standen, kaart):
    """De oude opzet: rij vanaf de Ascendant, sluiting op nul."""
    b = blok(standen, kaart)
    nodig = b["nodig"][:-1] + [0.0]
    hoeken = wiel._spreid(b["basis"], nodig)
    # Voor de sluiting geldt de echte eis: die gaf de oude code niet mee, dus hier toetsen we hem.
    echte_nodig = nodig[:-1] + [b["nodig"][-1]]
    return maat(b["basis"], echte_nodig, hoeken)


def na(standen, kaart):
    """De code zoals hij nu is: `transitlaag()` zelf, met `_spreid` onderschept."""
    gevangen = {}
    echt = wiel._spreid

    def vang(basis, nodig):
        uit = echt(basis, nodig)
        gevangen["basis"], gevangen["nodig"], gevangen["hoeken"] = list(basis), list(nodig), list(uit)
        return uit

    wiel._spreid = vang
    try:
        wiel.transitlaag(kaart, standen, SPEC, MATEN)
    finally:
        wiel._spreid = echt
    return maat(gevangen["basis"], gevangen["nodig"], gevangen["hoeken"])


def kaart_van(jaar, maand, dag, uur, minuut, lat, lon):
    return kern_kaart.maak_kaart("r", jaar, maand, dag, uur, minuut, 0, "UTC", lat, lon,
                                 huizenstelsel="K")


def main():
    aantal = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    random.seed(20261116)

    madonna = kern_kaart.maak_kaart("Madonna", 1958, 8, 16, 7, 5, 0, "Etc/GMT+5", 43.6139, -83.8889,
                                    plaats="Bay City, Michigan", huizenstelsel="K")
    jd_nu = kern_efemeride.julian_day_ut(2026, 11, 16, 19.0)
    st = kern_transits.standen(jd_nu, madonna)
    for etiket, r in (("vóór", voor(st, madonna)), ("ná", na(st, madonna))):
        print(f"Madonna, standen van 16-11-2026, {etiket}: kleinste speling {r['min_speling']:+.2f}°, "
              f"grootste verschuiving {r['max_verschuiving']:.2f}°, "
              f"volgorde {'goed' if r['orde_goed'] else 'GEBROKEN'}")

    oud, nieuw = [], []
    for _ in range(aantal):
        try:
            k = kaart_van(random.randint(1900, 2000), random.randint(1, 12), random.randint(1, 28),
                          random.randint(0, 23), random.randint(0, 59),
                          random.uniform(-60, 60), random.uniform(-180, 180))
            jd = kern_efemeride.julian_day_ut(random.randint(1900, 2100), random.randint(1, 12),
                                              random.randint(1, 28), random.uniform(0, 24))
            standen = kern_transits.standen(jd, k)
        except Exception:
            continue
        oud.append(voor(standen, k))
        nieuw.append(na(standen, k))

    n = len(oud)
    print(f"\n=== {n} kaarten met willekeurige standen (1900-2100) ===")
    for etiket, reeks in (("vóór (rij vanaf de Ascendant, sluiting op 0)", oud),
                          ("ná  (rij vanaf het ruimste gat, sluiting telt mee)", nieuw)):
        raak = sum(1 for r in reeks if r["min_speling"] < -1e-9)
        print(f"  {etiket}:")
        print(f"    paren die raken of kruisen {raak:3}   volgorde gebroken "
              f"{sum(1 for r in reeks if not r['orde_goed']):3}   "
              f"kleinste speling {min(r['min_speling'] for r in reeks):+.2f}°")
        print(f"    grootste verschuiving: gemiddeld "
              f"{sum(r['max_verschuiving'] for r in reeks) / n:.2f}°  "
              f"hoogst {max(r['max_verschuiving'] for r in reeks):.2f}°   "
              f"verschoven glyphs {sum(r['verschoven'] for r in reeks)}")

    fout = sum(1 for r in nieuw if r["min_speling"] < -1e-9 or not r["orde_goed"])
    print(f"\nklaar: {'geen enkele kaart met een botsing of een gebroken volgorde' if not fout else str(fout) + ' kaarten fout'}")
    sys.exit(1 if fout else 0)


if __name__ == "__main__":
    main()
