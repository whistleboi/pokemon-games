"""assets/data/paldea_slopes.json: Grusha's three Snow Slope Run courses on our map tiles (F10, 12-13), from Scarlet's own
file (town_maps/paldea_slope_courses.json: kanto_handoff/paldea_rom_tools/slope_courses.py).
A gate is [x, y, nx, ny, half]: its middle (tiles), the way through it (a unit vector) and half its width. Glalie: the two
ends of its path.   python -I -X utf8 dev/builders/paldea_slopes.py   (after the maps are built: the start must be open)"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
# (the Gym Test and the Powder Snow Course are the same run; the two harder ones start past Montenevera)
AREA = {"test": "GLASEADO", "hard": "GLASEADO_NORTH", "very_hard": "GLASEADO_NORTH"}


def main():
    src = json.load(open(os.path.join(HERE, "town_maps", "paldea_slope_courses.json"), encoding="utf-8"))
    geo = json.load(open(os.path.join(HERE, "town_maps", "paldea_geo.json"), encoding="utf-8"))
    maps = json.load(open(os.path.join(ROOT, "assets", "data", "town_maps.json"), encoding="utf-8"))
    out = {}
    for name, c in src.items():
        area = "PALDEA_" + AREA[name]
        ox, on = geo[AREA[name]]["origin"]
        art = maps[area]["art"]

        def tile(p):
            return [round((p["x"] - ox) / 2 - 0.5, 2), round((on - p["n"]) / 2 - 0.5, 2)]

        def open_near(p):
            cx, cy = tile(p)
            return min(((x, y) for y in range(int(cy) - 25, int(cy) + 26) for x in range(int(cx) - 25, int(cx) + 26)
                        if 0 <= y < len(art) and 0 <= x < len(art[0]) and art[y][x] == "."),
                       key=lambda t: math.hypot(t[0] - cx, t[1] - cy))

        gates = []
        for g in c["gates"]:
            x, y = tile(g)
            gates.append([x, y, round(math.sin(g["rot"]), 3), round(math.cos(g["rot"]), 3), g["half"] / 2])
        # the start, where it's open ground in our map; else (the first slope is cut away there) short of the first gate
        sx, sy = open_near(c["start"])
        first = gates[0]
        if math.hypot(sx - tile(c["start"])[0], sy - tile(c["start"])[1]) > 3:
            bx, by = tile(c["start"])[0] - first[0], tile(c["start"])[1] - first[1]   # (5 tiles back toward the real start)
            k = 5 / math.hypot(bx, by)
            sx, sy = open_near({"x": (first[0] + bx * k + 0.5) * 2 + ox, "n": on - (first[1] + by * k + 0.5) * 2})
        out[name] = {"area": area, "start": [sx, sy], "goal": tile(c["goal"]), "gates": gates,
                     "glalie": [[tile(e) for e in p["ends"]] for p in c["glalie"] if len(p["ends"]) == 2]}
        print(name, area, "start", out[name]["start"], "goal", out[name]["goal"], len(gates), "gates", len(out[name]["glalie"]), "Glalie")
    with open(os.path.join(ROOT, "assets", "data", "paldea_slopes.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
