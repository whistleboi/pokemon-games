# The open worlds' scenes worked out ahead (12-19: a step held for the next area took 1-2 s working out its scene from the
# scene file; read ready it's a single read). For each scene in Galar's, Paldea's and Hisui's _world.json, what
# live3d.Scene's prep() and solids() work out, and its far land's plan, goes to assets/3d/<folder>/_ready/<scene>.npz
# (live3d.write_ready; not kept in git - a few GB). A ready file that no longer matches its scene file (exported again,
# _skip.json changed, READY_VERSION raised) is made again; the game also makes a missing one the first time it builds the
# scene. The check that they match: the scene_ready suite.
# Runs inside the checks' harness (it opens the game headless):
#   cat dev/checks/harness_head.py dev/tools/scene_ready.py > <scratch>/ready.py
#   python -X utf8 <scratch>/ready.py <scratch>   [FOLDERS=galar,paldea,hisui] [ONLY=NAME,NAME] [FORCE=1]
import json
import time

from src.dungeon import live3d

g.live3d_headless = True
ONLY = set(filter(None, os.environ.get("ONLY", "").split(",")))
FORCE = os.environ.get("FORCE") == "1"
made = kept = bad = 0
t_all = time.perf_counter()
for folder in os.environ.get("FOLDERS", ",".join(live3d.READY_FOLDERS)).split(","):
    d = os.path.join("assets", "3d", folder)
    W = json.load(open(os.path.join(d, "_world.json"), encoding="utf-8"))
    for name in sorted(W):
        path = os.path.join(d, name + ".npz")
        if (ONLY and name not in ONLY) or not os.path.exists(path):
            continue
        c = (W[name] or {}).get("crop") or (0, 0)
        origin = (int(c[0]), int(c[1]))
        rp = live3d.ready_file(path)
        if not FORCE and live3d.read_ready(path, origin, rp):
            kept += 1
            continue
        if os.path.exists(rp):
            os.remove(rp)
        t = time.perf_counter()
        sc = live3d.Scene(path, origin, stream=True)
        while not sc.step(0.05):
            pass
        for _ in range(1200):   # (written on a scene worker)
            if os.path.exists(rp):
                break
            time.sleep(0.05)
        ok = bool(live3d.read_ready(path, origin, rp))
        made += ok
        bad += not ok
        print("%s %-28s %s  %.1f s  %.0f MB" % (folder, name, "ready" if ok else "NOT MADE", time.perf_counter() - t,
                                               os.path.getsize(rp) / 2 ** 20 if os.path.exists(rp) else 0))
        sc.release() if hasattr(sc, "release") else None
        live3d._NPZ.clear()
print("made %d, already ready %d, failed %d (%.0f s)" % (made, kept, bad, time.perf_counter() - t_all))
print("##### %d failures" % bad)
