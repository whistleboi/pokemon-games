# Alola batch 1 (alola-ahead, 11-30): Hau'oli City walkable from Ultra Moon's own floor, walls and 3D scene, its rooms,
# the way across to Route 1, and Route 1's Trainers' School + Pokemon Center rooms.
# Screenshots: dev/checks/out/alola_b1_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b1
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

print("1) the maps and their scenes")
H = _tm.get("HAUOLI_CITY") or {}
pic = (H.get("roofs") or {}).get("_picture", {}).get("f", "")
check(len(H.get("art", [])) == _geo["HAUOLI_CITY"]["h"] and pic == "sm_ground/A_HAUOLI_CITY.png"
      and _os.path.exists("assets/3d/alola/A_HAUOLI_CITY.npz"), f"Hau'oli City: {_geo['HAUOLI_CITY']['w']} x {_geo['HAUOLI_CITY']['h']}, scene {pic}")
_want = {"tourist_bureau", "boutique", "salon", "center", "city_hall", "malasada", "police", "ilima", "ilima_2f",
         "ilima_room", "marina"}
check(_want <= set(H.get("rooms", {})), f"Hau'oli's rooms: {sorted(H.get('rooms', {}))}")
_scenes = [r["roofs"]["_picture"]["f"] for r in H.get("rooms", {}).values()]
check(all(_os.path.exists("assets/3d/alola/" + _os.path.basename(f)[:-4] + ".npz") for f in _scenes),
      f"every Hau'oli room has its own Ultra Moon scene ({len(_scenes)})")
R1 = _tm["HAUOLI_OUTSKIRTS"]   # (11-30 main: the school and Center doors are on the Hau'oli Outskirts, Route 1 split as USUM names it)
_school = {"school", "school_hall", "school_58", "school_2f", "school_59", "school_60", "school_2f_east", "school_61", "center"}
check(_school <= set(R1.get("rooms", {})) and {"school", "center"} <= set(R1.get("inside", {}).values()),
      f"the outskirts' rooms: the Trainers' School (8) and the Pokemon Center ({sorted(R1.get('rooms', {}))})")
_nurse = [p for p in H["rooms"]["center"]["people"] if isinstance(p, dict) and p.get("action") == "HEAL"]
_shop = [p for p in H["rooms"]["center"]["people"] if isinstance(p, dict) and p.get("action") == "SHOP"]
check(len(_nurse) == 1 and len(_shop) == 2, "Hau'oli's Pokemon Center: the nurse heals, two clerks sell")
check(H["exits"].get(">") == "HAUOLI_OUTSKIRTS" and R1["exits"].get("<") == "HAUOLI_CITY" and len(H["edge_to"]) >= 3,
      f"Hau'oli and the outskirts meet on the file's own line ({len(H['edge_to'])} ways east, Route 1 back west)")
check(H["exits"].get("^") == "ALOLA_ROUTE_2", "the north road leads to Route 2")

print("2) walking Hau'oli City")
t = town("HAUOLI_CITY", (94, 26), face=(0, -1))
check(isinstance(t, _WTS) and t.area_key == "HAUOLI_CITY", f"in Hau'oli City on its own map ({type(t).__name__})")
if isinstance(t, _WTS):
    check(t._live() is not None, "Hau'oli draws live from Ultra Moon's own 3D scene")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b1_01_hauoli.png")
    t.step(0, -1); settle(40); t.step(0, -1); settle(40)
    check(getattr(t, "room", None) == "tourist_bureau", f"into the Tourist Bureau by its door ({getattr(t, 'room', None)}, {t.player})")
    if getattr(t, "room", None):
        t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b1_02_bureau.png")
        for _ in range(4):
            t.step(0, 1); settle(30)
        check(getattr(t, "room", None) is None, f"back out onto the street ({getattr(t, 'room', None)}, {t.player})")

print("3) the Pokemon Center")
t = town("HAUOLI_CITY", (36, 27), face=(0, -1))
if isinstance(t, _WTS):
    t.step(0, -1); settle(40); t.step(0, -1); settle(40)
    check(getattr(t, "room", None) == "center", f"into the Pokemon Center ({getattr(t, 'room', None)}, {t.player})")
    if getattr(t, "room", None) == "center":
        t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_b1_03_center.png")

print("4) east onto Route 1")
_e = sorted(H["edge_to"])[0]
ex, ey = (int(v) for v in _e.split(","))
t = town("HAUOLI_CITY", (ex - 1, ey), face=(1, 0))
if isinstance(t, _WTS):
    for _ in range(3):   # (go(): waits out the arrival's season message first)
        if getattr(g.current_state, "area_key", None) != "HAUOLI_CITY" or not hasattr(g.current_state, "step"):
            break
        go(1, 0)
    settle(60)
    t = g.current_state
    check(getattr(t, "area_key", None) == "HAUOLI_OUTSKIRTS", f"Hau'oli's east road leads onto the outskirts ({getattr(t, 'area_key', None)}, {getattr(t, 'player', None)})")

print("5) the outskirts' rooms in the town walker")
t = town("HAUOLI_OUTSKIRTS", (1, 1), room="center")
check(getattr(t, "room", None) == "center", f"the outskirts' Pokemon Center is walked in the town walker ({getattr(t, 'room', None)})")

print("6) the Trainers' School's challenge (Ultra Moon's trainers 21, 22, 24, 436, 485-487)")
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_R = _tm["HAUOLI_OUTSKIRTS"]["rooms"]


def _battles(people):
    out = {}
    for o in people:
        for c in (o if isinstance(o, list) else [o]):
            b = ((c.get("event") or {}).get("battle")) if isinstance(c, dict) else None
            if b:
                out[b["name"]] = b
    return out


_sb = _battles(_R["school"]["people"]) | _battles(_R["school_58"]["people"]) | _battles(_R["school_2f"]["people"])
_want = {"Youth Athlete Hiromi": ([438], [7]), "Youngster Joey": ([2015], [7]), "Preschooler Mia": ([11], [7]),
         "Rising Star Joseph": ([23], [8]), "Teacher Emily": ([728], [10])}
for n, (team, lv) in _want.items():
    b = _sb.get(n) or {}
    check(b.get("team") == team and b.get("levels") == lv, f"{n}: {b.get('team')} Lv. {b.get('levels')} (the file's)")
check((_sb.get("Teacher Emily") or {}).get("team_choice") == {"725": [728], "728": [722], "722": [725]},
      "Emily's starter beats yours (team_choice)")
_jo = [c for o in _R["school"]["people"] for c in (o if isinstance(o, list) else [o])
       if isinstance(c, dict) and (c.get("event") or {}).get("gift_item")]
check(any(c["event"]["gift_item"].get("TM230") for c in _jo), "Joseph gives TM01 Work Up (our TM230)")

print("7) Hau'oli: Team Skull, then Ilima")
for f in ("sm_rotom_dex", "al_school_hiromi", "al_school_joey", "al_school_mia", "al_school_joseph", "al_school_tm",
          "al_school_done"):
    story.story_flags[f] = True
story.story_flags["starter_alola"] = 725
t = town("HAUOLI_CITY", (64, 53), face=(0, -1))
if isinstance(t, _WTS):
    ok = talk(t, "Team Skull Grunt")
    st = until(("TrainerIntroState", "TrainerBattleState"), 200)
    check(ok and type(st).__name__ in ("TrainerIntroState", "TrainerBattleState"), f"the Skull grunt battles ({type(st).__name__})")
    _team = getattr(getattr(st, "next_state", None), "opponent_team", None) or getattr(st, "opponent_team", None) or []
    check(len(_team) == 1 and _team[0].id == 41 and _team[0].level == 9, f"his Zubat, Lv. 9 ({[(p.id, p.level) for p in _team]})")
story.story_flags["al_hauoli_skull"] = True
t = town("HAUOLI_CITY", (64, 53), face=(0, -1))
if isinstance(t, _WTS):
    _il = [c for o in t.people.values() for c in _opts(o) if isinstance(c, dict) and c.get("text") == "Captain Ilima" and t._shown(c)]
    _mv = [((c.get("event") or {}).get("battle") or {}).get("movesets", {}).get("235") for c in _il]
    check(len(_il) == 1 and _mv == [["WATER-GUN", "TACKLE"]], f"with Litten, Ilima's Smeargle knows Water Gun ({_mv})")

print("8) items, wild grass and music from the file")
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_H, _S = _tm["HAUOLI_CITY"], _tm["HAUOLI_OUTSKIRTS"]["rooms"]["school"]
_hb = [p["event"]["gift_item"] for p in _H["people"] if isinstance(p, dict) and p.get("text") == "Poke Ball"]
check({"ETHER": 1} in _hb and {"SUPER_POTION": 1} in _hb, f"Hau'oli's item balls: Ultra Moon's EI records ({_hb})")
check(_H.get("hidden", {}).get("45,50") == "STARDUST" and _H.get("hidden_when", {}).get("69,23") == ["al_nanu_grand_trial"],
      "Hau'oli's hidden Stardust; its Plates wait for Nanu's grand trial")
_sb = [p["event"]["gift_item"] for p in _S["people"] if isinstance(p, dict) and p.get("text") == "Poke Ball"]
check(sorted(map(str, _sb)) == sorted(map(str, [{"ANTIDOTE": 1}, {"POTION": 1}, {"POTION": 1}, {"PARALYZE_HEAL": 1}]))
      and _S.get("hidden", {}).get("13,21") == "GREAT_BALL", f"the school's balls and hidden Great Ball ({_sb})")
_ad = json.load(open("assets/data/alola_area_data.json", encoding="utf-8"))
_gp = _ad["STORY_PROGRESSION"]["HAUOLI_CITY"].get("grass_pool_percentages")
check(_gp and sum(_ad[_gp].values()) == 100 and "676" in _ad[_gp], f"Hau'oli's grass: Ultra Moon's table ({_ad.get(_gp)})")
_mu = json.load(open("assets/audio/music/alola/music.json", encoding="utf-8"))
check(_mu["areas"].get("HAUOLI_CITY") == "nj_c01" and _mu["rooms"].get("HAUOLI_OUTSKIRTS:school") == "nj_school"
      and all(_os.path.exists("assets/audio/music/alola/%s.ogg" % n) for n in ("nj_c01", "nj_school", "nj_harbor", "nj_malasada")),
      "Hau'oli's and the school's own tracks")

print(f"\n##### {len(fails)} failures")
