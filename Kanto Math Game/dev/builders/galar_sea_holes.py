"""The Isle of Armor's sea maps: tiles their 3D scenes don't reach (12-09, galar_isle.py's sea maps).

Shield's a_wr0201 scenes were cut per map (galar_import.py); along the seams where two sea maps (or a sea map and the
island) meet, a tile's middle can fall just past its scene's ground. One such tile where you can walk and the game draws
the whole map flat (live3d.Scene.covers), so galar_isle.py walls them ("c"), as galar_tundra.py walls _CTE_HOLES. This
writes dev/builders/town_maps/galar_sea_holes.json, {map: [[x, y], ...]}, from the scenes in assets/3d/galar and the walk
grids in galar_geo.json. Run again after re-exporting a sea scene:
    python dev/builders/galar_sea_holes.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, GAME)
os.chdir(GAME)
from src.dungeon import live3d  # noqa: E402

SEAS = ("ISLE_SEA_WEST", "ISLE_SEA_NORTH", "ISLE_SEA_SOUTHWEST", "ISLE_SEA_SOUTH", "ISLE_SEA_SOUTHEAST")
_G = type("G", (), {"assets": type("A", (), {"assets_dir": "assets"})()})()


def main():
    geo = json.load(open(os.path.join(HERE, "town_maps", "galar_geo.json"), encoding="utf-8"))
    out = {}
    for k in SEAS:
        sc = live3d.scene_of(_G, "sw_ground/%s.png" % geo[k]["scene"], at=(0, 0))
        tiles = [(x, y) for y, r in enumerate(geo[k]["rows"]) for x, c in enumerate(r) if c != "c"]
        out[k] = sorted([int(x), int(y)] for x, y in sc.holes([(x, int(round(sc.wz(x, y)))) for x, y in tiles]))
        print(k, len(out[k]), "holes")
    with open(os.path.join(HERE, "town_maps", "galar_sea_holes.json"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write("{\n" + ",\n".join(json.dumps(k) + ": " + json.dumps(v) for k, v in out.items()) + "\n}\n")


if __name__ == "__main__":
    main()
