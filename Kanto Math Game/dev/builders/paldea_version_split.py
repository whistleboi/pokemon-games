"""Mainland Paldea's wild Pokemon by version (sign-off 5, Jordan 12-15: "split by version; the other version's exclusives in
outbreaks and raids"). Who is whose, and each one's weight: Scarlet's own table (world/data/encount/pokedata, its S / V rows;
kanto_handoff/paldea_rom_tools/svcontent.py wild). Where: the file's twins stand in the same places (Larvitar and Bagon,
Skrelp and Clauncher...); the rest from each one's Bulbapedia page. Each pool with an exclusive gets a _SCARLET_ and a _VIOLET_
pool, named in its areas' "version_pools" (src/world/version_pools.py); the shared one stays for a save with no side.
The coasts' and rivers' Surf tables hold the file's own rows for both, at their levels, so there the sides only part (no twin put in);
paldea_surf.py writes those.
Area Zero, Kitakami and the Terarium have theirs already. Re-run safe.
    python -I -X utf8 dev/builders/paldea_version_split.py
"""
import json
import os
import re

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "data", "paldea_area_data.json")
TWINS = {"246": "371", "247": "372", "690": "692", "691": "693", "765": "766", "2056": "2055"}   # (Scarlet's: Violet's)
ONE = "AREA_ONE AREA_TWO AREA_FOUR AREA_FIVE AREA_THREE SOUTH_SIX EAST_TWO TAGTREE WEST_ONE DALIZAPA GLASEADO"
# species: (side, the file's weight, the pools its Bulbapedia page names)
OWN = {
    "425": ("SCARLET", 60, ONE), "426": ("SCARLET", 40, "ALFORNADA_CAVERN TAGTREE NORTH_ONE NORTH_TWO DALIZAPA GLASEADO"),
    "200": ("VIOLET", 60, ONE), "429": ("VIOLET", 10, "ALFORNADA_CAVERN NORTH_ONE NORTH_TWO CASSEROYA GLASEADO"),
    "434": ("SCARLET", 60, "AREA_THREE AREA_FIVE WEST_TWO"), "435": ("SCARLET", 40, "CASSEROYA"),
    "316": ("VIOLET", 60, "AREA_THREE EAST_ONE"), "317": ("VIOLET", 40, "CASSEROYA"),
    "633": ("SCARLET", 50, "ALFORNADA_CAVERN NORTH_TWO DALIZAPA GLASEADO"), "634": ("SCARLET", 30, "NORTH_TWO GLASEADO"),
    "885": ("VIOLET", 50, "AREA_ONE AREA_FOUR AREA_FIVE SOUTH_SIX EAST_TWO EAST_THREE WEST_TWO WEST_THREE GLASEADO"),
    "886": ("VIOLET", 30, "NORTH_ONE NORTH_TWO NORTH_THREE CASSEROYA GLASEADO"),
    "246": ("SCARLET", 50, "AREA_FIVE ALFORNADA_CAVERN EAST_THREE WEST_ONE ASADO_DESERT DALIZAPA"),
    "247": ("SCARLET", 30, "ALFORNADA_CAVERN NORTH_TWO"), "372": ("VIOLET", 30, "ALFORNADA_CAVERN NORTH_TWO"),
    "371": ("VIOLET", 50, "AREA_ONE AREA_THREE ALFORNADA_CAVERN EAST_THREE WEST_TWO DALIZAPA GLASEADO"),
    "765": ("SCARLET", 10, "TAGTREE NORTH_TWO"), "766": ("VIOLET", 10, "TAGTREE NORTH_TWO"),
    "874": ("SCARLET", 10, "ASADO_DESERT"), "875": ("VIOLET", 10, "NORTH_THREE"),
    "2056": ("SCARLET", 10, ""), "2055": ("VIOLET", 10, ""), "690": ("SCARLET", 4, ""), "691": ("SCARLET", 5, ""),
    "692": ("VIOLET", 4, ""), "693": ("VIOLET", 5, ""),
}
SKIP = ("_ZERO_", "_SCARLET_", "_VIOLET_", "_DAY_")   # (the day tables: paldea_night_only.py, run after this)


def split(name, pool):
    """{side: that side's pool} of a mainland pool, or {} with nothing of either's in it."""
    place = re.sub(r"^PALDEA_|(_NIGHT)?_PERCENTAGES$", "", name)
    out = {}
    for side in ("SCARLET", "VIOLET"):
        got = {k: v for k, v in pool.items() if OWN.get(k, (side,))[0] == side}
        if side == "VIOLET" and "_SURF_" not in name:
            for a, b in TWINS.items():
                if a in pool and b not in got:
                    got[b] = pool[a]
        for k, (whose, w, at) in OWN.items():
            if whose == side and place in at.split() and k not in got:
                got[k] = w
        out[side] = got
    return out if any(out[s] != pool for s in out) else {}


def main():
    with open(DATA, encoding="utf-8", newline="") as f:
        raw = f.read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    data = json.loads(raw)
    done = {}
    for name, pool in data.items():
        if not (name.startswith("PALDEA_") and name.endswith("_PERCENTAGES") and isinstance(pool, dict)) \
                or any(s in name for s in SKIP) or "KITAKAMI" in name or "_ROD_" in name:
            continue
        sides = split(name, pool)
        if not sides:
            continue
        done[name] = {s: name.replace("_NIGHT_PERCENTAGES", "_%s_NIGHT_PERCENTAGES" % s) if "_NIGHT_" in name
                      else name.replace("_PERCENTAGES", "_%s_PERCENTAGES" % s) for s in sides}
        for side, new in done[name].items():
            line = '  "%s": %s' % (new, json.dumps(sides[side]))
            old = re.search(r'  "%s": \{[^{}]*\}' % re.escape(new), raw)
            if old:
                raw = raw[:old.start()] + line + raw[old.end():]
            else:
                at = re.search(r'  "%s": \{[^{}]*\}' % re.escape(name), raw).end()
                raw = raw[:at] + "," + nl + line + raw[at:]
    for area, a in data["STORY_PROGRESSION"].items():
        if not isinstance(a, dict):
            continue
        mine = sorted({v for k, v in a.items() if k.endswith("_pool_percentages") and v in done})
        if not mine:
            continue
        assert set(a) & {"early", "upgrades", "wild_tables"} == set(), area
        text = '"version_pools": %s, ' % json.dumps({s: {n: done[n][s] for n in mine} for s in ("SCARLET", "VIOLET")})
        at = raw.index('"%s": {' % area, raw.index('"STORY_PROGRESSION"'))
        end = raw.index(nl, at)
        line = re.sub(r'"version_pools": \{(?:[^{}]|\{[^{}]*\})*\}, ', "", raw[at:end])
        head = '"%s": {' % area
        raw = raw[:at] + head + text + line[len(head):] + raw[end:]
    json.loads(raw)
    with open(DATA, "w", encoding="utf-8", newline="") as f:
        f.write(raw)
    for name in done:
        print(name, {s: len(json.loads(raw)[n]) for s, n in done[name].items()})


if __name__ == "__main__":
    main()
