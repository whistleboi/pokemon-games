"""The seamless world's world files for the game-camera regions (12-18, Jordan: "Yes all" - Johto, Sinnoh, Unova, Kalos
seamless as Alola, each keeping its own game camera; method kanto_handoff/alola_check/open_world/METHOD.md).
Writes assets/3d/<region>/_world.json {scene: {"at": [x, z] tiles of the scene's (0, 0) in its world, "size": [w, h],
"world": which world}} from the game's own placing of each zone, read from the map tools' caches in kanto_handoff:
  - johto (SoulSilver) and sinnoh (Platinum): cache/<zone>.json "matrix" and "origin" - every outdoor zone on world
    matrix 0 stands at its origin (tiles) on one grid. Zones on a matrix of their own (caves, rooms) keep their doors.
A map that is a crop of its zone (its picture's "at") stands at origin + crop, with "crop" kept for the scene's own move.
    python -X utf8 dev/tools/ds_seamless_bake.py [johto] [sinnoh]
"""
import json
import os
import sys

import numpy as np

HANDOFF = os.path.dirname(os.path.abspath(__file__))
while not os.path.isdir(os.path.join(HANDOFF, "kanto_handoff")) and os.path.dirname(HANDOFF) != HANDOFF:   # (pokemon-games, up
    HANDOFF = os.path.dirname(HANDOFF)                                                                        #  from a worktree too)
HANDOFF = os.path.join(HANDOFF, "kanto_handoff")
# region folder -> (its maps' picture prefix, map tools folder in kanto_handoff)
DS = {"johto": ("ss_ground/", "johto_map_tools"), "sinnoh": ("pt_ground/", "sinnoh_map_tools")}


def _int(v):
    return json.loads(v) if isinstance(v, str) else v


def bake(region, maps):
    pref, tools = DS[region]
    out, left = {}, []
    for k, m in sorted(maps.items()):
        p = ((m.get("roofs") or {}).get("_picture") or {})
        f = str(p.get("f") or "")
        if not f.startswith(pref):
            continue
        n = os.path.splitext(os.path.basename(f))[0]
        c = os.path.join(HANDOFF, tools, "cache", n + ".json")
        sc = os.path.join("assets", "3d", region, n + ".npz")
        if not (os.path.exists(c) and os.path.exists(sc)):
            continue
        cj = json.load(open(c, encoding="utf-8"))
        z = np.load(sc)
        if _int(cj.get("matrix")) != 0 or cj.get("indoor") or ("indoor" in z.files and int(z["indoor"])):
            continue
        size = [len(m["art"][0]), len(m["art"])]
        crop = [int(v) for v in (p.get("at") or [0, 0])]
        if crop[0] + size[0] > _int(cj["w"]) or crop[1] + size[1] > _int(cj["h"]) or n in out:
            left.append(k)
            continue
        o = _int(cj["origin"])
        out[n] = {"at": [o[0] + crop[0], o[1] + crop[1]], "size": size, "world": region}   # (at: the map's (0, 0))
        if crop != [0, 0]:
            out[n]["crop"] = crop   # (a map that is a crop of its zone: the scene moved by it, as the game loads it)
    with open(os.path.join("assets", "3d", region, "_world.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=0, sort_keys=True)
    print(region, len(out), "scenes;", "left out (cropped or resized):", left)


if __name__ == "__main__":
    MAPS = json.load(open(os.path.join("assets", "data", "town_maps.json"), encoding="utf-8"))
    for r in sys.argv[1:] or sorted(DS):
        bake(r, MAPS)
