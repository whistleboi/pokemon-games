"""The same lift as lift_feet.py for whole regions, from the ground sweep's measurements (12-17): every walked tile with nothing
solid drawn within 0.2 of the game's floor and ground within 2.6 over it goes onto that ground, but only where it joins ground
you already stand on (within 1.2 of a tile beside it), so never up onto a lone rock or a cliff's face; not water.
Adds to assets/3d/<region>/_lifted.json; scenes already in it keep theirs (the four in Galar: lift_feet.py writes the file afresh, so run this after it).
  SWEEP=sv_ DUMP=1 bash dev/checks/run.sh live3d_ground      (measure first, without the region's _lifted.json lines)
  python dev/tools/lift_sweep.py paldea=dev/checks/out/dump_sv.pkl alola=... galar=...      (from the game folder)
  REDO=P_INFERNAL_PASS,... python dev/tools/lift_sweep.py paldea=...      (12-17: those scenes worked out again, in place of theirs,
      counting a floor at your feet as hidden when a rock is drawn over it - the land under Infernal Pass's boulders, 2,000 tiles
      the first rule left alone because the land there is drawn, but under the rock)
  SUNK=1 python dev/tools/lift_sweep.py galar=dev/checks/out/dump_sw.pkl ...      (12-17, every region but Paldea: every scene again,
      onto the top of a solid you stand sunk in - a rock, ledge, planter, step - 0.3 to 1.7 over your feet, not where a face
      looking down (a roof's, a bridge's, an awning's underside) is as low; joined as above. Needs a sweep made after 12-17
      (its faces carry which way they look); scenes lifted before keep their lifts and take the new ones on top)"""
import json
import os
import pickle
import sys
REDO = [x for x in os.environ.get("REDO", "").split(",") if x]
SUNK = bool(os.environ.get("SUNK"))
# (SKIP=SCENE:part,... or SCENE:* - what you're meant to stand in, as the water of Wayward Cave's pools: not stood on)
SKIP = {tuple(x.split(":")) for x in os.environ.get("SKIP", "").split(",") if x}
for arg in sys.argv[1:]:
    region, dump = arg.split("=")
    out = "assets/3d/%s/_lifted.json" % region
    have = json.load(open(out, encoding="utf-8")) if os.path.exists(out) else {}
    new, at = {}, {}
    for place, (scene, off, T) in pickle.load(open(dump, "rb")).items():
        key = os.path.splitext(scene)[0]
        if key in have and key not in REDO and not SUNK:
            continue
        if SUNK and ":" in place:   # (a room's tops are its counters, benches and beds: those go on the list, not under your feet)
            continue
        H, want = {t: v[0] for t, v in T.items()}, {}
        if SUNK:
            fl = [y[4] for v in T.values() for y in v[2] if y[3] and abs(y[0] - v[0]) <= .2]
            UP = sum(fl) * 2 >= len(fl)
        for t, v in T.items():
            if SUNK:
                up = [y for y in v[2] if y[3] and v[0] + .3 < y[0] <= v[0] + 1.7]
                if v[1] in "o~xwu\"^v<>N" or not up:   # (nor tall grass you wade in, nor a ledge you hop)
                    continue
                low, dn = min(up), [y for y in up if y[4] != UP]
                wet = len(low) > 5 and low[5][2] > low[5][0] + 50 and low[5][0] < 140   # (a blue top: water drawn over the floor - you wade; snow is paler)
                rim = any((t[0] + a, t[1] + b) not in T for a in (-1, 0, 1) for b in (-1, 0, 1))   # (the walk's edge: a bank, a wall's foot - the list)
                if not wet and not rim and not (dn and min(dn)[0] <= low[0] + .05) and (key, str(low[2])) not in SKIP and (key, "*") not in SKIP:
                    want[t] = low[0]
                continue
            ys = [y[0] for y in v[2] if y[3]]
            up = [y for y in ys if 0.2 < y - v[0] < 2.6]
            if v[1] not in "o~xwu" and up and (key in REDO or min(abs(y - v[0]) for y in ys) > 0.2):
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
        if key in REDO or SUNK:   # (and the ones lifted before stay where the new rule doesn't reach)
            got = {**{tuple(t): h for t, h in have.get(key, [])}, **got}
        if want:
            print("%-32s %5d of %5d buried, %d tiles" % (place, len(got), len(want), len(T)))
    have.update({k: [[list(t), h] for t, h in sorted(v.items())] for k, v in new.items() if v})
    if SUNK:   # (Unova's seasons: one shape, four texture sets - <zone>, _summer, _autumn, _winter - each takes the lifts)
        for k in [k for k in new if new[k]]:
            base = k.rsplit("_", 1)[0] if k.endswith(("_summer", "_autumn", "_winter")) else k
            for sib in (base, base + "_summer", base + "_autumn", base + "_winter"):
                if sib != k and sib not in new and os.path.exists("assets/3d/%s/%s.npz" % (region, sib)):
                    have[sib] = have[k]
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(have, f, separators=(",", ":"))
    print(region, sum(len(v) for v in new.values()), "lifted ->", out, os.path.getsize(out) // 1024, "KB")
