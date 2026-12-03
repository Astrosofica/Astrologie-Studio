"""Wat doet een andere orb met de aspectenlijst?

Meet op een vaste steekproef kaarten (seed 7, 1930-2025, Nederlandse breedte) wat
de orbs doen: het aantal zichtbare aspecten per kaart bij verschillende
vermenigvuldigingsfactoren, en het effect van de driehoek (120) en de inconjunct
(150) apart.

Draaien met een python waarin swisseph zit, bijvoorbeeld:

    ~/projects/astro-twin/.venv/bin/python3 controle/orb-meting.py

Schrijft niets en wijzigt niets; het leest `kern/aspecten.py` en zet de orbs
alleen in het geheugen om.
"""

import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from kern import aspecten as A          # noqa: E402
from kern import efemeride as eph      # noqa: E402
from kern import kaart as K            # noqa: E402

AANTAL = 300
WEG = set(A.WEG_PUNT)


def kaarten(n=AANTAL, seed=7):
    random.seed(seed)
    return [(random.randint(1930, 2025), random.randint(1, 12), random.randint(1, 28),
             random.randint(0, 23), random.randint(0, 59),
             round(random.uniform(50.8, 53.4), 4), round(random.uniform(3.6, 7.0), 4))
            for _ in range(n)]


def zichtbaar(d, factoren=None):
    """De zichtbare aspecten van een kaart, met de orbs eventueel geschaald."""
    oud = A.ASPECTEN
    if factoren is not None:
        A.ASPECTEN = [dict(a) for a in oud]
        for a in A.ASPECTEN:
            a["orb"] = round(a["orb"] * factoren, 2)
    try:
        k = K.maak_kaart("meting", d[0], d[1], d[2], d[3], d[4], 0,
                         "Europe/Amsterdam", d[5], d[6])
        return [x for x in k["aspecten"] if x["p1"] not in WEG and x["p2"] not in WEG]
    finally:
        A.ASPECTEN = oud


def main():
    eph.initialiseer()
    data = kaarten()

    print("Aantal aspecten per kaart, bij een factor op alle orbs")
    for naam, f in (("-20%", 0.8), ("-10%", 0.9), ("0%", 1.0), ("+10%", 1.1), ("+20%", 1.2)):
        tellingen = [len(zichtbaar(d, f)) for d in data]
        print("  %-5s gemiddeld %5.2f   hoogste %3d"
              % (naam, sum(tellingen) / len(tellingen), max(tellingen)))

    print()
    print("Eén aspect apart (alle andere ongemoeid)")
    for hoek, naam in ((120, "driehoek"), (150, "inconjunct")):
        for orb in (2.0, 2.5, 4.0, 5.0, 5.5, 6.0):
            oud = A.ASPECTEN
            A.ASPECTEN = [dict(a) for a in oud]
            for a in A.ASPECTEN:
                if a["hoek"] == hoek:
                    a["orb"] = orb
            try:
                tellingen = [len([x for x in zichtbaar(d) if x["hoek"] == hoek]) for d in data]
            finally:
                A.ASPECTEN = oud
            geraakt = sum(1 for t in tellingen if t)
            print("  %-11s orb %4.1f  gemiddeld %5.2f   op %5.1f%% van de kaarten"
                  % (naam, orb, sum(tellingen) / len(tellingen),
                     100.0 * geraakt / len(tellingen)))

    eph.afsluiten()


if __name__ == "__main__":
    main()
