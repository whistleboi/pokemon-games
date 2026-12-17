"""Where the game's own floor lies under the hill you see (Galar Route 3's slopes): those tiles at the drawn ground's height,
written to assets/3d/galar/_lifted.json, which live3d.Scene.walk_heights reads (12-16: a free camera showed you buried there;
worked out here because it takes seconds a map). Only tiles with nothing drawn within 0.2 of the game's floor and ground
within 2.6 over it, so never up onto a bush or a rock; not water.
  cat dev/checks/harness_head.py dev/tools/lift_feet.py > x.py; python x.py dev/checks/out   (from the game folder)"""
import json
import os
from src.dungeon import live3d
OUT = "assets/3d/galar/_lifted.json"
PLACES = ("GALAR_ROUTE_3", "GALAR_ROUTE_2_LAKESIDE", "OUTER_SPIKEMUTH", "CIRCHESTER")
g.live3d_headless = True
if os.path.exists(OUT):
    os.remove(OUT)
live3d._LIFTS.clear()
maps, out = json.load(open("assets/data/town_maps.json", encoding="utf-8")), {}
for key in PLACES:
    m = maps[key]
    pic = m["roofs"]["_picture"]
    sc = live3d.scene_of(g, pic["f"], pic.get("at"), False)
    tiles = [(x, y) for y, row in enumerate(m["art"]) for x, c in enumerate(row) if c != "c"]
    wet = [(x, y) for x, y in tiles if m["art"][y][x] in "o~x"]
    sc._drawn, got = [sc._solid3.astype("f4")], []
    for t, h in sorted(sc.walk_heights(tiles, None, low=wet).items()):
        ys = []
        if t in wet:
            continue
        sc._top(t[0], t[1], "_drawn", lambda v: ys.extend(float(q) for q in v) or 0.0)
        up = [q for q in ys if 0.2 < q - h < 2.6]
        if up and min(abs(q - h) for q in ys) > 0.2:
            got.append([list(t), round(min(up), 3)])
    out[os.path.splitext(os.path.basename(pic["f"]))[0]] = got
    print("LIFT", key, len(got), "of", len(tiles))
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, separators=(",", ":"))
