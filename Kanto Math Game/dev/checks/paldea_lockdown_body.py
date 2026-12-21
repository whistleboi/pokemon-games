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
DROPS = PL.drops()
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

# (12-18, Jordan on the crossings held a cliff apart: "Drop down, can't climb") - each is a one-way drop in
# assets/3d/paldea/_cliffs.json "_seams", from the high side down as the heights fall now; src/world/cliff_drops.py
print("held crossings: one-way drops")
n_drop = sum(v.get("n_drop", 0) for k, v in seams.items() if ">" in k)
n_pass = sum(v.get("n_pass", 0) for k, v in seams.items() if ">" in k)
n_step = sum(v.get("n_step", 0) for k, v in seams.items() if ">" in k)
check(n_step == 0 and n_drop >= 1800 and len(PL.STEPS) == n_drop + n_pass,
      "every crossing a step or more apart is a drop the way it falls (%d, %d listed) or the only way between two maps, "
      "held open (%d crossings, %d pairs); %d neither (%s)"
      % (n_drop, len(DROPS), n_pass, len(PL.PASSES), n_step, [k for k, v in seams.items() if v.get("n_step")][:4]))
steps = {tuple(r[:6]) for r in PL.STEPS}
check(DROPS <= steps and not DROPS & {s for s in steps if (s[3], s[0]) in PL.PASSES},
      "the drop list is the measure's, none of it on a held passage (%d)" % len(DROPS))

from src.states.overworld import PlayState   # noqa: E402
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
story.starting_region = "PALDEA"
story.story_flags.update(paldea_version="SCARLET")
story.story_flags.pop("pd_ride_climb", None)
HI, LO = "PALDEA_WEST_TWO", "PALDEA_ASADO_DESERT"


def on(area, last, at):
    story.current_area_key, story.last_area_key = area, last
    story.story_flags["visited_" + area] = True
    g.walk_town_pos = None
    g.change_state(PlayState(g))
    for _ in range(3):
        g.current_state.update()
    st = g.current_state
    st.run.player = list(at) if isinstance(st.run.player, list) else tuple(at)
    return st


def walk(st, dx, dy, n=400):
    """One step; then frames till the next map is up (the area change's wipe first), or n frames on the same map."""
    here = story.current_area_key
    st.step(dx, dy)
    for _ in range(n):
        s = g.current_state
        if getattr(s, "dialogue_box", None) is not None and s.dialogue_box.visible:
            s.dialogue_box.advance()
        s.update()
        if story.current_area_key != here and getattr(g.current_state, "run", None) is not None:
            break
    return g.current_state


cl = PL.json.load(open(PL.DROPS_FILE, encoding="utf-8"))["_seams"]
row = next((r for r in cl if r[0] == HI and r[3] == LO and (r[1], r[2]) == (353, 148)), None)
check(row is not None and row[6] > 4, "West Two (353, 148) over Asado Desert (343, 13): %s m, a drop" % (row and row[6]))
try:
    st = walk(on(HI, LO, (353, 147)), 0, 1)
    check(story.current_area_key == LO and tuple(st.run.player) in {(343, 13), (343, 14)},
          "from West Two's high edge you hop down into Asado Desert (now %s at %s)" % (story.current_area_key, tuple(st.run.player)))
    st = on(LO, HI, (343, 14))
    st = walk(st, 0, -1)
    check(story.current_area_key == LO and g.current_state is st and tuple(st.run.player) == (343, 14),
          "from Asado Desert below, the way up is shut: still in %s at %s" % (story.current_area_key, tuple(st.run.player)))
    story.story_flags["pd_ride_climb"] = True
    from src.world import hms
    if hms.usable(story, "HM_ROCK_CLIMB"):
        st = walk(on(LO, HI, (343, 14)), 0, -1)
        check(story.current_area_key == HI, "on a ride that climbs (pd_ride_climb), the way up opens (now %s)" % story.current_area_key)
    story.story_flags.pop("pd_ride_climb", None)
except Exception as e:
    import traceback; traceback.print_exc()
    check(False, "walking the West Two / Asado Desert drop: %s %s" % (type(e).__name__, e))
print("##### %d failures" % len(fails))
