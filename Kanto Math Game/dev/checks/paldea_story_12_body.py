# Paldea's walked story, part 12 (12-08): batch 7's Team Star bases - the Ruchbah base (the Fairy crew's Star Barrage,
# Ortega, his Starmobile) and the Caph base (the Fighting crew's, Eri, hers). From part 11's save.
# Maps: dev/builders/town_maps/paldea.py ("Batch 7 story"); events src/world/story_events.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_12
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
import time as _tm12
_t0 = [_tm12.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm12.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm12.time()


_gs_from = gs_load_save(11)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)


def spot_of(st, label):
    """Where someone stands on the map (shown now or not)."""
    return next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("text") == label), None)


def beside(st, at):
    return next(((at[0] + dx, at[1] + dy) for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1), (0, 2), (2, 0))
                 if st._open((at[0] + dx, at[1] + dy))), at)


def no_evolve(n=300):
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ == "EvolutionState":
            st.evolve_no()
        settle(1)


def heal():
    for p in story.player_team:
        if p:
            p.current_hp = p.get_max_hp()


def battle(want, n=900):
    cur = until(BATTLES, n)
    check(type(cur).__name__ in BATTLES and team_of(cur) == want, f"battle {want} ({type(cur).__name__} {team_of(cur)}) {said[-2:]}")
    if type(cur).__name__ in BATTLES:
        win(cur)
    no_evolve()
    return cur


def tera_of(cur, pid):
    _b = getattr(cur, "next_state", None) or cur
    return [p.tera_type for p in (getattr(_b, "opponent_team", None) or []) if int(p.id) == pid and getattr(p, "_story_tera", False)]


def run_barrage(n=40000):
    """Play the Star Barrage: every math problem answered right, till it's over."""
    for _ in range(n):
        st = g.current_state
        sw = getattr(st, "_sw", None)
        if sw and sw["phase"] == "ASK" and not st._wu_talking():
            st._sw_answer(st.options.index(st.correct_ans))
        settle(1)
        if not getattr(st, "_barrage", None) and not getattr(st, "_sw", None) and not getattr(st, "_wu", None) and st.mode == "MAP":
            return True
    return False


def open_tile(area):
    return next((x, y) for y, r in enumerate(_tm[area]["art"]) for x, c in enumerate(r) if c == ".")


def base(area, boss, team, star_lv, tera, flag1, flag, tm, label, lp_flag, lp):
    heal()
    t = town(area, open_tile(area)); settle(60)
    gr = spot_of(t, "Team Star Grunt")
    t = town(area, beside(t, gr)); settle(60)
    said.clear(); t._talk(gr); settle(200)
    t = g.current_state
    left = t.barrage_left() if hasattr(t, "barrage_left") else None
    check(left is not None and left[1] == 30 and left[2] > 590, f"{label}: the Star Barrage, 30, ten minutes ({left}) {said[:2]}")
    ok = run_barrage()
    no_evolve(100)
    heal()
    t = g.current_state
    at = spot_of(t, boss)
    check(ok and at is not None, f"{label}: Star Barrage cleared, {boss} at {at} {said[-2:]}")
    z = next(sc["trigger"]["zone"] for sc in _tm[area]["scenes"] if flag1 in str(sc.get("condition")))   # (the boss's scene: Scarlet's trigger spot)
    zc = ((z[0] + z[2]) // 2, (z[1] + z[3]) // 2)
    inz = min(((x, y) for y in range(z[1], z[3] + 1) for x in range(z[0], z[2] + 1) if t._open((x, y))),
              key=lambda p: abs(p[0] - zc[0]) + abs(p[1] - zc[1]))
    t = town(area, inz); settle(400)
    if type(g.current_state).__name__ not in BATTLES:   # (the scene's zone missed: talk instead)
        t = town(area, beside(g.current_state, at)); settle(60)
        talk(t, boss)
    battle(team)
    check(flags.get(flag1), f"beat {boss} {said[-2:]}")
    cur = until(BATTLES, 900)
    check(team_of(cur) == [(966, star_lv)] and tera_of(cur, 966) == [tera], f"the Starmobile: Revavroom Lv{star_lv}, Tera {tera} ({team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    no_evolve()
    check(flags.get(flag) and story.inventory.get(tm), f"{label} beaten: {tm} {said[-2:]}")
    _m = flags.get("league_points", 0)
    t = town(area, beside(g.current_state, at)); settle(60)
    check(talk(t, boss) and flags.get(lp_flag) and flags.get("league_points", 0) == _m + lp, f"{label}: Cassiopeia's {lp} LP ({flags.get('league_points', 0) - _m}) {said[-1:]}")


print("45) the Ruchbah base: the Fairy crew's Star Barrage, Ortega and the Starmobile")
base("PALDEA_RUCHBAH_BASE", "Ortega", [(184, 50), (40, 50), (927, 51)], 50, "FAIRY", "pd_ortega_1", "pd_ortega", "TM079", "Ruchbah", "pd_ruchbah_lp", 10000)
check(flags.get("pd_ruchbah_barrage"), "the Ruchbah barrage's flag")
shot("p36_ortega")
lap("the Ruchbah base")
print("46) the Caph base: the Fighting crew's Star Barrage, Eri and the Starmobile")
base("PALDEA_CAPH_BASE", "Eri", [(454, 55), (766, 55), (448, 55), (979, 56)], 56, "FIGHTING", "pd_eri_1", "pd_eri", "TM167", "Caph", "pd_caph_lp", 20000)
check(flags.get("pd_caph_barrage"), "the Caph barrage's flag")
shot("p37_eri")
lap("the Caph base")
gs_write_save(12)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
