"""The same lift as lift_feet.py for whole regions, from the ground sweep's measurements (12-17): every walked tile with nothing
solid drawn within 0.2 of the game's floor and ground within 2.6 over it goes onto that ground, but only where it joins ground
you already stand on (within 1.2 of a tile beside it), so never up onto a lone rock or a cliff's face; not water.
Adds to assets/3d/<region>/_lifted.json; scenes already in it keep theirs (the four in Galar: lift_feet.py writes the file afresh, so run this after it).
  SWEEP=sv_ DUMP=1 bash dev/checks/run.sh live3d_ground      (measure first, without the region's _lifted.json lines)
  python dev/tools/lift_sweep.py paldea=dev/checks/out/dump_sv.pkl alola=... galar=...      (from the game folder)"""
import json
import os
import pickle
import sys
for arg in sys.argv[1:]:
    region, dump = arg.split("=")
    out = "assets/3d/%s/_lifted.json" % region
    have = json.load(open(out, encoding="utf-8")) if os.path.exists(out) else {}
    new, at = {}, {}
    for place, (scene, off, T) in pickle.load(open(dump, "rb")).items():
        key = os.path.splitext(scene)[0]
        if key in have:
            continue
        H, want = {t: v[0] for t, v in T.items()}, {}
        for t, v in T.items():
            ys = [y[0] for y in v[2] if y[3]]
            up = [y for y in ys if 0.2 < y - v[0] < 2.6]
            if v[1] not in "o~xwu" and up and min(abs(y - v[0]) for y in ys) > 0.2:
                want[t] = min(up)
        got = {}
        todo = [t for t in T if t not in want]
        while todo:
            x, y = todo.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in want and q not in got and abs(want[q] - got.get((x, y), H[(x, y)])) <= 1.2:
                    got[q] = round(want[q], 3)
                    todo.append(q)
        if at.setdefault(key, (place, off)) != (place, off):   # (one scene, two places: only lifts both agree on)
            got = {t: h for t, h in got.items() if new.get(key, {}).get(t) == h} if at[key][1] == off else {}
        new[key] = got
        if want:
            print("%-32s %5d of %5d buried, %d tiles" % (place, len(got), len(want), len(T)))
    have.update({k: [[list(t), h] for t, h in sorted(v.items())] for k, v in new.items() if v})
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(have, f, separators=(",", ":"))
    print(region, sum(len(v) for v in new.values()), "lifted ->", out, os.path.getsize(out) // 1024, "KB")
