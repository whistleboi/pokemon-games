# Paldea locked down (12-17, Systems 2 - Jordan: "lock down the height leveling, water levels, cliffs, etc. for paldea maps so we
# have all that data before doing" a seamless open world): every Paldea, Kitakami and Terarium scene's water, cliffs and seams,
# measured by dev/tools/paldea_lockdown.py from the files the game walks (each scene's stored heights, its water, our walk grids,
# paldea_geo's places in the world). Each count is held at dev/checks/paldea_lockdown_locked.json: a rise fails, a drop is
# reported (lock it in with LOCK=1). The report and its ground sweep: kanto_handoff/paldea_check/paldea_lockdown.md.
#   bash dev/checks/run.sh paldea_lockdown           LOCK=1 bash dev/checks/run.sh paldea_lockdown   (after a fix)
import importlib.util
import json
import os
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


spec = importlib.util.spec_from_file_location("paldea_lockdown", "dev/tools/paldea_lockdown.py")
PL = importlib.util.module_from_spec(spec)
spec.loader.exec_module(PL)
rep, seams = PL.measure(sweep=False, log=lambda *_a: None)

KINDS = ("swim_dry", "swim_off", "under_water", "wade", "cliff_walk", "shut_by_us", "opened_by_us", "nofloor")
now = {}
for n, r in rep.items():
    if r.get("error"):
        now["%s.error" % n] = 1
        continue
    for k in KINDS:
        now["%s.%s" % (n, k)] = int(r["counts"].get(k, 0))
    now["%s.sea_level" % n] = 0 if r.get("sea_level", True) else 1
for k, v in seams.items():
    for f in (("step", "gap", "water", "open_in_both") if "|" in k else ("n_step", "n_far")):
        now["%s.%s" % (k, f)] = int(v.get(f, 0))
LOCKED = "dev/checks/paldea_lockdown_locked.json"
if os.environ.get("LOCK"):
    json.dump(dict(sorted(now.items())), open(LOCKED, "w", encoding="utf-8"), indent=0)
    print("   locked %d numbers" % len(now))
held = json.load(open(LOCKED, encoding="utf-8"))

print("every scene measured:")
check(len(rep) >= 92 and not [n for n in rep if rep[n].get("error")], "%d outdoor scenes, each its walk grid the scene's size (%s)" % (len(rep), [n for n in rep if rep[n].get("error")]))
check(all(rep[n].get("sea_level", True) for n in rep), "the mainland's sea at Scarlet's 27 m in every scene (%s)" % [n for n in rep if not rep[n].get("sea_level", True)])
for group, keys in (("water: swum where none is drawn, off the water, under it, wading", ("swim_dry", "swim_off", "under_water", "wade")),
                    ("cliffs: walked off 4 m+, the export's grid shut or opened by hand", ("cliff_walk", "shut_by_us", "opened_by_us", "nofloor")),
                    ("seams: steps, ground gaps, water at two heights, ground open twice", ("step", "gap", "water", "open_in_both")),
                    ("crossings: landing at another height or another spot", ("n_step", "n_far"))):
    print(group + ":")
    mine = {k: v for k, v in now.items() if k.rsplit(".", 1)[1] in keys}
    up = {k: (held.get(k, 0), v) for k, v in mine.items() if v > held.get(k, 0)}
    down = {k: (held[k], v) for k, v in mine.items() if k in held and v < held[k]}
    check(not up, "none rose: %d numbers, %d tiles now (%s)" % (len(mine), sum(mine.values()), dict(list(up.items())[:8])))
    if down:
        print("      lower than locked (LOCK=1 to keep): %s" % dict(list(down.items())[:8]))
print("##### %d failures" % len(fails))
