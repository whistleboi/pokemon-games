"""Kitakami's water Pokemon (region-paldea 12-10): what you meet swimming on Kitakami's rivers, lakes and cave pools.

Kitakami's walked maps get water from Scarlet's own water models (kanto_handoff/paldea_rom_tools/kitakami_water.py,
svgrid.WATER_TOP). Their Surf tables are Scarlet's Kitakami wild rows (pokedata_su1) for its water biomes, the
swimmers only (Water types; the birds and bugs over the water stay on land):
- KITAKAMI_SURF: biomes 8 / 9 (riverside / lakeside), weight = the row's biome weight. White-Striped Basculin is the
  Hisuian form, 2059 (regional_forms.FORMS_IN_THE_WILD: Paldea has other regions' forms in the wild, and they evolve
  there - Basculegion).
- KITAKAMI_CAVE_SURF: biome 22 (the caves' water: Chilling Waterhead), with Feebas and Tynamo.
Cramorant is a Scarlet-only row; the Surf tables have no version swap, so it is in both (SKIPPED_TO_VERIFY).
Each Kitakami place with water gets "surf_pool_percentages" (walk_town._surf_table reads it; levels are the place's).
    python dev/builders/kitakami_surf.py
"""
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
PATH = os.path.join(ROOT, "assets", "data", "paldea_area_data.json")

# (species id, Scarlet's biome weight), from pokedata_su1 (svcontent.wild("su1"))
KITAKAMI_SURF = [(129, 950), (2059, 700), (339, 500), (270, 400), (580, 400), (60, 300), (194, 300), (283, 300),
                 (341, 300), (833, 300), (845, 300), (846, 300), (130, 100), (340, 100), (342, 100), (834, 100),
                 (847, 100), (195, 70), (61, 50)]
KITAKAMI_CAVE_SURF = [(339, 900), (129, 500), (602, 500), (846, 400), (194, 200), (349, 100), (847, 100), (130, 50),
                      (195, 50)]
PLACES = {"MOSSUI_TOWN": "KITAKAMI_SURF", "KITAKAMI": "KITAKAMI_SURF", "KITAKAMI_REVELERS_ROAD": "KITAKAMI_SURF",
          "INFERNAL_PASS": "KITAKAMI_SURF", "ONI_MOUNTAIN": "KITAKAMI_SURF", "WISTFUL_FIELDS": "KITAKAMI_SURF",
          "MOSSFELL_CONFLUENCE": "KITAKAMI_SURF", "FELLHORN_GORGE": "KITAKAMI_SURF",
          "KITAKAMI_TIMELESS_WOODS": "KITAKAMI_SURF",
          "CHILLING_WATERHEAD": "KITAKAMI_CAVE_SURF", "ONI_MOUNTAIN_CAVE": "KITAKAMI_CAVE_SURF"}   # (its lake is back: 12-12; Oni's Maw has no pool)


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
    for name, rows in (("KITAKAMI_SURF", KITAKAMI_SURF), ("KITAKAMI_CAVE_SURF", KITAKAMI_CAVE_SURF)):
        line = '  "%s_PERCENTAGES": %s,' % (name, json.dumps(_pct(rows)))
        s, n = re.subn(r'\n  "%s_PERCENTAGES": \{[^\n]*\},' % name, "\n" + line, s)
        if not n:
            anchor = '\n  "PALDEA_CASSEROYA_SURF_PERCENTAGES":'
            assert s.count(anchor) == 1, "the Casseroya Surf table moved"
            s = s.replace(anchor, "\n" + line + anchor)
    for place, table in PLACES.items():
        m = re.search(r'\n    "%s": \{[^\n]*' % place, s)
        assert m, place
        entry = re.sub(r'"surf_pool_percentages": "[A-Z_]*", ', "", m.group(0))
        entry = entry.replace('"region": "PALDEA", ', '"region": "PALDEA", "surf_pool_percentages": "%s_PERCENTAGES", '
                              % table, 1)
        assert "surf_pool_percentages" in entry, place
        s = s[:m.start()] + entry + s[m.end():]
    json.loads(s)
    open(PATH, "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))
    print("Kitakami Surf tables:", len(KITAKAMI_SURF), "river/lake,", len(KITAKAMI_CAVE_SURF), "cave water;",
          len(PLACES), "places")


if __name__ == "__main__":
    main()
