"""Kanto's Town Map from FireRed's own (Jordan 12-17: every region's Town Map in its own game's look, as Hisui's).

kanto_handoff/frlg_map_tools/fregion_map.py reads the game file into assets/graphics/region_maps/frlg: the map, its
icons and cells.json, the game's own grid of which place each 8-pixel square of the map is (its places, and the
dungeons drawn over them). This gives every Kanto area its squares and its point (the square nearest the middle of
its squares) and writes "region_maps" KANTO in assets/data/map_points.json:
  {"file", "points": {area: [x, y]}, "grid": [x0, y0, size], "cells": {"cx,cy": [place, dungeon or null]},
   "names": {area: the game's own name}, "fly": {area: [cx, cy] of its Pokemon Center}, "look": "frlg"}
src/states/frlg_map.py draws it.

    python dev/builders/frlg_map.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
GRID = [8, 16, 8]   # (a square (cx, cy) is the 8 x 8 at (8 + 8 cx, 16 + 8 cy) on the 192 x 144 map)
TOWNS = {"PALLET TOWN": "PALLET_TOWN", "VIRIDIAN CITY": "VIRIDIAN_CITY", "PEWTER CITY": "PEWTER_CITY",
         "CERULEAN CITY": "CERULEAN_CITY", "LAVENDER TOWN": "LAVENDER_TOWN", "VERMILION CITY": "VERMILLION_CITY",
         "CELADON CITY": "CELADON_CITY", "FUCHSIA CITY": "FUCHSIA_CITY", "CINNABAR ISLAND": "CINNABAR_ISLAND",
         "INDIGO PLATEAU": "INDIGO_PLATEAU", "SAFFRON CITY": "SAFFRON_CITY"}
DUNGEONS = {"MT. MOON": "MT_MOON", "CERULEAN CAVE": "CERULEAN_CAVE", "ROCK TUNNEL": "ROCK_TUNNEL",
            "VICTORY ROAD": "VICTORY_ROAD", "POWER PLANT": "POWER_PLANT", "DIGLETT'S CAVE": "DIGGLETT_CAVE",
            "VIRIDIAN FOREST": "VIRIDIAN_FOREST", "POKeMON TOWER": "KANTO_POKEMON_TOWER", "SAFARI ZONE": "SAFARI_ZONE",
            "POKeMON MANSION": "POKEMON_MANSION", "SEAFOAM ISLANDS": "SEAFOAM_ISLANDS"}
# (our areas the game has no square of its own for: on the square they're found on)
INSIDE = {"KANTO_SS_ANNE": (14, 9, "S.S. ANNE"), "ROCKET_HIDEOUT": (11, 6, "ROCKET HIDEOUT"),
          "CELADON_GAME_CORNER": (11, 6, "GAME CORNER"), "SILPH_CITY": (14, 6, "SILPH CO."),
          "UNDERGROUND_PATH": (14, 7, "UNDERGROUND PATH"), "BILLS_HOUSE": (16, 1, "BILL'S HOUSE"),
          "POKEMON_LEAGUE_GATE": (2, 8, "POKeMON LEAGUE GATE"), "CINNABAR_VOLCANO": (4, 14, "CINNABAR VOLCANO")}
SOUTH_10 = [(18, 5)]   # (Route 10 past Rock Tunnel: KANTO_ROUTE_10_SOUTH)
FLY = {"KANTO_ROUTE_3": [8, 3], "KANTO_ROUTE_10": [18, 3]}   # (a route's Pokemon Center: the game's own square for it, 0x63 / 0x64)


def key_of(name):
    if name in TOWNS:
        return TOWNS[name]
    if name in DUNGEONS:
        return DUNGEONS[name]
    if name.startswith("ROUTE "):
        return "KANTO_ROUTE_" + name.split()[1]
    raise KeyError(name)


def title(name):
    return " ".join(w.capitalize() for w in name.replace("POKeMON", "POKéMON").split()).replace("S.s.", "S.S.")


def point(cells):
    mx = sum(c[0] for c in cells) / len(cells)
    my = sum(c[1] for c in cells) / len(cells)
    cx, cy = min(cells, key=lambda c: (c[0] - mx) ** 2 + (c[1] - my) ** 2)
    return [GRID[0] + cx * GRID[2] + GRID[2] // 2, GRID[1] + cy * GRID[2] + GRID[2] // 2]


def main():
    os.chdir(ROOT)
    got = json.load(open("assets/graphics/region_maps/frlg/cells.json", encoding="utf-8"))["kanto"]
    squares, names, cells = {}, {}, {}
    for layer, i in (("places", 0), ("dungeons", 1)):
        for name, where in got[layer].items():
            key = key_of(name)
            if key == "KANTO_ROUTE_10":
                south = [c for c in where if tuple(c) in SOUTH_10]
                where = [c for c in where if tuple(c) not in SOUTH_10]
                squares["KANTO_ROUTE_10_SOUTH"] = south
                names["KANTO_ROUTE_10_SOUTH"] = "Route 10"
            squares.setdefault(key, []).extend(where)
            names[key] = title(name)
    for layer, i in (("places", 0), ("dungeons", 1)):
        for key, where in squares.items():
            if (key in DUNGEONS.values()) == (i == 1):
                for cx, cy in where:
                    cells.setdefault(f"{cx},{cy}", [None, None])[i] = key
    points = {k: point(v) for k, v in squares.items()}
    for key, (cx, cy, name) in INSIDE.items():
        points[key] = point([(cx, cy)])
        names[key] = title(name)
    prog = json.load(open("assets/data/pokemon_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
    missing = sorted(set(points) - set(prog))
    assert not missing, missing
    path = "assets/data/map_points.json"
    raw = open(path, encoding="utf-8", newline="").read()
    data = json.loads(raw)
    data["region_maps"]["KANTO"] = {"file": "graphics/region_maps/frlg/kanto.png", "look": "frlg", "grid": GRID, "fly": FLY,
                                    "points": dict(sorted(points.items())), "names": dict(sorted(names.items())),
                                    "cells": dict(sorted(cells.items(), key=lambda t: tuple(map(int, t[0].split(",")))[::-1]))}
    out = json.dumps(data, ensure_ascii=False, indent=1)
    with open(path, "w", encoding="utf-8", newline="\r\n" if "\r\n" in raw else "\n") as f:
        f.write(out + ("\n" if raw.endswith("\n") else ""))
    print(f"KANTO: {len(points)} places, {len(cells)} squares; not on the map: {sorted(set(prog) - set(points))}")


if __name__ == "__main__":
    main()
