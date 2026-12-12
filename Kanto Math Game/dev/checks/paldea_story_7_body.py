# Paldea's walked story, part 7 (12-07): batch 5 continued - the Navi base (Youssef, the Star Barrage, Atticus and the
# Starmobile) and the Quaking Earth Titan with Arven. From part 6's save.
# Maps: dev/builders/town_maps/paldea.py (Batch 5, paldea-2's cut); events src/world/story_events.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_7
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
import time as _tm7
_t0 = [_tm7.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm7.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm7.time()


_gs_from = gs_load_save(6)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
CA, PM, NB, AD = "PALDEA_CASCARRAFA", "PALDEA_PORTO_MARINADA", "PALDEA_NAVI_BASE", "PALDEA_ASADO_DESERT"
_GEO = json.load(open("dev/builders/town_maps/paldea_geo.json", encoding="utf-8"))


def w5(key, x, n):   # (Scarlet's world metres -> the map's tile, as the builder's _w5)
    ox, on = _GEO[key]["origin"]
    return int((x - ox) / 2), int((on - n) / 2)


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


print("35) the Navi base: Youssef, the Star Barrage, Atticus and the Starmobile")
heal()
t = town(NB, w5("NAVI_BASE", 3182, 3244)); settle(60)
y = spot_of(t, "Youssef")
t = town(NB, beside(t, y)); settle(60)
check(talk(t, "Youssef"), f"Youssef at the gate {said[:1]}")
battle([(316, 30), (944, 31)])
t = g.current_state
check(flags.get("pd_youssef"), "beat Youssef")
gr = spot_of(t, "Team Star Grunt")
t = town(NB, beside(t, gr)); settle(60)
said.clear(); t._talk(gr); settle(200)
t = g.current_state
left = t.barrage_left() if hasattr(t, "barrage_left") else None
check(left is not None and left[1] == 30 and left[2] > 590, f"the Star Barrage: 30, ten minutes ({left}) {said[:2]}")
check(run_barrage() and flags.get("pd_navi_barrage"), f"Star Barrage cleared {said[-2:]}")
no_evolve(100)
heal()
t = g.current_state
at = spot_of(t, "Atticus")
t = town(NB, (at[0], at[1] + 3) if t._open((at[0], at[1] + 3)) else beside(t, at)); settle(400)
battle([(435, 32), (89, 32), (966, 33)])
check(flags.get("pd_atticus_1"), f"beat Atticus {said[-2:]}")
cur = until(BATTLES, 900)
check(team_of(cur) == [(966, 32)] and tera_of(cur, 966) == ["POISON"], f"the Starmobile: Revavroom Lv32, Tera Poison ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_atticus") and story.inventory.get("TM102"), f"Navi Squad beaten: TM102 Gunk Shot {said[-2:]}")
shot("p28_atticus")
_m0 = flags.get("league_points", 0)   # (Cassiopeia's LP after the base, 12-08)
check(talk(g.current_state, "Atticus") and flags.get("pd_navi_lp") and flags.get("league_points", 0) - _m0 == 7000, f"Atticus: Cassiopeia's 7,000 LP ({flags.get('league_points', 0) - _m0}) {said[-1:]}")

lap("the Navi base")
print("36) the Quaking Earth Titan, with Arven (" + str(story.story_flags.get("paldea_version")) + ")")
heal()
want = 990 if str(story.story_flags.get("paldea_version")).upper() == "VIOLET" else 984
t = town(AD, w5("ASADO_DESERT", 646, 2839)); settle(400)
cur = until(BATTLES, 900)
check(team_of(cur) == [(want, 45)] and "Titan" in heard(), f"Arven in the desert; the Titan Lv45 ({team_of(cur)}) {said[:2]}")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_tusk_1") and not flags.get("pd_tusk"), f"it breaks off to its den {said[-2:]}")
t = town(AD, w5("ASADO_DESERT", 544, 2736)); settle(400)
cur = until(BATTLES, 900)
_b = getattr(cur, "next_state", None) or cur
check(team_of(cur) == [(want, 45)] and getattr(_b, "totem", None), f"the Herba Mystica: again, with a Titan's aura ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve(400)
check(flags.get("pd_tusk"), f"the Titan beaten ({type(g.current_state).__name__}) {said[-2:]}")
shot("p29_titan")
lap("the Titan")
gs_write_save(7)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
