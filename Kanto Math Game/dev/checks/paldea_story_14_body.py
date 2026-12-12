# Paldea's walked story, part 14 (12-08): batch 8's story - the Glaseado Gym's test: sign up, the Snow Slope Run too slow and then in time, the goal's prize. From part 13's save.
# Maps: dev/builders/town_maps/paldea.py ("Batch 8 story"); events src/world/story_events.py; the run's clock
# src/world/paldea_story.py ("slope"). Helpers: dev/checks/paldea_b8_lib.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_14
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
import time as _tm14
_t0 = [_tm14.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm14.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm14.time()




_gs_from = gs_load_save(13)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())


print("49) the Glaseado Gym: sign up, the Snow Slope Run (too slow, then in time), the goal's prize")
heal()
t = town(GL, (8, 10), room="gym"); settle(60)
check(talk(t, "Receptionist") and flags.get("pd_slope_signup") and "90 seconds" in heard(), f"the lobby signs you up {said[:2]}")
check(talk(t, "Nemona") and not flags.get("pd_grusha") and "no battle" in heard().lower(), f"Nemona watches, no battle {said[-1:]}")
from src.world import slope_run as _sr
from src.states.overworld import PlayState as _PS14
_hadr = getattr(g, "dungeon_routes", False)


t, k = go_to(GL, "Gym Staff")
said.clear()
check(k is not None and talk(t, "Gym Staff") and "every gate you miss adds 5" in heard(), f"the staff explains the run ({k}) {said[-2:]}")
pv14 = until(("SlopePreviewState",), 300)
check(type(pv14).__name__ == "SlopePreviewState" and len(pv14.course["gates"]) == 17, "a look at the course first: 17 gates")
g.dungeon_routes = True


def ride(key, miss=(), slow=0.0):
    """Ride the course: gate to gate (but those in miss), then the goal. The state, and the run's record just before the goal."""
    pv = until(("SlopePreviewState",), 300)
    pv.draw(); pv.pick(True); settle(5)
    st, r = g.current_state, flags.get(_sr.RUN)
    if type(st).__name__ != "DungeonState" or not r:
        return st, None
    c, r["wait"] = _sr.course(key), 0.0
    r["t"] += slow
    for j, (gx, gy, nx, ny, half) in enumerate(c["gates"]):
        off = 4.0 if j in miss else 0.0
        for s in (-2, 2):
            p = (round(gx + nx * s - ny * off), round(gy + ny * s + nx * off))
            a, b = getattr(st, "_slope_p", None) or p, p
            st.run.player = st._slope_p = p
            if s == 2:
                _sr.pass_gates(r, c, a, b)
    last = dict(r)
    st.run.player = st._slope_p = tuple(int(round(v)) for v in c["goal"])
    st.dialogue_box.visible = False
    st.mode = "MAP"
    _sr.tick(st); settle(300)
    return st, last


st, r = ride("gym", slow=100.0)
check(r and r["next"] == 17 and r["missed"] == 0, f"every gate ridden through ({r})")
check(not flags.get("pd_slope") and not flags.get(_sr.RUN) and "too slow" in heard().lower(), f"too slow: try again {said[-3:]}")
said.clear(); _sr.look_over(g, g.current_state, "gym")
st, r = ride("gym", miss=(2, 3), slow=40.0)
check(r and r["missed"] == 2 and 50 <= _sr.total(r) <= 60, f"two gates missed: +10 seconds ({r and round(_sr.total(r), 1)})")
check(flags.get("pd_slope") and not flags.get(_sr.RUN) and "in time" in heard().lower() and "2 gates missed" in heard(), f"in time: the test passed {said[:2]}")
_s0 = getattr(g.current_state, "run", None)
check(story.current_area_key == GL and _s0 is not None and list(_s0.player) == _sr.back_up(), f"back up at the top ({_s0 and _s0.player})")
check(_sr.open_courses(story) == [], "the three courses open after Grusha")
# the clock: only while you ride; saved with the game; off the map ends the run
said.clear(); _sr.look_over(g, g.current_state, "gym"); until(("SlopePreviewState",), 100).pick(True); settle(5)
st, r = g.current_state, flags[_sr.RUN]
r["wait"] = 0.0; st._slope_at = None; settle(5); r["t"] = 12.0
_kept = json.loads(json.dumps(r)); flags[_sr.RUN] = _kept
g.arrive_floor = (GL, 0, list(st.run.player)); g.change_state(_PS14(g)); settle(10)
check(_sr.on(g.current_state) is _kept and 12.0 <= _kept["t"] < 20.0, f"the clock goes on from where it was after a reload ({_kept['t']:.1f})")
check(_sr.sprites(g.current_state) and _sr.on(g.current_state)["next"] == 0, "the gates stand on the course")
g.current_state.area_key, _ak = "PALDEA_MEDALI", g.current_state.area_key
_sr.tick(g.current_state); g.current_state.area_key = _ak
check(_sr.RUN not in flags, "off the map: the run's over")
# after Grusha: the three courses, one opening the next, with their prizes
_was_g = flags.get("pd_grusha"); flags["pd_grusha"] = True
for key, first, again, gates in (("powder", "NEVER_MELT_ICE", "SODA_POP", 17), ("blizzard", "ICE_STONE", "CARBOS", 12), ("sheer", "COMET_SHARD", "CARBOS", 33)):
    check(_sr.open_courses(story)[-1] == key, f"open now: {_sr.open_courses(story)}")
    for prize in ((first, again) if key == "powder" else (first,)):
        had = story.inventory.get(prize, 0)
        said.clear(); _sr.look_over(g, g.current_state, key)
        st, r = ride(key, slow=60.0)
        check(r and r["next"] == gates and story.inventory.get(prize, 0) == had + 1, f"{key}: {gates} gates, {prize} {said[-2:]} ({r})")
_gl = _sr.course("sheer")["glalie"]
_rr = {"key": "sheer", "t": 0.0}
check(len(_gl) == 9 and _sr.glalie(_rr, _sr.course("sheer"))[0] != _sr.glalie(dict(_rr, t=1.5), _sr.course("sheer"))[0], "nine Glalie slide across the Sheer Cold Course")
check(set(flags[_sr.BEST]) == {"powder", "blizzard", "sheer"}, f"your best times are kept ({flags[_sr.BEST]})")
flags["pd_grusha"] = _was_g
if not _was_g:
    flags.pop("pd_grusha", None)
g.dungeon_routes = _hadr
shot("p39_slope")
lap("the Snow Slope Run")
gs_write_save(14)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
