# Galar's walked story, part 8 (12-07): batch 11's second half, the Crown Tundra after Calyrex (Bulbapedia's walkthrough,
# The Crown Tundra parts 3-4 and 7): the Regis, the birds, the Swords of Justice, Keldeo, Spiritomb, the Galarian Star
# Tournament. Split from part 7 to keep each under ~90 s (Checks 12-07); part 7's story flags set at the start.
# Battles at their Gym Challenge levels and the post-game's.
# Starts from part 1's save (galar_story) - galar_story_lib.py says how. Writes no save.
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story_8
exec(open("dev/checks/galar_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the saves: shared by the parts)
from src.states.overworld.dungeon import with_rooms as _wr
_gs_from = gs_load_save(1)
print("== " + _gs_from, flush=True)
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_ar = g.loader.area_data["STORY_PROGRESSION"]
_fl = _wr(_tm["CROWN_TUNDRA"])["room_floors"]
_fls = _wr(_tm["CROWN_TUNDRA_SOUTH"])["room_floors"]
_fle = _wr(_tm["CROWN_TUNDRA_EAST"])["room_floors"]


def lv_team(cur):   # (the battle that's starting: [(id, level)], then won)
    got = team_of(cur)
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
    return got


def figure(st, test):   # (a figure on the walked map whose option passes test(option))
    return next((m for m in st.run.floor.movers if m.kind == "figure" and isinstance(m.payload, dict) and test(m.payload)), None)


def use(st, test):   # (the figure whose option passes test, shown now: used; True if there was one)
    st = g.current_state
    f = figure(st, lambda o: test(o) and st._check_route_condition(o.get("condition") or [], False)) \
        if hasattr(st, "_check_route_condition") else None
    if f:
        said.clear(); st._use_figure(f); settle(120)
    return bool(f)


def boss(st, flag, pid, lv):   # (a must-win legend at its spot: its battle, checked, then won)
    use(st, lambda o: ((o.get("event") or {}).get("boss") or {}).get("flag") == flag)
    b = until(("BossBattle",), 600)
    m = getattr(b, "opponent_pokemon", None)
    ok = type(b).__name__ == "BossBattle" and int(getattr(m, "id", 0)) == pid and int(getattr(m, "level", 0)) == lv
    if type(b).__name__ == "BossBattle":
        b.trigger_outro(True); b._on_catch_exit(); settle(300)
    return ok, m


def ev_flag(flag):
    return lambda o: (o.get("event") or {}).get("flag") == flag


def live3d(area, at, floor=None):
    t = walked(area, at, floor=floor) if floor is not None else walked(area, at)
    settle(60)
    t = g.current_state
    t.draw()
    return hasattr(t, "_dl_live") and t._dl_live() is not None


import time as _time
_sec_t = [_time.time()]
def _lap():
    print("   (%.0f s)" % (_time.time() - _sec_t[0]), flush=True); _sec_t[0] = _time.time()
for _f in ("gl_ct_peony", "gl_ct_lair", "gl_ct_adventure1", "gl_ct_peonia", "gl_ct_town", "gl_ct_inn", "gl_ct_crown",
           "gl_ct_calyrex", "gl_ct_clue1"):   # (part 7's story so far: Peony's base camp, Calyrex caught)
    flags[_f] = True
n, s, e = _tm["CROWN_TUNDRA"], _tm["CROWN_TUNDRA_SOUTH"], _tm["CROWN_TUNDRA_EAST"]
def wild(flag, pid, lv):   # (a legend you may catch, at its spot: the battle checked, then won - not caught, so it's back)
    use(g.current_state, lambda o: (o.get("event") or {}).get("catch_flag") == flag)
    b = until(("WildBattleState",), 600)
    m = getattr(b, "opponent_pokemon", None)
    ok = type(b).__name__ == "WildBattleState" and int(getattr(m, "id", 0)) == pid and int(getattr(m, "level", 0)) == lv \
        and getattr(b, "catch_flag", None) == flag
    if type(b).__name__ == "WildBattleState":
        b.player_won = True; b.exit_battle(); settle(300)
    return ok, (getattr(m, "id", None), getattr(m, "level", None))


def bump(area, at, floor=None, way=(0, -1)):   # (stand at, then push that way: a sealed door's riddle)
    t = walked(area, at, floor=floor) if floor is not None else walked(area, at)
    settle(30)
    said.clear(); g.current_state.step(*way); settle(120)
    return g.current_state


print("56) the Regis: each door's riddle; the panels; the statue wakes (and comes back till caught)")
_rd = {k: tuple(d) for k, d in ((r, next((int(xy.split(",")[0]), int(xy.split(",")[1])) for xy, rn in m["inside"].items() if rn == r))
                                for m, r in ((s, "rock"), (n, "iceberg"), (s, "iron"), (e, "split")))}
bump("CROWN_TUNDRA_SOUTH", (_rd["rock"][0], _rd["rock"][1] + 1))
check(not flags.get("gl_ct_rock_open") and "stone" in heard(), f"Rock Peak: shut without an Everstone ({said[-1:]})")
_lead = next(p for p in story.player_team if p is not None)
_held = _lead.held_item
_lead.held_item = "EVERSTONE"
bump("CROWN_TUNDRA_SOUTH", (_rd["rock"][0], _rd["rock"][1] + 1))
_lead.held_item = _held
check(flags.get("gl_ct_rock_open"), f"Rock Peak: the lead's Everstone opens it ({said[-1:]})")
bump("CROWN_TUNDRA", (_rd["iceberg"][0], _rd["iceberg"][1] + 1))
check(not flags.get("gl_ct_iceberg_open"), "Iceberg: shut without Cryogonal in front")
bump("CROWN_TUNDRA_EAST", (_rd["split"][0], _rd["split"][1] + 1))
check(not flags.get("gl_ct_split_open"), "Split-Decision: shut without the three Regis")
bump("CROWN_TUNDRA_SOUTH", (_rd["iron"][0], _rd["iron"][1] - 1), way=(0, 1))   # (its door faces north)
check(flags.get("gl_ct_iron_open") and "whistle" in heard(), "Iron: a whistle opens it")
_pans = [(sc["trigger"]["zone"][0], sc["trigger"]["zone"][1]) for sc in s["rooms"]["rock"]["scenes"]]
t = walked("CROWN_TUNDRA_SOUTH", (10, 4), floor=_fls["rock"]); settle(60)
check(not use(t, lambda o: (o.get("event") or {}).get("catch_flag") == "gl_ct_regirock"), "the statue sleeps with the panels dark")
for _p in _pans:
    walked("CROWN_TUNDRA_SOUTH", _p, floor=_fls["rock"]); settle(200)
check(len(_pans) == 7 and all(flags.get("gl_ct_rock_p%d" % i) for i in range(1, 8)), f"seven panels lit ({len(_pans)})")
walked("CROWN_TUNDRA_SOUTH", (10, 4), floor=_fls["rock"]); settle(60)
ok, m = wild("gl_ct_regirock", 377, 34)
check(ok, f"Regirock wakes: Lv 34 on the Challenge ({m})")
walked("CROWN_TUNDRA_SOUTH", (10, 4), floor=_fls["rock"]); settle(60)
ok, m = wild("gl_ct_regirock", 377, 34)
check(ok, "beaten, not caught: it's there again")
shot("p56_rock_peak")
for k in ("split_open",) + tuple("split_p%d" % i for i in range(1, 11)):
    flags["gl_ct_" + k] = True
t = walked("CROWN_TUNDRA_EAST", (10, 4), floor=_fle["split"]); settle(60)
use(t, lambda o: ((o.get("event") or {}).get("choose") or {}).get("flag") == "gl_ct_split_pick")
_pick = until(("PickListState",), 400)
if type(_pick).__name__ == "PickListState":
    _pick.pick("eleki"); settle(200)
walked("CROWN_TUNDRA_EAST", (10, 4), floor=_fle["split"]); settle(60)
ok, m = wild("gl_ct_regieleki", 894, 34)
check(flags.get("gl_ct_split_pick") == "eleki" and ok, f"Split-Decision: Regieleki picked, it wakes ({m})")
check(not use(g.current_state, lambda o: (o.get("event") or {}).get("catch_flag") == "gl_ct_regidrago"), "and Regidrago never")
flags["gl_ct_regieleki"] = True
t = walked("CROWN_TUNDRA", (3, 6), floor=_fl["inn"]); settle(60)
check(use(t, ev_flag("gl_ct_clue2")), "Legendary Clue 2 solved")

_lap()
print("57) the birds: Dyna Tree Hill; each walks its patch and fights again till caught; Peony's Clue 3")
walked("CROWN_TUNDRA_SOUTH", (198, 190)); settle(500)
check(flags.get("gl_ct_birds"), f"three birds on the red tree, then away ({said[-1:]})")
_tw = _tm["WILD_AREA"]["moves"].get("154,109") or {}
check(n["moves"].get("167,144", {}).get("m") == "wander" and _tw.get("m") == "wander"
      and (_tm["ISLE_OF_ARMOR"]["moves"].get("133,90") or {}).get("m") == "wander", "Articuno, Zapdos and Moltres walk their areas")
for _a, _at, _f, _pid in (("CROWN_TUNDRA", (167, 145), "gl_ct_articuno", 2027), ("WILD_AREA", (154, 110), "gl_ct_zapdos", 2028),
                          ("ISLE_OF_ARMOR", (133, 91), "gl_ct_moltres", 2029)):
    walked(_a, _at); settle(30)
    _bf = figure(g.current_state, lambda o: (o.get("event") or {}).get("catch_flag") == _f)
    if _bf is not None:   # (it may have wandered: stand beside it)
        walked(_a, (int(_bf.motion.pos[0]), int(_bf.motion.pos[1]) + 1) if hasattr(_bf, "motion") else _at); settle(10)
    ok, m = wild(_f, _pid, 34)
    check(ok, f"{_f[6:].title()}: Lv 34, catchable ({m})")
    flags[_f] = True
t = walked("CROWN_TUNDRA", (3, 6), floor=_fl["inn"]); settle(60)
check(use(t, ev_flag("gl_ct_clue3")), "Legendary Clue 3 solved")

_lap()
print("58) the Swords of Justice: Sonia; 20 footprints; Virizion; Keldeo's island; Spiritomb after 32 wins")
t = walked("CROWN_TUNDRA", (55, 179)); settle(60)
check(use(t, ev_flag("gl_ct_sonia")), "Sonia at Frostpoint Field")
_fp = [(m_k, sc["trigger"]["zone"][:2]) for m_k, m in (("CROWN_TUNDRA", n), ("CROWN_TUNDRA_SOUTH", s), ("CROWN_TUNDRA_EAST", e))
       for sc in m.get("scenes", []) if str(sc.get("flag", "")).startswith("gl_ct_fp_virizion_")]
check(len(_fp) == 20 and sum(1 for m in (n, s, e) for sc in m.get("scenes", []) if str(sc.get("flag", "")).startswith("gl_ct_fp_")) == 60,
      f"twenty footprints for each ({len(_fp)})")
for _a in sorted({a for a, _at in _fp}):   # (each map loaded once; then onto each footprint where you stand, Checks 12-07)
    walked(_a, tuple(next(at for a, at in _fp if a == _a))); settle(150)
    for _at in [at for a, at in _fp if a == _a]:
        _t = g.current_state
        _t.run.player = tuple(_at); settle(25)
_lap()
_got = sum(1 for k in flags if k.startswith("gl_ct_fp_virizion_") and flags[k] is True)
check(_got == 20, f"walked over all twenty of Virizion's ({_got})")
t = walked("CROWN_TUNDRA", (55, 179)); settle(60)
check(use(t, ev_flag("gl_ct_sonia_virizion")) and "Giant's Bed" in heard(), "Sonia: Virizion's in the Giant's Bed")
walked("CROWN_TUNDRA_SOUTH", (155, 53)); settle(30)
ok, m = wild("gl_ct_virizion", 640, 34)
check(ok, f"Virizion: Lv 34 ({m})")
walked("CROWN_TUNDRA_SOUTH", (145, 220)); settle(30)
check(not use(g.current_state, lambda o: (o.get("event") or {}).get("catch_flag") == "gl_ct_keldeo"), "no Keldeo without the three Swords")
walked("CROWN_TUNDRA_SOUTH", (162, 71)); settle(30)
check(use(g.current_state, lambda o: (o.get("event") or {}).get("count_wins") == "gl_ct_tomb_wins")
      and isinstance(flags.get("gl_ct_tomb_wins"), int), "the tombstone: thirty-two Trainers")
check(not use(g.current_state, lambda o: (o.get("event") or {}).get("catch_flag") == "gl_ct_spiritomb"), "not yet")
flags["trainer_wins"] = int(flags.get("trainer_wins", 0)) + 32
walked("CROWN_TUNDRA_SOUTH", (162, 71)); settle(30)
ok, m = wild("gl_ct_spiritomb", 442, 34)
check(ok, f"32 wins later: Spiritomb ({m})")

_lap()
print("59) the Galarian Star Tournament: Hop as partner, three tag Double Battles, BP, enter again")
flags["beat_galar_champion"] = True
flags["move_offer_galar"] = True   # (the new Champion's move offer: not this check's business)
t = town("WYNDON", (24, 7), room="stadium")
_k = [k for k, o in t.people.items() for c in _opts(o) if isinstance(c, dict) and t._shown(c)
      and ((c.get("event") or {}).get("choose") or {}).get("flag") == "gl_gst_partner"]
check(len(_k) == 1, "the desk: pick a partner")
if _k:
    said.clear(); t._talk(_k[0]); settle(80)
    _pick = until(("PickListState",), 400)
    if type(_pick).__name__ == "PickListState":
        _pick.pick("hop"); settle(200)
check(flags.get("gl_gst_partner") == "hop", f"Hop's your partner ({flags.get('gl_gst_partner')})")
from src.world import battle_points as _bpm
_bp0 = _bpm.bp(story)
for _r, _foes in (("gl_gst_r1", ["Milo", "Nessa"]), ("gl_gst_r2", None), ("gl_gst_r3", ["Leon", "Raihan"])):
    t = town("WYNDON", (24, 7), room="stadium")
    _k = [k for k, o in t.people.items() for c in _opts(o) if isinstance(c, dict) and t._shown(c)
          and (c.get("event") or {}).get("flag") == _r]
    if _k:
        said.clear(); t._talk(_k[0]); settle(80)
    cur = until(BATTLES, 600)
    _bt = getattr(cur, "next_state", None) or cur
    _pn, _f2 = getattr(_bt, "partner_name", None), getattr(_bt, "foe2_name", None)
    _f1 = getattr(_bt, "trainer_name", None)
    check(_pn == "Hop" and (_foes is None or [_f1, _f2] == _foes) and _f2, f"{_r[7:]}: Hop beside you, {_f1} and {_f2}")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(300)
    check(flags.get(_r), f"{_r[7:]} won")
t = town("WYNDON", (24, 7), room="stadium")
_k = [k for k, o in t.people.items() for c in _opts(o) if isinstance(c, dict) and t._shown(c)
      and (c.get("event") or {}).get("flag") == "gl_gst_paid"]
if _k:
    said.clear(); t._talk(_k[0]); settle(120)
check(_bpm.bp(story) - _bp0 >= 10, f"the champions' BP ({_bp0} -> {_bpm.bp(story)})")
t = town("WYNDON", (24, 7), room="stadium")
_k = [k for k, o in t.people.items() for c in _opts(o) if isinstance(c, dict) and t._shown(c)
      and (c.get("event") or {}).get("unset_flags")]
if _k:
    said.clear(); t._talk(_k[0]); settle(120)
check(not flags.get("gl_gst_r1") and not flags.get("gl_gst_partner"), "enter again: the bracket reset")
shot("p59_star_tournament")
print(f"##### {len(fails)} failures")
