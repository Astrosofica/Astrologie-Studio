#!/usr/bin/env python3
"""Is er een formule voor wanneer de labels van een kaart niet meer passen?

> **Nagemeten op 16-11-2026, dezelfde dag.** De formule hieronder is rekenkundig goed, maar de toets die
> eruit volgt — "past de groep?" — is **niet** de oorzaak van het knelpunt gebleken: alle labels samen
> vroegen bij Madonna maar 81,5° van de 360°, en het ging mis door de onbewaakte sluiting van de rij plus
> een reparatielus die het verkeerde gat verruimde. Zie `KNELPUNTEN.md`. Dit script blijft staan als
> **meting** (hoe krap is het gemiddeld), niet als poort; de poort is `controle/naad-en-volgorde.py`.

Aanleiding: het knelpunt in `KNELPUNTEN.md` — bij Madonna schuiven de Maan en de Dagpars 14° en 16°
op, over een huisgrens en buiten de volgorde. De vraag van Jan (16-11-2026): "kijk of je er een
formule voor kunt vinden."

De formule volgt uit wat de tekenaar zelf al meet. Een lichaamslabel is een **keten** van stukjes die
op vaste stralen staan (glyph, graad, teken, minuut — `stralen.lichaam_keten`). Twee buren mogen elkaar
op **geen enkele** van die stralen raken, dus de kleinste hoekafstand tussen twee labels is

    nodig(i, i+1) = max over de ringen k van  ( b_i[k]/2 + b_{i+1}[k]/2 + marge ) / r_k

met b de gemeten breedtes en r_k de straal van ring k. Dat is exact `_nodig_afstand()` uit
`teken/wiel.py`; hier wordt niets nagerekend dat het project niet al doet.

Een **groep** is een reeks opeenvolgende labels waarvan de echte onderlinge afstanden kleiner zijn dan
`nodig`. Zo'n groep past alleen als

    (L)  de boog die de groep beslaat  >=  de som van de nodig-waarden in die groep

En over de hele ring geldt dezelfde eis één keer:

    (G)  de som van alle nodig-waarden  <=  360°

Wordt (L) overtreden, dan moet er geschoven worden en dan gaat het mis zoals bij Madonna: de buitenste
labels van de groep zoeken ruimte die er niet is. Wordt (G) overtreden, dan past het helemaal niet meer
en is er geen enkele verdeling die klopt.

Uitvoer: de formule toegepast op een groot aantal kaarten, met de frequentie erbij, plus wat een
kortere keten (minder stukjes per label) oplevert.

    /usr/bin/python3 formule-labeldichtheid.py [aantal]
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


def groepen(kaart):
    """Verdeel de labels in groepen die elkaar raken, met de eis en de boog erbij."""
    hoek_van = wiel.maak_mapper(kaart, SPEC)
    lichamen = [p for p in kaart["punten"] if p["naam"] not in ("Ascendant", "MC")]
    lichamen.sort(key=lambda p: (p["lengte"] - kaart["ascendant"]["lengte"]) % 360)

    def breedtes(keten_len):
        return [[wiel._breedte(t["tekst"], t["grootte"], SPEC, t["sleutel"], MATEN)
                 for t in wiel._lichaam_tokens(p, SPEC)][:keten_len] for p in lichamen]

    def eisen(keten_len):
        b = breedtes(keten_len)
        return [wiel._nodig_afstand(b[i], b[i + 1], SPEC) for i in range(len(b) - 1)]

    basis = [hoek_van(p["lengte"]) for p in lichamen]
    uit = {}
    for keten_len, label in ((5, "vol"), (2, "kort")):
        nodig = eisen(keten_len)
        gaten = [(basis[i + 1] - basis[i]) % 360 for i in range(len(basis) - 1)]
        groepen_uit, huidig = [], [0]
        for i, gat in enumerate(gaten):
            if gat < nodig[i]:
                huidig.append(i + 1)
            else:
                groepen_uit.append(huidig)
                huidig = [i + 1]
        groepen_uit.append(huidig)
        resultaat = []
        for g in groepen_uit:
            if len(g) < 2:
                continue
            boog = (basis[g[-1]] - basis[g[0]]) % 360
            eis = sum(nodig[i] for i in g[:-1])
            resultaat.append({"namen": [lichamen[i]["naam"] for i in g], "boog": boog, "eis": eis,
                              "tekort": eis - boog})
        uit[label] = {"groepen": resultaat,
                      "totaal_eis": sum(nodig),
                      "schendingen": [r for r in resultaat if r["tekort"] > 0]}
    return uit


def ontleed(kaart):
    return groepen(kaart)


def kaart_van(naam, jaar, maand, dag, uur, minuut, tz, lat, lon, lmt=False):
    return kern_kaart.maak_kaart(naam, jaar, maand, dag, uur, minuut, 0, tz, lat, lon,
                                 huizenstelsel="K", tijdcorrectie="lmt" if lmt else None)


def main():
    aantal = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    bekend = [
        kaart_van("Mata Hari", 1876, 8, 7, 13, 0, "UTC", 53.2, 5.7667, lmt=True),
        kaart_van("Madonna", 1958, 8, 16, 7, 5, "Etc/GMT+5", 43.6139, -83.8889),
        kaart_van("Jan", 1963, 7, 19, 16, 51, "Europe/Amsterdam", 51.6736, 4.2811),
    ]

    print("=== de bekende kaarten ===")
    for k in bekend:
        r = ontleed(k)
        for stand in ("vol", "kort"):
            d = r[stand]
            print(f"{k['meta']['naam']:10} {stand:5} eis over de ring {d['totaal_eis']:6.1f}°  "
                  f"groepen {len(d['groepen']):2}  schendingen {len(d['schendingen'])}"
                  + ("".join(f"\n{'':18}-> {s['namen']} boog {s['boog']:.1f}° eis {s['eis']:.1f}° "
                             f"tekort {s['tekort']:.1f}°" for s in d["schendingen"])))

    print(f"\n=== {aantal} willekeurige kaarten (1900-2000, Koch) ===")
    random.seed(20261116)
    telling = {"vol": 0, "kort": 0}
    globaal = {"vol": 0, "kort": 0}
    tekorten = []
    for _ in range(aantal):
        jaar = random.randint(1900, 2000)
        maand = random.randint(1, 12)
        dag = random.randint(1, 28)
        uur, minuut = random.randint(0, 23), random.randint(0, 59)
        lat = random.uniform(-60, 60)
        lon = random.uniform(-180, 180)
        try:
            k = kaart_van("r", jaar, maand, dag, uur, minuut, "UTC", lat, lon)
        except Exception:
            continue
        r = ontleed(k)
        for stand in ("vol", "kort"):
            if r[stand]["schendingen"]:
                telling[stand] += 1
            if r[stand]["totaal_eis"] > 360:
                globaal[stand] += 1
        if r["vol"]["schendingen"]:
            tekorten.append(max(s["tekort"] for s in r["vol"]["schendingen"]))
    n = aantal
    for stand in ("vol", "kort"):
        print(f"keten {stand:5}: {telling[stand]:3} van {n} kaarten hebben een groep die niet past "
              f"({100 * telling[stand] / n:.1f}%)   |  hele ring te krap: {globaal[stand]} keer")
    if tekorten:
        tekorten.sort()
        print(f"tekort bij de volle keten: mediaan {tekorten[len(tekorten) // 2]:.1f}°, "
              f"kwartielen {tekorten[len(tekorten) // 6]:.1f}° - {tekorten[-len(tekorten) // 6]:.1f}°, "
              f"hoogst {tekorten[-1]:.1f}°")


if __name__ == "__main__":
    main()


def schade(kaart):
    """Wat de tekenaar er uiteindelijk van maakt: verschuiving, volgorde en botsingen."""
    hoek_van = wiel.maak_mapper(kaart, SPEC)
    uit, verschoven = wiel.plaats_lichamen(kaart, SPEC, hoek_van, MATEN)
    hoeken = [h for _, h, _ in uit]
    basis = [hoek_van(p["lengte"]) for p, _, _ in uit]
    verschuiving = [abs((h - b + 180) % 360 - 180) for h, b in zip(hoeken, basis)]
    # volgorde: de labels moeten in dezelfde orde langs de ring staan als de graden
    orde_goed = all(((hoeken[i + 1] - hoeken[i]) % 360) > 0 for i in range(len(hoeken) - 1)) and \
                all(((hoeken[i + 1] - hoeken[i]) % 360) < 180 for i in range(len(hoeken) - 1))
    raak = wiel._botsende_paren([p for p, _, _ in uit], hoeken, SPEC, MATEN)
    return {"max_verschuiving": max(verschuiving) if verschuiving else 0.0,
            "grootste": [p["naam"] for p, _, s in uit if abs(s) == max(verschuiving)][:1],
            "orde_goed": orde_goed, "botsingen": len(raak)}
