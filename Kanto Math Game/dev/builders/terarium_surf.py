"""The Terarium's water Pokemon (region-paldea 12-10): what you meet swimming in the Indigo Disk's four biomes, the
Central Plaza and Chargestone Cavern.

The tables are Scarlet's Terarium wild rows (pokedata_su2, svcontent.wild("su2")) for its water biomes, the swimmers only
(Water types, Hisuian Qwilfish and the Tynamo line; the bugs, Solosis line, Milcery and Inkay in those rows stay on land),
each kept to the map whose land pool already has it (terarium_wild.py's IGN placing, base pools only, so the Club Room's
upgrade species - the water starters - never come by Surf). Weight = the row's heaviest water-biome weight:
- biomes 8 / 9 / 10 (river / lake / sea) and 18 (the Savanna's warm pools: Bruxish, Tynamo, Eelektrik, Dewpider);
- biome 23 (cave water: Tynamo, Eelektrik, Eelektross) for Chargestone Cavern.
The plaza's water touches all four biomes, so it gets their swimmers together (TERARIUM_SURF). Torchlit Labyrinth's few
pools have no water rows in the file: it takes the Canyon's table, the biome it lies under (walk_town's own fallback
would walk its mouths to the Coastal Biome first). Both on SKIPPED_TO_VERIFY. Surf tables have no version swap; no Terarium swimmer is version-only.
    python dev/builders/terarium_surf.py
"""
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
PATH = os.path.join(ROOT, "assets", "data", "dlc_area_data.json")

# (species id, Scarlet's water-biome weight), from pokedata_su2
TABLES = {
    "SAVANNA_BIOME_SURF": [(751, 300), (602, 250), (779, 200), (603, 100)],
    "COASTAL_BIOME_SURF": [(72, 500), (456, 400), (116, 350), (751, 300), (73, 200), (370, 200), (457, 150), (594, 150),
                           (117, 90), (752, 50)],
    "CANYON_BIOME_SURF": [(170, 500), (116, 350), (594, 150), (171, 110), (117, 90)],
    "POLAR_BIOME_SURF": [(86, 400), (456, 400), (116, 350), (211, 350), (457, 150), (131, 100), (117, 90), (87, 80)],
    "CHARGESTONE_CAVERN_SURF": [(602, 400), (603, 200), (604, 60)],
}
_all = {}
for _name in ("SAVANNA_BIOME_SURF", "COASTAL_BIOME_SURF", "CANYON_BIOME_SURF", "POLAR_BIOME_SURF"):
    for _p, _w in TABLES[_name]:
        _all[_p] = max(_all.get(_p, 0), _w)
TABLES["TERARIUM_SURF"] = sorted(_all.items(), key=lambda pw: -pw[1])
PLACES = {"SAVANNA_BIOME": "SAVANNA_BIOME_SURF", "COASTAL_BIOME": "COASTAL_BIOME_SURF",
          "CANYON_BIOME": "CANYON_BIOME_SURF", "POLAR_BIOME": "POLAR_BIOME_SURF",
          "CHARGESTONE_CAVERN": "CHARGESTONE_CAVERN_SURF", "TERARIUM_CENTRAL_PLAZA": "TERARIUM_SURF",
          "TORCHLIT_LABYRINTH": "CANYON_BIOME_SURF"}


def _pct(rows):
    total = sum(w for _p, w in rows)
    out, left = {}, 100
    for i, (p, w) in enumerate(rows):
        out[str(p)] = max(1, round(100 * w / total)) if i < len(rows) - 1 else max(1, left)
        left -= out[str(p)]
    return out


def main():
    raw = open(PATH, "rb").read().decode("utf-8")
    crlf = "\r\n" in raw
    s = raw.replace("\r\n", "\n")
    for name, rows in TABLES.items():
        line = '  "%s_PERCENTAGES": %s,' % (name, json.dumps(_pct(rows)))
        s, n = re.subn(r'\n  "%s_PERCENTAGES": \{[^\n]*\},' % name, "\n" + line, s)
        if not n:
            anchor = '\n  "STORY_PROGRESSION": {'
            assert s.count(anchor) == 1, "STORY_PROGRESSION moved"
            s = s.replace(anchor, "\n" + line + anchor)
    for place, table in PLACES.items():
        m = re.search(r'\n    "%s": \{\n((?:      [^\n]*\n)*?)      "region": "PALDEA",\n' % place, s)
        assert m, place
        head = s[m.start():m.end()]
        rest = s[m.end():]
        rest = re.sub(r'^      "surf_pool_percentages": "[A-Z_]*",\n', "", rest, count=1)
        s = s[:m.start()] + head + '      "surf_pool_percentages": "%s_PERCENTAGES",\n' % table + rest
    d = json.loads(s)
    for place, table in PLACES.items():
        assert d["STORY_PROGRESSION"][place]["surf_pool_percentages"] == table + "_PERCENTAGES", place
    open(PATH, "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))
    print("Terarium Surf tables:", ", ".join("%s %d" % (k, len(v)) for k, v in TABLES.items()), ";", len(PLACES), "places")


if __name__ == "__main__":
    main()
