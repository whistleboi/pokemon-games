"""The same lift as lift_feet.py for whole regions, from the ground sweep's measurements (12-17): every walked tile with nothing
solid drawn within 0.2 of the game's floor and ground within 2.6 over it goes onto that ground, but only where it joins ground
you already stand on (within 1.2 of a tile beside it), so never up onto a lone rock or a cliff's face; not water.
Adds to assets/3d/<region>/_lifted.json; scenes already in it keep theirs (the four in Galar: lift_feet.py writes the file afresh, so run this after it).
  SWEEP=sv_ DUMP=1 bash dev/checks/run.sh live3d_ground      (measure first, without the region's _lifted.json lines)
  python dev/tools/lift_sweep.py paldea=dev/checks/out/dump_sv.pkl alola=... galar=...      (from the game folder)
  REDO=P_INFERNAL_PASS,... python dev/tools/lift_sweep.py paldea=...      (12-17: those scenes worked out again, in place of theirs,
      by the covered rule below; the tiles they had lifted stay where the new rule doesn't reach)
The covered rule (12-17, Infernal Pass's boulders: the land under a rock is drawn too, so the first rule left 2,000 tiles with the
legs inside the rock): land at your feet counts as hidden when something solid is drawn 0.2 to 1.7 over it, and you go up onto
it only where it rises gently out of the ground - each step from ground you stand on 0.6 or less. A rock rises out of the land;
a walk-under roof doesn't: an awning, a bridge, an arch, a tunnel's roof, a market stall's top start at their full height, so
you stay under them. Never indoors (a room's tables and counters), never onto see-through things (mist, leaves, glass), never onto water (a sea, lake or river sheet over
shallows: the sweep marks it, from live3d's own water test - Systems found 10,000 tiles on it, 12-17), and never onto a model
only a few tiles would stand on (under 10 in the place: a stall's counter, a hedge, a building's step).
Checked by the lift_sweep_rules suite."""
import json
import os
import pickle
import sys

REDO = [x for x in os.environ.get("REDO", "").split(",") if x]
STEP, STEP_COVERED, TOP_COVERED, FEW_COVERED = 1.2, 0.6, 1.7, 10


def lift(T, covered=False, indoor=False):
    """{tile: height} to lift, for one place's sweep measurements T {tile: (height, char, [(y, kind, part, solid, water), ...])}.
    covered: the covered rule (land under a rock counts as hidden); indoor: the scene is a room (nothing lifted by it)."""
    if covered and indoor:
        return {}, {}
    H, want, part = {t: v[0] for t, v in T.items()}, {}, {}
    if covered and any(len(y) < 5 for v in T.values() for y in v[2]):
        raise SystemExit("lift_sweep: this sweep doesn't mark water (made before 12-17) - sweep again")
    for t, v in T.items():
        ys = [y[0] for y in v[2] if y[3] and not (covered and y[4])]
        up = [y for y in ys if 0.2 < y - v[0] < (TOP_COVERED if covered else 2.6)]
        if v[1] not in "o~xwu" and up and (covered or min(abs(y - v[0]) for y in ys) > 0.2):
            want[t] = min(up)
            part[t] = next((y[2] for y in v[2] if y[3] and y[0] == want[t] and not (covered and y[4])), None)
    step = STEP_COVERED if covered else STEP
    got = {}
    todo = [t for t in T if t not in want]
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if q in want and q not in got and abs(want[q] - got.get((x, y), H[(x, y)])) <= step:
                got[q] = round(want[q], 3)
                todo.append(q)
    if covered:   # (a model only a few tiles stand on: a prop, not ground)
        n = {}
        for t in got:
            n[part[t]] = n.get(part[t], 0) + 1
        got = {t: h for t, h in got.items() if n[part[t]] >= FEW_COVERED}
    return got, want


def is_indoor(region, scene):
    import numpy as np
    p = "assets/3d/%s/%s" % (region, scene)
    if not os.path.exists(p):
        return False
    d = np.load(p)
    return bool(d["indoor"]) if "indoor" in d.files else False


def main(args):
    for arg in args:
        region, dump = arg.split("=")
        out = "assets/3d/%s/_lifted.json" % region
        have = json.load(open(out, encoding="utf-8")) if os.path.exists(out) else {}
        new, at = {}, {}
        for place, (scene, off, T) in pickle.load(open(dump, "rb")).items():
            key = os.path.splitext(scene)[0]
            if (key in have or REDO) and key not in REDO:   # (with REDO: only those scenes, so a lane touches its own keys)
                continue
            redo = key in REDO
            got, want = lift(T, covered=redo, indoor=redo and (is_indoor(region, scene) or ":" in place))   # (a town's room: only Paldea's scenes carry the flag - Systems 12-17)
            if redo and region != "paldea":   # (Systems 12-17: not on the walk's outer row - a bank, a cliff's foot, the map's corner:
                got = {t: h for t, h in got.items() if all((t[0] + a, t[1] + b) in T for a in (-1, 0, 1) for b in (-1, 0, 1))}   #  the Isle of Armor's put you behind the bank)
            if redo:   # (and the ones lifted before stay where the new rule doesn't reach)
                got = {**{tuple(t): h for t, h in have.get(key, [])}, **got}
            if at.setdefault(key, (place, off)) != (place, off):   # (one scene, two places: only lifts both agree on)
                got = {t: h for t, h in got.items() if new.get(key, {}).get(t) == h} if at[key][1] == off else {}
            new[key] = got
            if want:
                print("%-32s %5d of %5d buried, %d tiles" % (place, len(got), len(want), len(T)))
        have.update({k: [[list(t), h] for t, h in sorted(v.items())] for k, v in new.items() if v})
        for k in [k for k in REDO if k in new and not new[k]]:
            have.pop(k, None)
        for k in [k for k in new if new[k] and k in REDO]:   # (Unova's seasons: one shape, four texture sets - each takes the lifts)
            base = k.rsplit("_", 1)[0] if k.endswith(("_summer", "_autumn", "_winter")) else k
            for sib in (base, base + "_summer", base + "_autumn", base + "_winter"):
                if sib != k and sib not in new and os.path.exists("assets/3d/%s/%s.npz" % (region, sib)):
                    have[sib] = have[k]
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(have, f, separators=(",", ":"))
        print(region, sum(len(v) for v in new.values()), "lifted ->", out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main(sys.argv[1:])
