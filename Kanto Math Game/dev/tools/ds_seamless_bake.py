"""The seamless world's world files for the game-camera regions (12-18, Jordan: "Yes all" - Johto, Sinnoh, Unova, Kalos
seamless as Alola, each keeping its own game camera; method kanto_handoff/alola_check/open_world/METHOD.md).
Writes assets/3d/<region>/_world.json {scene: {"at": [x, z] tiles of the scene's (0, 0) in its world, "size": [w, h],
"world": which world}} from the game's own placing of each zone, read from the map tools' caches in kanto_handoff:
  - johto (SoulSilver) and sinnoh (Platinum): cache/<zone>.json "matrix" and "origin" - every outdoor zone on world
    matrix 0 stands at its origin (tiles) on one grid. Zones on a matrix of their own (caves, rooms) keep their doors.
  - unova (Black 2): dev/tools/unova_world_origins.json, each world-matrix zone's first block (tiles) and where its walk grid
    starts in it (export_rmxp.WALK_ORIGIN), read once from the game file with kanto_handoff/unova_map_tools/g5map.py.
  - kalos (Pokemon X): dev/builders/town_maps/kalos_geo.json, each outdoor zone's "origin" (its map's (0, 0) on X's one
    world) and "scene_at" (the map's crop of its scene).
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
DS = {"johto": ("ss_ground/", "johto_map_tools"), "sinnoh": ("pt_ground/", "sinnoh_map_tools"), "unova": ("b2_ground/", None),
      "kalos": ("xy_ground/", "geo")}
UNOVA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "unova_world_origins.json")


_K = []


def KALOS():
    if not _K:
        _K.append(json.load(open(os.path.join("dev", "builders", "town_maps", "kalos_geo.json"), encoding="utf-8")))
    return _K[0]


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
        if tools is None:   # (Unova: the origins file)
            u = json.load(open(UNOVA, encoding="utf-8")).get(n)
            sc = os.path.join("assets", "3d", region, n + ".npz")
            if not u or not os.path.exists(sc) or ("indoor" in np.load(sc).files and int(np.load(sc)["indoor"])) or not m.get("art"):
                continue
            size = [len(m["art"][0]), len(m["art"])]
            crop = [int(v) for v in (p.get("at") or [0, 0])]
            at = [u["at"][0] + u["walk_origin"][0] + crop[0], u["at"][1] + u["walk_origin"][1] + crop[1]]
            out[n] = {"at": at, "size": size, "world": region}
            if crop != [0, 0]:
                out[n]["crop"] = crop
            continue
        if tools == "geo":   # (Kalos: its geo file)
            e = next((v for v in KALOS().values() if v.get("scene") == n and v.get("outdoor")), None)
            sc = os.path.join("assets", "3d", region, n + ".npz")
            if not e or not os.path.exists(sc) or not m.get("art") or list(p.get("at") or [0, 0]) != list(e.get("scene_at") or [0, 0]):
                if e:
                    left.append(k)
                continue
            out[n] = {"at": list(e["origin"]), "size": [len(m["art"][0]), len(m["art"])], "world": region}
            if list(p.get("at") or [0, 0]) != [0, 0]:
                out[n]["crop"] = [int(v) for v in p["at"]]
            continue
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
