"""The seamless world trial's world files (12-18, Jordan: "Do the seamless map", then "Start hisui galar"): where each
open-world scene stands in its world, from <region>_geo.json (dev/builders/town_maps), so the game needs no dev file.
Writes assets/3d/<region>/_world.json {scene: {"at": [x, z] tiles of the scene's (0, 0) in its world, "world": which world,
"size": [w, h] its map's tiles}}. Run again after a geo file changes.
    python -X utf8 dev/tools/paldea_seamless_bake.py [paldea] [hisui] [galar] [alola]      (none: all four)
- Paldea: origin in metres, north up (paldea_geo); worlds paldea / kitakami / terarium.
- Hisui: origin in tiles; a world is each of the game's areas (ha_area01 the Obsidian Fieldlands...): between them, Jubilife.
- Galar: origin in tiles; worlds galar / armor (the Isle of Armor and its seas) / crown (the Crown Tundra).
- Alola (12-18, Jordan: "work on alola as a 3d-to-open pilot"): origin in tiles; Ultra Moon's field sets that share an
  island's grid make one world each (ALOLA_ISLANDS: Melemele first); rooms, caves and places on their own grid keep doors.
"""
import json
import sys


def paldea_world(e):
    zone = str(e.get("zone", ""))
    return "kitakami" if zone.startswith("a_su01") else "terarium" if zone.startswith(("a_su02", "a_su2")) else "paldea"


ALOLA_ISLANDS = {0: "melemele", 1: "melemele", 3: "melemele", 4: "melemele", 5: "melemele"}   # (Ultra Moon field set -> island)


def galar_world(n):
    return "armor" if n.startswith("ISLE_") else "crown" if n.startswith("CROWN_") else "galar"


for region in sys.argv[1:] or ("paldea", "hisui", "galar", "alola"):
    GEO = json.load(open("dev/builders/town_maps/%s_geo.json" % region, encoding="utf-8"))
    out = {}
    for n, e in sorted(GEO.items()):
        if not e.get("outdoor") or not e.get("scene") or list(e.get("scene_at") or [0, 0]) != [0, 0]:
            continue
        if region == "alola" and (e.get("outdoor") is not True or e.get("world") not in ALOLA_ISLANDS):
            continue
        if region == "paldea":
            out[e["scene"]] = {"at": [e["origin"][0] / 2, -e["origin"][1] / 2], "world": paldea_world(e)}
        else:
            out[e["scene"]] = {"at": [e["origin"][0], e["origin"][1]], "size": [e["w"], e["h"]],
                               "world": str(e.get("area")) if region == "hisui" else
                               ALOLA_ISLANDS[e["world"]] if region == "alola" else galar_world(n)}
    with open("assets/3d/%s/_world.json" % region, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=0, sort_keys=True)
    print(region, len(out), "scenes")
