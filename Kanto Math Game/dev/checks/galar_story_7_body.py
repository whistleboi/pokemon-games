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
      and not any(k in _ar for k in ("SPLIT_DECISION_RUINS", "CROWN_OLD_CEMETERY", "CROWN_SNOWSLIDE_SLOPE")),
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

_lap()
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

_lap()
print("53) Freezington: the Mayor; the Freeze Inn - three Legendary Clues, the Wooden Crown")
t = walked("CROWN_TUNDRA", (58, 178)); settle(500)
check(flags.get("gl_ct_town"), "the Mayor greets you in Freezington")
t = walked("CROWN_TUNDRA", (3, 6), floor=_fl["inn"]); settle(100)
check(talk_ev(g.current_state, "gl_ct_inn") and story.inventory.get("LEGENDARY_CLUE_1"), "Peony: the expedition chief, three clues")
check(not flags.get("gl_ct_masterball"), "no Master Ball before the title")
check(use(t, ev_flag("gl_ct_crown")) and story.inventory.get("WOODEN_CROWN"), "Peony's 'pillow': the Wooden Crown")
shot("p53_freeze_inn")

_lap()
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

_lap()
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
_lap()
print(f"##### {len(fails)} failures")
