"""The seamless Paldea trial's world file (12-18, Jordan: "Do the seamless map"): where each open-world scene stands in its
world, from paldea_geo.json (dev/builders/town_maps), so the game needs no dev file. Writes assets/3d/paldea/_world.json
{scene: {"at": [x, z] tiles of the scene's (0, 0) in its world, "world": paldea / kitakami / terarium}}. Run again after
paldea_geo.json changes.
    python -X utf8 dev/tools/paldea_seamless_bake.py
"""
import json

GEO = json.load(open("dev/builders/town_maps/paldea_geo.json", encoding="utf-8"))


def world(e):
    zone = str(e.get("zone", ""))
    return "kitakami" if zone.startswith("a_su01") else "terarium" if zone.startswith(("a_su02", "a_su2")) else "paldea"


out = {}
for n, e in sorted(GEO.items()):
    if not e.get("outdoor"):
        continue
    out[e["scene"]] = {"at": [e["origin"][0] / 2, -e["origin"][1] / 2], "world": world(e)}
with open("assets/3d/paldea/_world.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, indent=0, sort_keys=True)
print(len(out), "scenes")
