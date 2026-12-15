# Galar's walked story, part 6 (12-07): batch 10, the Isle of Armor (Bulbapedia's walkthrough, parts 1-8), played at its
# Gym Challenge levels from part 1's save (signed up in Motostoke, Milo beaten - "Like Shield", Jordan 12-07): Wedgehurst
# station's Galarian Slowpoke (back till it's caught) and the train; Armor Station; the rival (Avery on Shield, Klara on
# Sword); the Dojo's door; Mustard; trial 1 (three fast Slowpoke, Honey's gift), trial 2 (the Max Mushrooms, the rival),
# trial 3 (the Battle Court), Kubfu. Each battle's post-game set too (beat_galar_champion).
# Starts from part 1's save (galar_story) - galar_story_lib.py says how.
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story_6
exec(open("dev/checks/galar_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the saves: shared by the parts)
from src.states.overworld.dungeon import with_rooms as _wr
_gs_from = gs_load_save(1)
print("== " + _gs_from, flush=True)
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_ar = g.loader.area_data["STORY_PROGRESSION"]
_fl = _wr(_tm["ISLE_OF_ARMOR"])["room_floors"]
SLOW = 2022


def lv_team(cur):   # (the battle that's starting: [(id, level)], then won)
    got = team_of(cur)
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
    return got


def figure(st, test):   # (a figure on the walked map whose option passes test(option))
    return next((m for m in st.run.floor.movers if m.kind == "figure" and isinstance(m.payload, dict) and test(m.payload)), None)


print("41) the maps: the Isle's two halves, its rooms; the train only once the Slowpoke's caught")
s, n = _tm["ISLE_OF_ARMOR"], _tm["ISLE_OF_ARMOR_NORTH"]
check("ISLE_OF_ARMOR_NORTH" in s["exits"].values() and "ISLE_OF_ARMOR" in n["exits"].values()
      and set(s.get("rooms", {})) == {"station", "dojo", "court"}
      and {"waters_%d" % i for i in range(1, 6)} | {"darkness_%d" % i for i in range(1, 6)} == set(n.get("rooms", {})),
      "the Fields of Honor and the north half joined; the station, Dojo, Battle Court; both towers' five floors")
check(_ar["ISLE_OF_ARMOR"]["early"]["until"] == "beat_galar_champion" and _ar["ISLE_OF_ARMOR_NORTH"].get("level") == 60,
      "the Isle: low till the title, Lv 60 after")
from src.world import levels as _lv
story.current_area_key = "ISLE_OF_ARMOR"
check(_lv.canon_area_level(g, "ISLE_OF_ARMOR") == 16 and _lv.canon_area_level(g, "ISLE_OF_ARMOR_NORTH") == 16,
      f"before the title: Lv 16 ({_lv.canon_area_level(g, 'ISLE_OF_ARMOR')})")
check(flags.get("gl_registered") and not flags.get("gl_ioa_slowpoke"), "signed up in Motostoke; no Slowpoke caught yet")

print("42) Wedgehurst station: the Galarian Slowpoke (beaten, it's back); caught, the train to Armor Station")
t = town("WEDGEHURST", (7, 24), room="station")
check(talk(t, "Slowpoke"), "a Slowpoke on the platform")
b = until(("WildBattleState",), 400)
m = getattr(b, "opponent_pokemon", None)
check(type(b).__name__ == "WildBattleState" and int(getattr(m, "id", 0)) == SLOW and int(getattr(m, "level", 0)) == 12
      and getattr(b, "catch_flag", None) == "gl_ioa_slowpoke", f"Galarian Slowpoke Lv 12, the flag on the catch only ({m})")
if type(b).__name__ == "WildBattleState":
    b.player_won = True; b.exit_battle(); settle(300)
check(not flags.get("gl_ioa_slowpoke"), "knocked out, not caught: it'll be back")
t = town("WEDGEHURST", (7, 24), room="station")
check(any(c.get("text") == "Slowpoke" and t._shown(c) for o in t.people.values() for c in _opts(o) if isinstance(c, dict)),
      "the Slowpoke's back on the platform")
flags["gl_ioa_slowpoke"] = True   # (the catch itself is the battle's own: battle.catch_flag)
t = town("WEDGEHURST", (7, 24), room="station")
talk(t, "Ticket man"); settle(400)
t = g.current_state
check(story.current_area_key == "ISLE_OF_ARMOR" and getattr(getattr(t, "run", None), "index", None) == _fl["station"],
      f"the train to Armor Station ({story.current_area_key}, {getattr(getattr(t, 'run', None), 'index', None)})")
settle(400)
check(flags.get("gl_ioa_arrived") and "Avery" in heard(), f"the student flees; Avery takes you for him ({said[-1:]})")
shot("p42_armor_station")

print("43) the Fields of Honor: Avery's battle; the Dojo's door (Honey)")
t = walked("ISLE_OF_ARMOR", (132, 89)); settle(300)
cur = until(BATTLES, 600)
got = lv_team(cur)
check(got == [(63, 10), (SLOW, 12)] and flags.get("gl_ioa_rival1"), f"Avery: Abra 10, Galarian Slowpoke 12 ({got})")
t = g.current_state; t.draw()
check(hasattr(t, "_dl_live") and t._dl_live() is not None, "the Fields of Honor in Shield's own 3D (no hole in the scene under any tile)")
t = walked("ISLE_OF_ARMOR", (183, 22)); settle(600)
check(flags.get("gl_ioa_door") and "Honey" in heard(), f"Avery fibbed to Honey; in you go ({said[-1:]})")
shot("p43_dojo_door")

print("44) the Dojo: Mustard's battle; trial 1 - three fast Slowpoke in the Soothing Wetlands; Honey's gift")
t = walked("ISLE_OF_ARMOR", (20, 17), floor=_fl["dojo"]); settle(300)
cur = until(BATTLES, 600)
got = lv_team(cur)
check(got == [(619, 13), (403, 13)] and flags.get("gl_ioa_mustard1"), f"Mustard: Mienfoo 13, Shinx 13 ({got})")
shot("p44_dojo")
t = walked("ISLE_OF_ARMOR_NORTH", (105, 182)); settle(200)
t = g.current_state; t.draw()
check(hasattr(t, "_dl_live") and t._dl_live() is not None, "the north half in 3D too")
for i, fl in enumerate(("gl_ioa_slow1", "gl_ioa_slow2", "gl_ioa_slow3")):
    t = g.current_state
    f = figure(t, lambda o: ((o.get("event") or {}).get("boss") or {}).get("flag") == fl and t._check_route_condition(o.get("condition") or [], False)
               if hasattr(t, "_check_route_condition") else False)
    if f:
        said.clear(); t._use_figure(f); settle(80)
    b = until(("BossBattle",), 600)
    m = getattr(b, "opponent_pokemon", None)
    check(type(b).__name__ == "BossBattle" and int(getattr(m, "id", 0)) == SLOW and int(getattr(m, "level", 0)) == 17,
          f"Slowpoke {i + 1}: Lv 17, no running ({type(b).__name__}, {m})")
    if type(b).__name__ == "BossBattle":
        b.trigger_outro(True); b._on_catch_exit(); settle(300)
    check(flags.get(fl), f"{fl} set")
t = walked("ISLE_OF_ARMOR", (20, 10), floor=_fl["dojo"]); settle(200)
from src.states.systems.pick_list import PickListState as _PL
_n0 = len(story.player_team) + len([p for p in story.pc_pokemon if p])
talk_ev(t, "gl_ioa_trial1")
_pick = until(("PickListState",), 400)
if isinstance(_pick, _PL):
    _pick.pick(7); settle(200)
mons = [int(getattr(p, "id", 0)) for p in story.player_team + [p for p in story.pc_pokemon if p]]
check(flags.get("gl_ioa_trial1") and 7 in mons and len(mons) == _n0 + 1, f"trial 1 passed: Honey's Squirtle ({mons[-3:]})")

print("45) trial 2: the Max Mushrooms by the Warm-Up Tunnel; Avery wants them too; Max Soup")
t = walked("ISLE_OF_ARMOR_NORTH", (257, 75)); settle(200)
t = g.current_state
f = figure(t, lambda o: (o.get("event") or {}).get("flag") == "gl_ioa_mushrooms")
if f:
    said.clear(); t._use_figure(f); settle(200)
check(flags.get("gl_ioa_mushrooms") and story.inventory.get("MAX_MUSHROOMS") == 3, "three Max Mushrooms")
t = walked("ISLE_OF_ARMOR_NORTH", (257, 76)); settle(300)
cur = until(BATTLES, 600)
got = lv_team(cur)
check(got == [(SLOW, 18), (527, 18), (64, 19)] and flags.get("gl_ioa_rival2"), f"Avery: Slowpoke, Woobat, Kadabra ({got})")
t = walked("ISLE_OF_ARMOR", (20, 10), floor=_fl["dojo"]); settle(200)
check(talk_ev(t, "gl_ioa_trial2") and flags.get("gl_ioa_trial2"), f"trial 2 passed: Max Soup ({said[-1:]})")

print("46) trial 3 on the Battle Court: Avery's Galarian Slowbro; Kubfu")
t = walked("ISLE_OF_ARMOR", (81, 95), floor=_fl["court"]); settle(300)
cur = until(BATTLES, 600)
got = lv_team(cur)
check(got == [(2020, 23), (528, 24), (64, 24), (2023, 25)] and flags.get("gl_ioa_rival3"),
      f"Avery: G.Ponyta, Swoobat, Kadabra, G.Slowbro ({got})")
t = walked("ISLE_OF_ARMOR", (81, 89), floor=_fl["court"]); settle(200)
t = g.current_state
check(talk_ev(t, "mustard_gave_kubfu") and any(int(getattr(p, "id", 0)) == 891 and int(p.level) == 10
      for p in story.player_team + [p for p in story.pc_pokemon if p]), f"Mustard's secret armour: Kubfu Lv 10 ({said[-1:]})")
shot("p46_kubfu")

print("47) Kubfu's four views; best friends; the Tower of Waters - Kubfu alone, a student a floor, Mustard; Rapid Strike")
_fln = _wr(_tm["ISLE_OF_ARMOR_NORTH"])["room_floors"]
_k = next(p for p in story.player_team + [p for p in story.pc_pokemon if p] if int(getattr(p, "id", 0)) == 891)
if _k not in story.player_team:   # (Kubfu along: the views need it there)
    story.pc_pokemon[story.pc_pokemon.index(_k)] = None
    story.player_team[-1:] = [story.player_team[-1], _k] if len(story.player_team) < 6 else [_k]
for _key, _area, _at in (("brawlers", "ISLE_OF_ARMOR_NORTH", (197, 186)), ("road", "ISLE_OF_ARMOR_NORTH", (260, 138)),
                         ("lagoon", "ISLE_OF_ARMOR", (68, 37)), ("desert", "ISLE_OF_ARMOR_NORTH", (254, 66))):
    t = walked(_area, _at); settle(100)
    check(talk_ev(g.current_state, "gl_ioa_view_" + _key) and flags.get("gl_ioa_view_" + _key), f"the view at {_key} ({said[-1:]})")
t = walked("ISLE_OF_ARMOR", (20, 10), floor=_fl["dojo"]); settle(200)
check(talk_ev(g.current_state, "gl_ioa_friends") and flags.get("gl_ioa_friends"), f"Mustard: the best of friends - pick a tower ({said[-1:]})")
t = walked("ISLE_OF_ARMOR_NORTH", (23, 111)); settle(100)
t = g.current_state
_bars = [b for b in (t.run.recipe.get("art") or {}).get("floors", [{}])[0].get("barred", [])]
_wd = next((b for b in _bars if [23, 109] in b["tiles"] or any(tuple(x) == (23, 109) for x in b["tiles"])), None)
check(_wd and not t._until_met(_wd["until"]), "the Tower of Waters shut while Kubfu has company")
_rest = [p for p in story.player_team if p is not _k]
story.player_team[:] = [_k]
check(_wd and t._until_met(_wd["until"]), "Kubfu alone: the door opens")
t = walked("ISLE_OF_ARMOR_NORTH", (8, 13), floor=_fln["waters_1"]); settle(300)
check(flags.get("gl_ioa_tower_waters"), f"the Tower of Waters chosen ({said[-1:]})")
for _i, (_sp, _slv) in enumerate(((54, 23), (98, 24), (183, 25), (61, 26)), 1):
    t = walked("ISLE_OF_ARMOR_NORTH", (8, 9), floor=_fln["waters_%d" % _i]); settle(100)
    talk_ev(g.current_state, "gl_ioa_waters_%d" % _i)
    got = lv_team(until(BATTLES, 600))
    check(got == [(_sp, _slv)] and flags.get("gl_ioa_waters_%d" % _i), f"{_i}F: a student's {_sp} Lv {_slv} ({got})")
t = walked("ISLE_OF_ARMOR_NORTH", (7, 9), floor=_fln["waters_5"]); settle(100)
talk_ev(g.current_state, "gl_ioa_mustard_waters")
cur = until(BATTLES, 600)
_b = getattr(cur, "next_state", None) or cur
_held = [getattr(p, "held_item", None) for p in (getattr(_b, "opponent_team", None) or [])]
got = lv_team(cur)
check(got == [(891, 30)] and _held == ["FOCUS_SASH"], f"5F: Mustard's Kubfu Lv 30, Focus Sash ({got}, {_held})")
t = walked("ISLE_OF_ARMOR_NORTH", (7, 9), floor=_fln["waters_5"]); settle(100)
check(talk_ev(g.current_state, "gl_ioa_urshifu") and any(int(getattr(p, "id", 0)) in (892, 8005) and getattr(p, "form", "") == "rapid"
      for p in story.player_team), f"the scroll: Rapid Strike Urshifu ({[(p.id, getattr(p, 'form', '')) for p in story.player_team]})")
_dk = next(b for b in _bars if b is not _wd)
check(not t._until_met(_dk["until"]) if hasattr(t, "_until_met") else False, "the Tower of Darkness shut for good")
story.player_team[:] = story.player_team + _rest[:5]
shot("p47_urshifu")

print("48) the post-game: Hop at the Dojo; the Forest of Focus; Honeycalm's Vespiquen; Max Soup; Mustard's last battle")
flags["beat_galar_champion"] = flags["gl_pg_hop_final"] = True
t = walked("ISLE_OF_ARMOR", (16, 14), floor=_fl["dojo"]); settle(200)
check(talk_ev(g.current_state, "gl_ioa_hop") and flags.get("gl_ioa_hop"), f"Hop's come to study Dynamax ({said[-1:]})")
for _fk, _at in (("gl_ioa_forest1", (190, 152)), ("gl_ioa_forest2", (172, 123))):
    t = walked("ISLE_OF_ARMOR_NORTH", _at); settle(100)
    check(talk_ev(g.current_state, _fk) and flags.get(_fk), f"{_fk} ({said[-1:]})")
t = walked("ISLE_OF_ARMOR_NORTH", (79, 27)); settle(100)
t = g.current_state
f = figure(t, lambda o: ((o.get("event") or {}).get("boss") or {}).get("flag") == "gl_ioa_vespiquen")
if f:
    said.clear(); t._use_figure(f); settle(80)
b = until(("BossBattle",), 600)
m = getattr(b, "opponent_pokemon", None)
check(type(b).__name__ == "BossBattle" and int(getattr(m, "id", 0)) == 416 and int(getattr(m, "level", 0)) == 80
      and getattr(b, "no_catch", False), f"Honeycalm's tree: a Dynamax Vespiquen Lv 80, no catching ({m})")
if type(b).__name__ == "BossBattle":
    b.trigger_outro(True); b._on_catch_exit(); settle(300)
t = walked("ISLE_OF_ARMOR_NORTH", (79, 27)); settle(100)
check(talk_ev(g.current_state, "gl_ioa_maxhoney") and story.inventory.get("MAX_HONEY") == 1, "Hop: Max Honey")
t = walked("ISLE_OF_ARMOR", (20, 10), floor=_fl["dojo"]); settle(200)
check(talk_ev(g.current_state, "gl_ioa_soup") and not story.inventory.get("MAX_HONEY") and not story.inventory.get("MAX_MUSHROOMS"),
      f"Max Soup: the mushrooms and the honey ({said[-2:]})")
t = walked("ISLE_OF_ARMOR", (81, 89), floor=_fl["court"]); settle(200)
talk_ev(g.current_state, "gl_ioa_final")
got = lv_team(until(BATTLES, 600))
check([p for p, _l in got][:5] == [620, 405, 823, 745, 784] and len(got) == 6 and got[5][1] == 75 and flags.get("gl_ioa_final"),
      f"Mustard: Mienshao, Luxray, Corviknight, Lycanroc, Kommo-o, the other Urshifu ({got})")

print("49) the Diglett hunt, condensed: 30 round the island; the Worker's gifts")
_dig = [c for k in ("ISLE_OF_ARMOR", "ISLE_OF_ARMOR_NORTH") for o in _tm[k]["people"] for c in _opts(o)
        if isinstance(c, dict) and str((c.get("event") or {}).get("flag", "")).startswith("gl_ioa_dig_")]
check(len(_dig) == 30, f"30 Alolan Diglett hidden ({len(_dig)})")
t = walked("ISLE_OF_ARMOR", (174, 53)); settle(100)
check(talk_ev(g.current_state, "gl_ioa_digtalk"), f"the Worker by the bridge ({said[-1:]})")
for _i in range(1, 6):
    flags["gl_ioa_dig_%d" % _i] = True
t = walked("ISLE_OF_ARMOR", (174, 53)); settle(100)
check(talk_ev(g.current_state, "gl_ioa_digr_5") and any(int(getattr(p, "id", 0)) == 2010 for p in story.player_team
      + [p for p in story.pc_pokemon if p]), f"5 found: an Alolan Meowth ({said[-1:]})")
check(not talk_ev(g.current_state, "gl_ioa_digr_10"), "not 10 yet: no Slowpoke")

print("50) Sword's rival and the post-game's level set (the events themselves)")
_isle = [o for r in (_tm["ISLE_OF_ARMOR"]["rooms"]["court"]["people"],) for o in r]
evs = [c for o in _isle for c in _opts(o) if isinstance(c, dict) and (c.get("event") or {}).get("flag") == "gl_ioa_rival3"]
sw = [c for c in evs if "world:galar_story:version_sword" in c.get("condition", [])]
check(len(evs) == 4 and sw and {tuple(c["event"]["battle"]["levels"]) for c in sw} == {(23, 24, 24, 25), (65, 66, 66, 67)}
      and sw[0]["event"]["battle"]["team"] == [451, 2025, 544, 2023] and sw[0]["event"]["battle"]["name"] == "Klara",
      f"Klara: Skorupi, G.Weezing, Whirlipede, G.Slowbro - Lv 23-25 on the Challenge, 65-67 as Champion ({len(evs)})")
check(_lv.canon_area_level(g, "ISLE_OF_ARMOR") == 60, f"after the title: the Isle's Lv 60 ({_lv.canon_area_level(g, 'ISLE_OF_ARMOR')})")
print(f"##### {len(fails)} failures")
