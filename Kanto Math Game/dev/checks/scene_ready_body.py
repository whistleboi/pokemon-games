# Scenes worked out ahead (12-19, Systems 2 - the hub: "a hold is only reading a file"): live3d's ready files
# (assets/3d/<folder>/_ready/, made by dev/tools/scene_ready.py or by the game the first time it builds a scene) hold
# exactly what the scene file works out to, a scene built from one is the scene built from the file, and every ready file
# on disk still matches its scene file (one that doesn't is never read).
#   bash dev/checks/run.sh scene_ready
import json
import sys
import time

import numpy as np
from src.dungeon import live3d

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True
SAMPLE = {"paldea": ("P_AREA_ONE_ROAD", "P_MESAGOZA_PLAZA"), "galar": ("G_ROUTE_2", "G_WEDGEHURST"),
          "hisui": ("L_GRUELING_GROVE", "L_JUBILIFE_VILLAGE")}   # (a route and a town each: the biggest of the trial's)


def world(folder):
    return json.load(open(os.path.join("assets", "3d", folder, "_world.json"), encoding="utf-8"))


def build(path, origin):
    sc = live3d.Scene(path, origin, stream=True)
    while not sc.step(0.05):
        pass
    return sc


def same(a, b):
    if a is None or b is None:
        return a is None and b is None
    a, b = np.asarray(a), np.asarray(b)
    return a.dtype == b.dtype and a.shape == b.shape and np.array_equal(a, b)


def scene_state(sc):
    """What prep() and solids() leave on a scene, card objects aside."""
    out = {"lo": sc.lo, "hi": sc.hi, "flat": sc._flat, "solid3": sc._solid3, "box0": sc._solid_box[0], "box1": sc._solid_box[1],
           "parts": [(k, t.size, t.components) for k, t, _v in sc.parts]}
    for a in live3d.READY_LISTS:
        v = sc.__dict__.get(a)
        out[a] = np.concatenate(v) if v else None
    return out


for folder, names in SAMPLE.items():
    W = world(folder)
    for name in names:
        path = os.path.join("assets", "3d", folder, name + ".npz")
        c = (W.get(name) or {}).get("crop") or (0, 0)
        origin = (int(c[0]), int(c[1]))
        rp = live3d.ready_file(path)
        print("%s %s:" % (folder, name))
        if os.path.exists(rp):
            os.remove(rp)
        saved = {}
        w0 = live3d.write_ready

        def _w(*a):   # (what the build hands to the writer, kept to compare against)
            saved["a"] = a
            w0(*a)
        live3d.write_ready = _w
        live3d._NPZ.clear()
        src = build(path, origin)
        for _ in range(1200):
            if os.path.exists(rp):
                break
            time.sleep(0.05)
        live3d.write_ready = w0
        check(os.path.exists(rp) and "a" in saved, "built from its scene file, the ready file is saved")
        if "a" not in saved:
            continue
        _p, _o, _rp, made, lo, hi, lists, flat, solid3, box, grid = saved["a"][:11]
        far = saved["a"][11] if len(saved["a"]) > 11 else None
        r = live3d.read_ready(path, origin, rp)
        check(bool(r), "the ready file reads back and matches its scene file's signature")
        if not r:
            continue
        check(len(r["made"]) == len(made) and all(
            m[0] == n[0] and m[1] == n[1] and m[5:] == n[5:] and same(m[2], n[2]) and same(m[3], n[3]) and same(m[4], n[4])
            for m, n in zip(made, r["made"])), "every part's picture, corners and colours exactly as worked out (%d parts)" % len(made))
        check(same(lo, r["lo"]) and same(hi, r["hi"]) and same(flat, r["flat"]) and same(solid3, r["solid3"])
              and same(box[0], r["box"][0]) and same(box[1], r["box"][1]), "its bounds, ground and camera walls the same")
        check(all(len(lists[a]) == len(r["lists"].get(a, ())) and all(same(x, y) for x, y in zip(lists[a], r["lists"][a]))
                  for a in lists), "its water, swim and step sheets the same (%s)" % sorted(lists))
        g2 = r["grid"]
        check(grid is None or (g2 is not None and set(grid) == set(g2) and all(np.array_equal(grid[k], g2[k]) for k in grid)),
              "its wall grid the same (%d cells)" % len(grid or {}))
        check((far is None) == (r["far"] is None) and (far is None or all(
            (same(far[k], r["far"][k]) if k in live3d.FAR_KEYS else far[k] == r["far"][k]) for k in far)),
              "its far land's plan the same%s" % ("" if far is not None else " (none)"))
        a = scene_state(src)
        src.release()
        live3d._NPZ.clear()
        t = time.perf_counter()
        rd = build(path, origin)
        took = time.perf_counter() - t
        b = scene_state(rd)
        check(all((same(a[k], b[k]) if k != "parts" else a[k] == b[k]) for k in a),
              "a scene built from the ready file is the one built from its scene file (%.2f s)" % took)
        check(rd.__dict__.get("_solid_grid") is not None or not len(rd._solid3), "and has its wall grid at once")
        rd.release()

print("a ready file out of date: never used, the scene whole all the same, the file made again:")
_path, _org = os.path.join("assets", "3d", "hisui", "L_GRUELING_GROVE.npz"), (0, 0)
_c = (world("hisui").get("L_GRUELING_GROVE") or {}).get("crop") or (0, 0)
_org = (int(_c[0]), int(_c[1]))
_rp = live3d.ready_file(_path)
live3d._NPZ.clear()
_good = build(_path, _org)
_want = scene_state(_good)
_good.release()
_z = live3d._load_arrays(_rp)
_z["sig"] = np.frombuffer(b"an older export", np.uint8)
live3d._save_arrays(_rp, _z)
live3d._NPZ.clear()
_old = build(_path, _org)
_got = scene_state(_old)
check(len(_want["parts"]) > 0 and all((same(_want[k], _got[k]) if k != "parts" else _want[k] == _got[k]) for k in _want),
      "the scene is whole (%d parts of %d)" % (len(_got["parts"]), len(_want["parts"])))
for _ in range(1200):
    if live3d.read_ready(_path, _org, _rp):
        break
    time.sleep(0.05)
check(bool(live3d.read_ready(_path, _org, _rp)), "and its ready file made again")
_old.release()

print("a scene file changed inside, its size the same, is noticed:")
_t = os.path.join(os.environ.get("TEMP", "."), "scene_ready_mark_%d.npz" % os.getpid())
np.savez(_t, v0=np.zeros(50, "f4"))
_m0 = live3d._zip_mark(_t)
np.savez(_t, v0=np.ones(50, "f4"))
_m1 = live3d._zip_mark(_t)
os.remove(_t)
check(_m0[0] == _m1[0] and _m0 != _m1, "same size, different mark")

print("the mini-map's kept ground (every map, 12-20) is the one painted tile by tile:")
import random as _rnd
from src.dungeon import core as _core
from src.states.overworld import dungeon as _dn


class _Mini:
    _mini_ground = _dn.DungeonState._mini_ground


def _by_tile(f, s):
    pic = pygame.Surface((f.w * s, f.h * s), pygame.SRCALPHA)
    pic.fill((150, 190, 230, 0))
    for x, y in f.seen:
        if f.walkable(x, y):
            pic.fill((150, 190, 230), (x * s, y * s, s, s))
    return pic


def _like(m, f, s):
    return pygame.image.tobytes(m._mini_ground(f, s), "RGBA") == pygame.image.tobytes(_by_tile(f, s), "RGBA")


_r = _rnd.Random(20)
for s in (1, 3):
    f = _core.Floor(90, 70)
    for y in range(f.h):
        for x in range(f.w):
            f.tiles[y][x] = _r.choice((_core.WALL, _core.WATER, _core.FLOOR, _core.GRASS))
    every = [(x, y) for y in range(f.h) for x in range(f.w)]
    m = _Mini()
    f.seen = set(_r.sample(every, 40))
    ok = [_like(m, f, s)]   # (a few seen)
    f.seen |= set(_r.sample(every, 4000))
    ok.append(_like(m, f, s))   # (many at once)
    f.seen = set(every)
    ok.append(_like(m, f, s))   # (all of it)
    for x, y in _r.sample(every, 60):
        f.tiles[y][x] = _core.FLOOR if not f.walkable(x, y) else _core.WALL
    ok.append(_like(m, f, s))   # (gates opened and shut)
    f.seen = set(_r.sample(every, 30))
    ok.append(_like(m, f, s))   # (forgotten again)
    check(all(ok), "%d px a tile: a few seen, many, all, gates changed, forgotten %s" % (s, ok))

print("the threads working ahead and the frame (src/core/pace.py, 12-20):")
import threading as _thr
from src.core import pace as _pace
_ts = []
for _ in range(20):
    t = time.perf_counter()
    _pace.wait(_thr.Event(), 0.005)
    _ts.append((time.perf_counter() - t) * 1000)
check(sorted(_ts)[10] < 9, "a 5 ms wait on a worker takes about that, not a 15 ms tick (%.1f ms)" % sorted(_ts)[10])
_md = os.path.join(os.environ.get("TEMP", "."), "scene_ready_mod_%d" % os.getpid())
os.makedirs(_md, exist_ok=True)
_mn = "pm_slow_import_%d" % os.getpid()
open(os.path.join(_md, _mn + ".py"), "w").write("def f():\n    pass\nfor _ in range(200000):\n    f()\n")
sys.path.insert(0, _md)
_pace.busy(True)   # (a frame being worked out all the while: a thread that paused in the import would take seconds)
t = time.perf_counter()
_w = _pace.spawn(lambda: __import__(_mn))
_w.join(30)
_im = time.perf_counter() - t
_pace.busy(False)
sys.path.remove(_md)
__import__("shutil").rmtree(_md, ignore_errors=True)
check(_mn in sys.modules and _im < 1.5, "a worker never pauses in the middle of an import, its lock held (%.2f s)" % _im)

print("every ready file on disk still matches its scene file:")
stale = []
n = 0
for folder in live3d.READY_FOLDERS:
    d = os.path.join("assets", "3d", folder, live3d.READY_DIR)
    if not os.path.isdir(d):
        continue
    W = world(folder)
    for f in sorted(os.listdir(d)):
        if not f.endswith(".npz"):
            continue
        name = f[:-4]
        if name not in W:   # (a room's: built where it's entered, its own origin)
            continue
        n += 1
        c = (W.get(name) or {}).get("crop") or (0, 0)
        path = os.path.join("assets", "3d", folder, f)
        try:
            z = live3d._load_arrays(os.path.join(d, f))
            ok = os.path.exists(path) and z["sig"].tobytes().decode("utf-8") == live3d.ready_sig(path, (int(c[0]), int(c[1])))
        except Exception:
            ok = False
        if not ok:
            stale.append(folder + "/" + name)
check(not stale, "%d ready files, all up to date (out of date - made again on use: %s)" % (n, ", ".join(stale[:6])))
print("##### %d failures" % len(fails))
