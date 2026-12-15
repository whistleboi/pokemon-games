"""Paldea's mainland species that had no wild source (12-14, the Paldea gaps G1, Jordan: "build it").

Why they were missing: the batch pools took Scarlet's biome-wide rows (rows with no area list) only for the biome
numbers we had named (1, 2, 4, 5, 7, 8, 12, 14, 15, 19), and only when the row's levels fell in the area's band
(-2..+1). Squawkabilly, Igglybuff, Klefki (biome 3), Drowzee, Tinkatink (21) and Cetitan (6) are on unnamed biomes;
Rellor and Larvesta are desert rows above the desert's band.

The fix follows Bulbapedia's saved area pages (sources/paldea/<area> - Bulbapedia): each species goes into the
pools of the areas those pages list it in, at the page's own weight (our pools are weights, like the page's).
  - Squawkabilly: its four plumages 20/15/10/5 as one (our game has no plumage forms): 50.
  - Spiritomb has no wild row in Scarlet - only fixed, respawning Lv 49 spawns (Casseroya Lake, Glaseado Mountain,
    North Province Area One, Socarrat Trail). Ours: a weight-1 row in those pools (rare, as the other one-offs).
Re-run safe: it sets each weight, never adds twice.
    python -I -X utf8 dev/builders/paldea_missing_wild.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "assets", "data", "paldea_area_data.json")

ADD = {   # pool (without _PERCENTAGES; a _VIOLET twin gets the same) -> {species id: weight}
    "PALDEA_AREA_ONE": {174: 60, 96: 40},                 # South Province (Area One): Igglybuff, Drowzee
    "PALDEA_AREA_TWO": {174: 60, 96: 40, 957: 15},        # (Area Two): Igglybuff, Drowzee, Tinkatink
    "PALDEA_AREA_THREE": {931: 50, 96: 40, 957: 15},      # (Area Three): Squawkabilly, Drowzee, Tinkatink
    "PALDEA_AREA_FOUR": {957: 15},
    "PALDEA_AREA_FIVE": {957: 15},
    "PALDEA_SOUTH_SIX": {707: 20},                        # Klefki
    "PALDEA_EAST_ONE": {931: 50},
    "PALDEA_EAST_TWO": {931: 50, 957: 15},
    "PALDEA_EAST_THREE": {931: 50},
    "PALDEA_WEST_ONE": {957: 15},
    "PALDEA_ASADO_DESERT": {953: 80, 636: 5},             # Rellor, Larvesta
    "PALDEA_GLASEADO": {707: 20, 442: 1},                 # Klefki; Spiritomb (fixed spawn, ours as weight 1)
    "PALDEA_CASSEROYA": {975: 10, 442: 1},                # Cetitan; Spiritomb
    "PALDEA_NORTH_ONE": {975: 10, 442: 1},
    "PALDEA_NORTH_THREE": {975: 10},
    "PALDEA_SOCARRAT_TRAIL": {442: 1},
}


def main():
    raw = open(DATA, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    data = json.loads(raw)
    done = []
    for base, rows in ADD.items():
        for key in (base + "_PERCENTAGES", base + "_VIOLET_PERCENTAGES"):
            if key not in data:
                continue
            pool = dict(data[key])
            for pid, w in rows.items():
                pool[str(pid)] = w
            pool = dict(sorted(pool.items(), key=lambda kv: -kv[1]))
            line = '  "%s": %s' % (key, json.dumps(pool, ensure_ascii=False))
            pat = re.compile(r'^  "%s": \{[^\n]*?\}(?=,?\r?$)' % re.escape(key), re.M)
            raw, n = pat.subn(lambda m: line, raw)
            assert n == 1, key
            done.append(key)
    open(DATA, "w", encoding="utf-8", newline="").write(raw)
    json.loads(raw)
    print("pools:", len(done), ", ".join(done))


if __name__ == "__main__":
    main()
