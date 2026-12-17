"""Tiles you could walk on with nothing drawn under them (12-17): past a room's wall, off a cave ledge's rim, over a canal.
The games' own walk data runs on there; Scarlet, Sword and X never let you reach it, ours did. Reads the ground sweep's dumps
(dev/checks/live3d_ground_body.py: SWEEP=xy_ DUMP=1 ...) and writes dev/builders/undrawn_tiles.json, which
dev/builders/build_town_maps.py shuts ("sand <map>": opens, beach the import took for water). A tile stays open if shutting it would cut the map in two, or if anything is on it
(a way out, a person, a scene). Paldea's are shut by its own builder (_shut_air).
    python dev/tools/undrawn_tiles.py dev/checks/out/dump_xy_.pkl [...]        (adds to the list: the dumps are of maps built with it)"""
import json
import os
import pickle
import sys

import numpy as np

sys.path.insert(0, ".")
OUT = "dev/builders/undrawn_tiles.json"
OVER = {"LUMIOSE_PLAZAS"}                         # (shut over a drop too: the canals, 6 tiles down)
LEAVE = {"ANISTAR_CITY:gym", "ICE_COLUMN_CHAMBER"}   # (an unseen floor on purpose; ice drawn as the cave's backdrop)
OPEN = '.",s'
SMALL = 60                                        # (drawn scraps left behind the shut tiles, shut with them up to this many)


def named(v, got):
    """Every [x, y] and "x,y" written in a map: crossings, scenes, barred tiles."""
    if isinstance(v, dict):
        for k, q in v.items():
            if isinstance(k, str) and k.count(",") == 1 and k.replace(",", "").isdigit():
                got.add(tuple(int(n) for n in k.split(",")))
            named(q, got)
    elif isinstance(v, (list, tuple)):
        if len(v) >= 2 and all(isinstance(q, int) for q in v[:3]):
            got.update((tuple(v[:2]), tuple(v[-2:])))
        else:
            for q in v:
                named(q, got)
    elif isinstance(v, str) and ":" in v and v.split(":")[-1].count(",") == 1 and v.split(":")[-1].replace(",", "").isdigit():
        got.add(tuple(int(n) for n in v.split(":")[-1].split(",")))
    return got


def drawn(scene, want):
    """Which of the tiles have anything drawn under (or over) their middles, backdrop and all."""
    from src.dungeon import live3d
    import glob
    d = np.load(glob.glob("assets/3d/*/" + scene)[0])
    hit = set()
    X = np.array(sorted(want), float) + .5
    for i in sorted({k[1:] for k in d.files if k[0] == "k" and k[1:].isdigit()}):
        if int(d["k" + i]) in (2, 3):
            continue
        T = np.asarray(live3d._part(d, i)[0], float)[:, :3].reshape(-1, 3, 3)
        T = T[(T[:, :, 0].max(1) > X[:, 0].min()) & (T[:, :, 0].min(1) < X[:, 0].max()) & (T[:, :, 2].max(1) > X[:, 1].min()) & (T[:, :, 2].min(1) < X[:, 1].max())]
        a, b, c = T[:, 0], T[:, 1], T[:, 2]
        den = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2])
        ok = abs(den) > 1e-9
        a, b, c, den = a[ok], b[ok], c[ok], den[ok]
        for x, z in X:
            t = (int(x), int(z))
            if t not in hit and len(a):
                u = ((b[:, 2] - c[:, 2]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 2])) / den
                v = ((c[:, 2] - a[:, 2]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 2])) / den
                if ((u >= -.01) & (v >= -.01) & (u + v <= 1.01)).any():
                    hit.add(t)
    return hit


def near(t):
    x, y = t
    return (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)


def shut(art, bad, keep):
    """The bad tiles that can go: a group at a time, where what's left still joins up (scraps of SMALL tiles or fewer with
    nothing on them go too)."""
    free = {(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c not in "c#/"}   # (on foot: no Rock Climb)
    special = keep | {t for t in free if art[t[1]][t[0]] not in OPEN}
    got, st = set(special & free), list(special & free)   # (what you can get to at all; the rest needs nothing)
    while st:
        for q in near(st.pop()):
            if q in free and q not in got:
                got.add(q)
                st.append(q)
    todo, gone = {t for t in bad if t in got and t not in special}, set()
    while todo:
        st = [todo.pop()]
        grp = set(st)
        while st:
            for q in near(st.pop()):
                if q in todo:
                    todo.discard(q)
                    grp.add(q)
                    st.append(q)
        left, parts = free - gone - grp, []
        rim = {q for t in grp for q in near(t) if q in left}
        while rim:
            st = [rim.pop()]
            seen = set(st)
            while st:
                for q in near(st.pop()):
                    if q in left and q not in seen:
                        seen.add(q)
                        st.append(q)
            rim -= seen
            parts.append(seen)
        parts.sort(key=len, reverse=True)
        if all(len(p) <= SMALL and not p & special for p in parts[1:]):
            gone |= grp.union(*parts[1:]) if len(parts) > 1 else grp
    return gone


def main(files):
    maps = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
    out = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    pic = {}
    for k, m in maps.items():
        for n, r in [(k, m)] + [(k + ":" + q, v) for q, v in (m.get("rooms") or {}).items()]:
            f = os.path.basename(str((r.get("roofs") or {}).get("_picture", {}).get("f") if isinstance(r.get("roofs"), dict) else ""))[:-4]
            if "art" in r:
                pic.setdefault(f, []).append((n, r))
    arrive = {}
    for k, m in maps.items():
        for n, r in [(k, m)] + [(k, v) for v in (m.get("rooms") or {}).values()]:
            for s, t in ((r.get("edge_to") or {}) if "art" in r else {}).items():
                x, y = (int(v) for v in s.split(","))
                to = (r.get("exits") or {}).get(r["art"][y][x]) if y < len(r["art"]) and x < len(r["art"][0]) else None
                if to and len(t) == 2:
                    arrive.setdefault(to, set()).add(tuple(t))
    sands = {}
    for f in files:
        for place, (scene, _o, T) in pickle.load(open(f, "rb")).items():
            if scene and scene.startswith("A_"):   # (Alola's beaches: the game's floor kind 6, read as water. Its water always has a glint
                #  sheet (kind 3) over it; "o" on drawn ground with none is dry sand)
                sand = {t for t, (h, c, v) in T.items() if c == "o" and h is not None and v and not any(q[1] == 3 for q in v)
                        and any(abs(q[0] - h) < 1.2 for q in v)}
                if len(sand) >= 12:
                    sands[place] = (scene, sand, T)
            bad = {t for t, (h, c, v) in T.items() if h is not None and c in OPEN and (not v or place.split("#")[0] in OVER and all(abs(q[0] - h) > 3 for q in v))}
            # (a place's own map: the same name, or - a floor, a room - the same picture)
            base = scene[:-4] if scene else ""
            own = [(n, r) for n, r in [(place.split("#")[0], maps.get(place.split("#")[0]))] + pic.get(base, []) + pic.get("A_" + base, [])
                   if r and "art" in r and all(0 <= y < len(r["art"]) and 0 <= x < len(r["art"][y]) and r["art"][y][x] == c for (x, y), (_h, c, _v) in list(T.items())[::37])]
            own = [q for q in own if q[0] == place] or own
            if ":" in place and place.split(":")[0] in maps and place.split(":")[1] in (maps[place.split(":")[0]].get("rooms") or {}):
                own = [(place, maps[place.split(":")[0]]["rooms"][place.split(":")[1]])]
            if not bad or place in LEAVE or place.split("#")[0] in LEAVE:
                continue
            if not own:
                print("no map of its own:", place, scene, len(bad))
                continue
            n, r = own[0]
            if n.split(":")[0].split("#")[0] not in OVER:
                bad -= drawn(scene, bad)
            go = shut(r["art"], bad, named({k: v for k, v in r.items() if k not in ("art", "rooms")}, set()) | arrive.get(n, set()))
            if go:
                print("%s (%s): %d with nothing drawn, %d shut" % (n, place, len(bad), len(go)))
            if go:
                go |= {tuple(int(v) for v in t.split(",")) for t in out.get(n, "").split()}
                out[n] = " ".join("%d,%d" % t for t in sorted(go, key=lambda t: (t[1], t[0])))
    for place, (scene, sand, T) in sands.items():
        n = place[:-2] if place.endswith("#0") else next((n for n, r in pic.get(scene[:-4], []) + pic.get(scene[2:-4], [])), None)
        r = n and (maps[n.split(":")[0]] if ":" not in n else maps[n.split(":")[0]]["rooms"][n.split(":")[1]])
        if not r or any(r["art"][y][x] not in "o." for x, y in sand):
            print("sand, no map of its own:", place, scene, len(sand))
            continue
        print("%s (%s): %d of sand read as water" % (n, place, len(sand)))
        sand |= {tuple(int(v) for v in t.split(",")) for t in out.get("sand " + n, "").split()}
        out["sand " + n] = " ".join("%d,%d" % t for t in sorted(sand, key=lambda t: (t[1], t[0])))
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(dict(sorted(out.items())), indent=1) + "\n")
    print(len(out), "places,", sum(v.count(",") for v in out.values()), "tiles")


if __name__ == "__main__":
    main(sys.argv[1:])
