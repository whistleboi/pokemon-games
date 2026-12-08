# Galar's walked story, part 7 (12-07): batch 11, the Crown Tundra (Bulbapedia's walkthrough, The Crown Tundra parts 1-5
# and 7), from part 1's save (signed up in Motostoke - "Like the Isle", Jordan 12-07): the train from Wedgehurst; the
# tundra's three parts and their rooms in Shield's 3D; Peony; Freezington; Calyrex and its steed; the Regis; the birds;
# the Swords of Justice; the Galarian Star Tournament. Battles at their Gym Challenge levels and the post-game's.
# Starts from part 1's save (galar_story) - galar_story_lib.py says how. Writes no save.
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story_7
exec(open("dev/checks/galar_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the saves: shared by the parts)
from src.states.overworld.dungeon import with_rooms as _wr
_gs_from = gs_load_save(1)
print("== " + _gs_from, flush=True)
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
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


print("51) the maps: the tundra's three parts and their rooms, joined; the train from the Gym Challenge sign-up")
n, s, e = _tm["CROWN_TUNDRA"], _tm["CROWN_TUNDRA_SOUTH"], _tm["CROWN_TUNDRA_EAST"]
check({"CROWN_TUNDRA_SOUTH", "CROWN_TUNDRA_EAST"} <= set(n["exits"].values())
      and {"CROWN_TUNDRA", "CROWN_TUNDRA_EAST"} <= set(s["exits"].values())
      and {"CROWN_TUNDRA", "CROWN_TUNDRA_SOUTH"} <= set(e["exits"].values()),
      "the north, south and east parts joined to each other")
check(set(n["rooms"]) == {"station", "lair", "inn", "mayor", "house3", "house4", "iceberg", "shrine"}
      and set(s["rooms"]) == {"iron", "rock"} and set(e["rooms"]) == {"split"},
      "the station, the Max Lair, Freezington's four houses, the Crown Shrine and the four ruins")
check(all(_ar[k]["early"]["until"] == "beat_galar_champion" for k in ("CROWN_TUNDRA", "CROWN_TUNDRA_SOUTH", "CROWN_TUNDRA_EAST"))
      and not any(k in _ar for k in ("MAX_LAIR", "SPLIT_DECISION_RUINS", "CROWN_OLD_CEMETERY", "CROWN_SNOWSLIDE_SLOPE")),
      "low till the title; the menu-era tundra pieces gone")
from src.world import levels as _lv
check(_lv.canon_area_level(g, "CROWN_TUNDRA") == 16, f"before the title: Lv 16 ({_lv.canon_area_level(g, 'CROWN_TUNDRA')})")
check(flags.get("gl_registered"), "signed up in Motostoke")
t = town("WEDGEHURST", (7, 24), room="station")
_tk = [k for k, o in t.people.items() for c in _opts(o) if isinstance(c, dict) and t._shown(c)
       and (c.get("event") or {}).get("travel") == "CROWN_TUNDRA"]
check(len(_tk) == 1, "the Crown Tundra line, once you've signed up")
said.clear(); t._talk(_tk[0]); settle(80)
settle(400)
t = g.current_state
check(story.current_area_key == "CROWN_TUNDRA" and getattr(getattr(t, "run", None), "index", None) == _fl["station"],
      f"the train to Crown Tundra Station ({story.current_area_key}, {getattr(getattr(t, 'run', None), 'index', None)})")
shot("p51_ct_station")
check(live3d("CROWN_TUNDRA", (10, 140)), "the north part in Shield's own 3D (no hole in the scene under any tile)")
shot("p51_slippery_slope")
check(live3d("CROWN_TUNDRA_SOUTH", (127, 44)), "the south part in 3D")
check(live3d("CROWN_TUNDRA_EAST", (80, 128)), "the east part in 3D")
for _a, _fls_, _rm, _at in (("CROWN_TUNDRA", _fl, "lair", (9, 21)), ("CROWN_TUNDRA", _fl, "inn", (3, 7)),
                            ("CROWN_TUNDRA", _fl, "shrine", (18, 52)), ("CROWN_TUNDRA_SOUTH", _fls, "rock", (10, 16)),
                            ("CROWN_TUNDRA_EAST", _fle, "split", (10, 16))):
    check(live3d(_a, _at, floor=_fls_[_rm]), "the %s in 3D" % _rm)

print("52) the Slippery Slope: Peony and Peonia; Peony's battle; the Max Lair - the scientist, then Peonia after a run")
t = walked("CROWN_TUNDRA", (8, 131)); settle(300)
cur = until(BATTLES, 600)
got = lv_team(cur)
check(got == [(879, 24), (306, 24)] and flags.get("gl_ct_peony"), f"Peony: Copperajah, Aggron - Lv 24 on the Challenge ({got})")
t = walked("CROWN_TUNDRA", (9, 21), floor=_fl["lair"]); settle(600)
check(flags.get("gl_ct_lair") and "Dynamax" in heard(), f"the Lair's scientist explains Dynamax Adventures ({said[-1:]})")
flags["gl_ct_adventure1"] = True   # (a finished run: galar-2's Max Lair sets it)
t = walked("CROWN_TUNDRA", (9, 21), floor=_fl["lair"]); settle(600)
check(flags.get("gl_ct_peonia") and "League Card" in heard(), f"Peonia's decoy; Peony's League Card ({said[-1:]})")
_lw = [(c.get("event") or {}) for o in n["rooms"]["lair"]["people"] for c in _opts(o) if isinstance(c, dict)]
check(all(any(ev.get("world") == "max_lair" and ev.get(k) for ev in _lw) for k in ("desk", "peonia", "peony")),
      "the Lair's desk, Peonia and Peony run the Max Lair's own events")
shot("p52_max_lair")

print("53) Freezington: the Mayor; the Freeze Inn - three Legendary Clues, the Wooden Crown")
t = walked("CROWN_TUNDRA", (58, 178)); settle(500)
check(flags.get("gl_ct_town"), "the Mayor greets you in Freezington")
t = walked("CROWN_TUNDRA", (3, 6), floor=_fl["inn"]); settle(100)
check(talk_ev(g.current_state, "gl_ct_inn") and story.inventory.get("LEGENDARY_CLUE_1"), "Peony: the expedition chief, three clues")
check(not flags.get("gl_ct_masterball"), "no Master Ball before the title")
check(use(t, ev_flag("gl_ct_crown")) and story.inventory.get("WOODEN_CROWN"), "Peony's 'pillow': the Wooden Crown")
shot("p53_freeze_inn")

print("54) the statue: the crown back on; Calyrex's test; the villagers; the Mayor's book; the seeds")
t = walked("CROWN_TUNDRA", (64, 173)); settle(100)
check(use(t, ev_flag("gl_ct_statue")) and not story.inventory.get("WOODEN_CROWN"), "the Wooden Crown back on the statue")
ok, m = boss(g.current_state, "gl_ct_calyrex1", 898, 28)
check(ok and flags.get("gl_ct_calyrex1"), f"Calyrex tests you: Lv 28, no catching ({m})")
t = walked("CROWN_TUNDRA", (63, 176)); settle(100)
check(use(t, ev_flag("gl_ct_possessed")) and "Calyrex" in heard(), "Calyrex speaks through Peony")
for k, at in (("crops", (73, 175)), ("pair", (75, 177)), ("mayor", (70, 183))):
    t = walked("CROWN_TUNDRA", at); settle(60)
    use(t, ev_flag("gl_ct_ask1_" + k))
check(all(flags.get("gl_ct_ask1_" + k) for k in ("crops", "pair", "mayor")), "three villagers asked about the King")
t = walked("CROWN_TUNDRA", (63, 176)); settle(100)
check(use(t, ev_flag("gl_ct_calyrex2")), "Calyrex: ask about the steed")
for k, at in (("crops", (73, 175)), ("pair", (75, 177))):
    t = walked("CROWN_TUNDRA", at); settle(60)
    use(t, ev_flag("gl_ct_ask2_" + k))
check(flags.get("gl_ct_ask2_pair") and "Giant's Bed" in heard(), "the Mayor's gone to the Giant's Bed")
t = walked("CROWN_TUNDRA_SOUTH", (127, 42)); settle(100)
check(use(t, ev_flag("gl_ct_mayor_bed")), "the Mayor in the Giant's Bed fields")
t = walked("CROWN_TUNDRA", (11, 8), floor=_fl["mayor"]); settle(100)
check(use(t, ev_flag("gl_ct_book")) and "carrots" in heard(), "the Mayor's book: the steed loved carrots")
t = walked("CROWN_TUNDRA", (63, 176)); settle(100)
check(use(t, ev_flag("gl_ct_carrots")), "Calyrex: carrot seeds")
_ore = [k for k in flags if k.startswith("gl_ct_ore_")]
t = walked("CROWN_TUNDRA", (82, 176)); settle(60)
check(not use(t, ev_flag("gl_ct_seeds")), "no seeds without eight Dynite Ore")
story.inventory["DYNITE_ORE"] = 8
t = walked("CROWN_TUNDRA", (82, 176)); settle(60)
check(use(t, ev_flag("gl_ct_seeds")) and story.inventory.get("CARROT_SEEDS") and not story.inventory.get("DYNITE_ORE"),
      "eight Dynite Ore for the Carrot Seeds")
_glints = sum(1 for k, m in (("CROWN_TUNDRA", n), ("CROWN_TUNDRA_SOUTH", s)) for o in m["people"]
              for c in _opts(o) if isinstance(c, dict) and str((c.get("event") or {}).get("flag", "")).startswith("gl_ct_ore_"))
check(_glints == 8, f"eight Dynite Ore glints round the tundra ({_glints})")

print("55) the Snowslide Slope's field: the Iceroot Carrot; Glastrier in Freezington; the Reins of Unity; the Crown Shrine")
t = walked("CROWN_TUNDRA", (200, 165)); settle(60)
use(t, lambda o: ((o.get("event") or {}).get("choose") or {}).get("flag") == "gl_ct_steed")
_pick = until(("PickListState",), 400)
if type(_pick).__name__ == "PickListState":
    _pick.pick("ice"); settle(200)
check(flags.get("gl_ct_steed") == "ice", f"the seeds planted on the Snowslide Slope: Iceroot ({flags.get('gl_ct_steed')})")
t = walked("CROWN_TUNDRA", (70, 179)); settle(60)
ok, m = boss(g.current_state, "gl_ct_steed_beat", 896, 30)
check(ok, f"Glastrier rampages in Freezington: Lv 30 ({m})")
t = walked("CROWN_TUNDRA", (71, 180)); settle(60)
check(use(t, ev_flag("gl_ct_hair")) and story.inventory.get("WHITE_MANE_HAIR"), "the White Mane Hair")
t = walked("CROWN_TUNDRA", (62, 176)); settle(60)
check(use(t, ev_flag("gl_ct_petal")) and story.inventory.get("RADIANT_PETAL"), "Calyrex's Radiant Petal")
t = walked("CROWN_TUNDRA", (6, 7), floor=_fl["mayor"]); settle(60)
check(use(t, ev_flag("gl_ct_reins")) and story.inventory.get("REINS_OF_UNITY"), "Peony weaves the Reins of Unity")
t = walked("CROWN_TUNDRA", (10, 28), floor=_fl["shrine"]); settle(60)
check(use(t, ev_flag("gl_ct_fused")), "the Crown Shrine: Calyrex rides its steed")
t = walked("CROWN_TUNDRA", (18, 22), floor=_fl["shrine"]); settle(60)
use(t, lambda o: (o.get("event") or {}).get("catch_flag") == "gl_ct_calyrex")
b = until(("WildBattleState",), 400)
m = getattr(b, "opponent_pokemon", None)
check(type(b).__name__ == "WildBattleState" and int(getattr(m, "level", 0)) == 32 and getattr(b, "catch_flag", None) == "gl_ct_calyrex"
      and str(getattr(m, "form", "")) == "ice_rider", f"Calyrex, Ice Rider - Lv 32, yours to catch ({getattr(m, 'id', None)}, {getattr(m, 'form', None)}, {getattr(m, 'level', None)}, {getattr(m, 'display_name', None)}, {getattr(m, 'name', None)})")
if type(b).__name__ == "WildBattleState":
    b.player_won = True; b.exit_battle(); settle(300)
flags["gl_ct_calyrex"] = True
t = walked("CROWN_TUNDRA", (3, 6), floor=_fl["inn"]); settle(60)
check(use(t, ev_flag("gl_ct_clue1")), "Legendary Clue 1 solved")
shot("p55_freeze_inn")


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

print("58) the Swords of Justice: Sonia; 20 footprints; Virizion; Keldeo's island; Spiritomb after 32 wins")
t = walked("CROWN_TUNDRA", (55, 179)); settle(60)
check(use(t, ev_flag("gl_ct_sonia")), "Sonia at Frostpoint Field")
_fp = [(m_k, sc["trigger"]["zone"][:2]) for m_k, m in (("CROWN_TUNDRA", n), ("CROWN_TUNDRA_SOUTH", s), ("CROWN_TUNDRA_EAST", e))
       for sc in m.get("scenes", []) if str(sc.get("flag", "")).startswith("gl_ct_fp_virizion_")]
check(len(_fp) == 20 and sum(1 for m in (n, s, e) for sc in m.get("scenes", []) if str(sc.get("flag", "")).startswith("gl_ct_fp_")) == 60,
      f"twenty footprints for each ({len(_fp)})")
for _a, _at in _fp:
    walked(_a, tuple(_at)); settle(150)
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
