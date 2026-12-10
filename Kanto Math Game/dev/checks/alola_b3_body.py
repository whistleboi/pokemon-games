# Alola batch 3 (alola-ahead, 11-30): Big Wave Beach, Sandy Cave, Ten Carat Hill, the Farthest Hollow from Ultra Moon's own
# floor, walls and 3D scenes; the beach's Skull grunts and Route 2's Crabrawler, Hala's grand trial on Iki Town's stage.
# Mantine Surf (Jordan's option A). Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b3
import json
import os as _os
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_geo = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))
_ad = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


print("1) the maps, their scenes and ways")
for key in ("BIG_WAVE_BEACH", "SANDY_CAVE", "TEN_CARAT_HILL", "FARTHEST_HOLLOW"):
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(len(m.get("art", [])) == _geo[key]["h"] and pic == "sm_ground/A_%s.png" % key and _os.path.exists("assets/3d/alola/A_%s.npz" % key),
          f"{key}: field set {_geo[key]['world']}, {_geo[key]['w']} x {_geo[key]['h']}, its scene")
check({"ALOLA_ROUTE_2", "SANDY_CAVE"} <= set(_tm["BIG_WAVE_BEACH"]["exits"].values()), "Big Wave Beach: Route 2 and Sandy Cave")
check(_tm["ALOLA_ROUTE_2"]["exits"].get("<") == "BIG_WAVE_BEACH", "Route 2's west edge leads to the beach")
check(_tm["HAUOLI_OUTSKIRTS"]["exits"].get("k") == "TEN_CARAT_HILL"
      and "TEN_CARAT_HILL" in [t["target_area"] for t in _ad["STORY_PROGRESSION"]["HAUOLI_OUTSKIRTS"]["travel_options"]],
      "the outskirts' warp into Ten Carat Hill (and its travel option)")
check(set(_tm["TEN_CARAT_HILL"]["exits"].values()) == {"HAUOLI_OUTSKIRTS", "FARTHEST_HOLLOW"}
      and _tm["FARTHEST_HOLLOW"]["exits"].get("e") == "TEN_CARAT_HILL", "Ten Carat Hill <-> the Farthest Hollow")

print("2) the story")
_bw = _opts_of(_tm["BIG_WAVE_BEACH"]["people"])
_gr = [c for c in _bw if (c.get("event") or {}).get("flag") == "al_bwb_grunts"]
check(len(_gr) == 1 and _gr[0]["event"]["battle"]["team"] == [96] and _gr[0]["event"]["battle"]["levels"] == [9],
      "the beach's Skull grunt: Drowzee Lv. 9 (trainer 19)")
check(any((c.get("event") or {}).get("gift_item") == {"FRESH_WATER": 1} for c in _bw), "the attendant's Fresh Water")
_cr = [b for b in _tm["ALOLA_ROUTE_2"].get("barred", []) if b.get("until", {}).get("condition") == ["al_bwb_grunts"]]
check(sum(len(b["tiles"]) for b in _cr) >= 5 and any(b.get("look") == "mon:739" for b in _cr),
      "Route 2's Crabrawler blocks the way north till the beach's grunts are beaten")
_ik = [sc for sc in _tm["IKI_TOWN"].get("scenes", []) if "al_grand_trial" in str(sc.get("condition"))]
check(len(_ik) == 2, "Hala's grand trial: the stage scene and the gifts after")
from src.world.story_events import EVENTS
_h = EVENTS["al_hala_trial"]["battle"]
check(_h["team"] == [66, 296, 739] and _h["levels"] == [15, 15, 16] and _h["held"][2] == "FIGHTINIUM_Z", "Hala's team: Ultra Moon's trainer 23")
check(EVENTS["al_hala_gifts"]["gift_item"] == {"FIGHTINIUM_Z": 1, "TM057": 1} and EVENTS["al_hala_gifts"]["flag"] == "al_ride_tauros"
      and EVENTS["al_hala_gifts"]["give_badge"] == "MELEMELE_STAMP",
      "the Fightinium Z, the Melemele stamp, Tauros on the Ride Pager, Kukui's TM54 False Swipe (our TM057)")
from src.states.overworld import common as _cm
story.current_area_key = "IKI_TOWN"
try:
    st = _cm._start_event_battle(g, "IKI_TOWN", dict(_h), "al_grand_trial")
    _ot = getattr(getattr(st, "next_state", None), "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot] == [(66, 15), (296, 15), (739, 16)], f"Hala's battle starts ({[(p.id, p.level) for p in _ot]})")
except Exception as e:
    check(False, f"Hala's battle starts ({e!r})")
check("Gentleman Stanley" in (_tm["ALOLA_ROUTE_2"].get("trainer_spots") or []), "Gentleman Stanley on Route 2")

print("3) wild Pokemon from the file")
for key, sp in (("TEN_CARAT_HILL", "303"), ("FARTHEST_HOLLOW", "744"), ("SANDY_CAVE", "41")):
    check(sp in _ad.get(key + "_PERCENTAGES", {}), f"{key}: Ultra Sun + Ultra Moon's table ({sp} in it)")
check(_ad["STORY_PROGRESSION"]["FARTHEST_HOLLOW"]["wild_pool_percentages"] == "FARTHEST_HOLLOW_PERCENTAGES",
      "the Farthest Hollow: an area of its own (Rockruff's only Melemele home)")

print("4) walking: the outskirts into Ten Carat Hill")
_o = _tm["HAUOLI_OUTSKIRTS"]
k = next((x, y) for y, r in enumerate(_o["art"]) for x, c in enumerate(r) if c == "k")
t = town("HAUOLI_OUTSKIRTS", (k[0], k[1] + 1), face=(0, -1))
if isinstance(t, _WTS):
    for _ in range(3):
        if getattr(g.current_state, "area_key", None) != "HAUOLI_OUTSKIRTS" or not hasattr(g.current_state, "step"):
            break
        go(0, -1)
    settle(60)
    check(getattr(g.current_state, "area_key", None) == "TEN_CARAT_HILL", f"into Ten Carat Hill ({getattr(g.current_state, 'area_key', None)})")

print("4b) walking: Big Wave Beach's ways out (town exit letters)")
_bwm = _tm["BIG_WAVE_BEACH"]
for _ch, _want in (("g", "ALOLA_ROUTE_2"), ("h", "SANDY_CAVE")):
    _ex = next(((x, y) for y, r in enumerate(_bwm["art"]) for x, c in enumerate(r) if c == _ch), None)
    _nb = next(((_ex[0] + dx, _ex[1] + dy, -dx, -dy) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
                if _ex and 0 <= _ex[1] + dy < len(_bwm["art"]) and 0 <= _ex[0] + dx < len(_bwm["art"][0])
                and _bwm["art"][_ex[1] + dy][_ex[0] + dx] in '.",s'), None) if _ex else None
    if not _nb:
        check(False, f"Big Wave Beach: its '{_ch}' way out ({_ex})")
        continue
    town("BIG_WAVE_BEACH", _nb[:2], face=_nb[2:])
    go(*_nb[2:])
    settle(60)
    check(getattr(g.current_state, "area_key", None) == _want, f"Big Wave Beach -> {_want} ({getattr(g.current_state, 'area_key', None)})")

print("5) Mantine Surf (Jordan 11-30, A): the attendant after the grand trial, course 1 to Heahea Beach")
_ms = [c for c in _bw if (c.get("event") or {}).get("minigame") == "mantine_surf"]
check(len(_ms) == 1 and _ms[0]["condition"] == ["al_bwb_water", "al_grand_trial"] and _ms[0]["event"]["travel"] == "HEAHEA_BEACH"
      and _ms[0]["event"]["course"] == 1, "the attendant's Mantine Surf: open after the grand trial, the ride to Heahea Beach")
from types import SimpleNamespace as _NS
from src.minigames import mantine_surf as _msf
from src.world import battle_points as _bpm
_cm._run_story_event(_NS(game=g), dict(_ms[0]["event"], lines=[]), lambda c: True, lambda ls: None)
mg = g.current_state
check(isinstance(mg, _msf.MantineSurf) and mg.course == 1, f"the run starts ({type(mg).__name__})")
if isinstance(mg, _msf.MantineSurf):
    mg._play()
    story.story_flags.pop(_msf.BEST_FLAG % 1, None)
    mg.lean = 1
    for _ in range(400):
        mg.step()
        if mg.y >= _msf.CREST:
            break
    check(mg.jump() and mg.question and len(mg.question[2]) == 3, f"up the face to the crest, off it: a question ({mg.question and mg.question[0]})")
    mg._answer([str(o) for o in mg.question[2]].index(str(mg.question[1])))
    while mg.air:
        mg.step()
    check(mg.points > 0 and mg.combo == 1, f"answered right: the trick lands ({mg.points} points)")
    mg.y = 0.95; mg.jump()
    mg._answer([str(o) for o in mg.question[2]].index(str(mg.question[1])))
    while mg.air:
        mg.step()
    check(mg.combo == 2, "a second trick: combo x2")
    mg.y = 0.95; mg.jump()
    mg._answer(next(i for i, o in enumerate(mg.question[2]) if str(o) != str(mg.question[1])))
    _p = mg.points
    while mg.air:
        mg.step()
    check(mg.combo == 0 and mg.points == _p, "a wrong answer: no trick, the combo is lost")
    mg.y = 0.5; mg.lean = 0; mg.obstacles = [[mg._px() / mg.W, 0.5, 321, False]]
    mg.step()
    check(mg.wipe > 0 and mg.speed == _msf.BASE_SPEED, "into a Wailord: a wipeout")
    mg.points = 4321
    _before = _bpm.bp(story)
    mg.dist = _msf.FINISH - 0.0001
    for _ in range(10):
        if mg.phase != "PLAY":
            break
        mg.step()
    check(mg.phase == "WON" and _bpm.bp(story) - _before == _msf.bp_for(4321) == 10
          and story.story_flags.get(_msf.BEST_FLAG % 1) == 4321, f"at the far beach: 10 BP for 4321 points, the course's best ({mg.message})")
    g.screen.fill((0, 0, 0)); mg.draw()
    mg.buttons[0][3]()
    _tr = g.current_state
    check(type(_tr).__name__ == "AreaTransitionState" and _tr.next_area_key == "HEAHEA_BEACH",
          f"the ride is the trip: off to Heahea Beach ({type(_tr).__name__}, {getattr(_tr, 'next_area_key', None)})")

print("6) Hau'oli after the grand trial: the mall opens, its shops and tutors, City Hall's Reginald")
_hc = _tm["HAUOLI_CITY"]
_mall = [b for b in _hc.get("barred", []) if b.get("until", {}).get("condition") == ["al_grand_trial"]]
check(len(_mall) == 1 and _hc["inside"].get("%d,%d" % tuple(_mall[0]["tiles"][0])) == "mall",
      "the mall's door (309): shut till the grand trial, then into the mall")
_rm = _hc["rooms"]
check(set(_rm["mall"]["exits"].values()) >= {"ROOM:mall_buffet", "ROOM:mall_gracidea"}, "the mall's escalators: the Battle Buffet, Gracidea")
_mp = _opts_of(_rm["mall"]["people"])
_tut = {tuple(c["event"]["tutor"]["choices"]) for c in _mp if (c.get("event") or {}).get("tutor")}
check(_tut == {("GRASS-PLEDGE", "FIRE-PLEDGE", "WATER-PLEDGE"), ("FRENZY-PLANT", "BLAST-BURN", "HYDRO-CANNON")}, "the Move Tutors' booth: the Pledges, the ultimate moves")
_st = [c for c in _mp if (c.get("event") or {}).get("stock")]
check(any("ADAMANT_ORB" in c["event"]["stock"] for c in _st)
      and any("PIXIE_PLATE" in c["event"]["stock"] and "al_nanu_grand_trial" in c.get("condition", []) for c in _st),
      "Antiquities of the Ages: the orbs, the Plates after Nanu")
_bf = next(c for c in _opts_of(_rm["mall_buffet"]["people"]) if c.get("text") == "Battle Buffet")
check(_bf["event"]["daily"] and _bf["event"]["pay"] == 1200 and _bf["event"]["world"] == "battle_buffet",
      "the Battle Buffet: $1,200, once a day, the 10-turn dish game")
from src.world import battle_buffet as _bb   # (12-01: USUM's 10 turns of dishes, questions 16)
_g = type('G', (), {})(); _g.story_manager = story
_n = _bb.after_battle(_g, {'n': 0, 'turns': 0, 'dishes': 0, 'battle_turns': 3}, True)
check(callable(_n), 'the Buffet: a dish eaten inside the turns brings the next')
_end = _bb.after_battle(_g, {'n': 3, 'turns': 8, 'dishes': 3, 'battle_turns': 2}, True)
check(isinstance(_end, list) and any('4 dishes' in x for x in _end), f'the Buffet: the tenth turn ends the meal, that dish counts ({_end})')
_late = _bb.after_battle(_g, {'n': 3, 'turns': 8, 'dishes': 3, 'battle_turns': 4}, True)
check(isinstance(_late, list) and any('3 dishes' in x for x in _late), 'the Buffet: a dish past the tenth turn is too late')
check(_bb.result(8)[1] == {'BIG_NUGGET': 1} and _bb.result(0)[1] == {'ORAN_BERRY': 1}, 'the Buffet: the prize by how full you are')
check(any((c.get("event") or {}).get("gift_item") == {"GRACIDEA": 1} for c in _opts_of(_rm["mall_gracidea"]["people"])), "Gracidea's clerk: a Gracidea")
_ch = _opts_of(_rm["city_hall"]["people"])
_rg = next(c for c in _ch if (c.get("event") or {}).get("flag") == "al_reginald")
check(_rg["event"]["battle"]["team"] == [206] and _rg["event"]["battle"]["levels"] == [14]
      and _rg["event"]["battle"]["rewards"].get("NUGGET") == 1 and "al_grand_trial" in _rg["condition"],
      "Gentleman Reginald: Dunsparce Lv. 14 (trainer 563), a Nugget")
check(any((c.get("event") or {}).get("gift_item") == {"SHELL_BELL": 1} for c in _ch), "City Hall's Delibird: a Shell Bell")
try:
    _rb = _cm._start_event_battle(g, "HAUOLI_CITY", dict(_rg["event"]["battle"]), "al_reginald")
    _ot = getattr(getattr(_rb, "next_state", None), "opponent_team", None) or []
    check([(p.id, p.level) for p in _ot] == [(206, 14)], f"Reginald's battle starts ({[(p.id, p.level) for p in _ot]})")
except Exception as e:
    check(False, f"Reginald's battle starts ({e!r})")
story.money = 5000
_cm._run_story_event(_NS(game=g), dict(_bf["event"], lines=[]), lambda c: True, lambda ls: None)
check(story.money == 3800, f"the buffet takes its $1,200 ({story.money})")
_dx, _dy = _mall[0]["tiles"][0]
for _gt, _want in ((False, "HAUOLI_CITY"), (True, "mall")):
    if _gt:
        story.story_flags["al_grand_trial"] = True
    else:
        story.story_flags.pop("al_grand_trial", None)
    t = town("HAUOLI_CITY", (_dx, _dy + 1), face=(0, -1))
    go(0, -1)
    settle(40)
    _now = getattr(g.current_state, "room", None) or getattr(g.current_state, "area_key", None)
    check(_now == _want, f"walking into the mall {'after' if _gt else 'before'} the grand trial: {_now}")

# the Buffet in play: the first dish's battle opens with the facility hook on it
story.current_area_key = 'HAUOLI_CITY'
_bb._battle(g, 0, 0, 0)
_bs = getattr(g.current_state, 'next_state', None) or g.current_state
check((getattr(_bs, 'facility', None) or {}).get('world') == 'battle_buffet' and len(getattr(_bs, 'enemy_team', None) or getattr(_bs, 'opponent_team', None) or [1]) >= 1,
      f'the Buffet: the first dish is a battle ({type(_bs).__name__})')

print(f"\n##### {len(fails)} failures")
