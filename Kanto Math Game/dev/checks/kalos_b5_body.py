# Kalos batch 5 (11-29): Route 10 (the menhirs, Team Flare), Geosenge Town (Korrina's two Lucario), Route 11 (Sycamore's
# Holo Clip), Reflection Cave (Tierno's Flash), Shalour City (the Intriguing Stone), the Tower of Mastery (the guru, your
# rival's battle), Korrina's roller Gym, and the Mega Ring with Lucario on the tower's balcony.
# Screenshots: dev/checks/out/kalos_b5_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b5
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b5_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = ["BUG", "CLIFF"]
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "xy_cafe_soleil": True, "route7_boss_defeated": True,
              "xy_fossil_got": True, "kalos_version": "X"})
story.inventory["HM_STRENGTH"] = 1
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]
B5 = ["KALOS_ROUTE_10", "GEOSENGE_TOWN", "KALOS_ROUTE_11", "REFLECTION_CAVE", "SHALOUR_CITY"]
ALL = lambda: list(story.player_team) + list(story.pc_pokemon)   # noqa: E731

print("1) the maps")
for k in B5:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic, f"{k}: walkable, drawn by X's own 3D scene")
check("KALOS_ROUTE_10" in _tm["CYLLAGE_CITY"]["exits"].values() and _tm["KALOS_ROUTE_10"]["exits"].get("^") == "GEOSENGE_TOWN",
      "Cyllage -> Route 10 -> Geosenge")
check({"KALOS_ROUTE_10", "KALOS_ROUTE_11"} <= set(_tm["GEOSENGE_TOWN"]["exits"].values())
      and _tm["KALOS_ROUTE_11"]["exits"].get("^") == "REFLECTION_CAVE"
      and _tm["REFLECTION_CAVE"]["exits"].get(">") == "SHALOUR_CITY", "Geosenge -> Route 11 -> Reflection Cave -> Shalour")
for k in ("KALOS_ROUTE_10", "KALOS_ROUTE_11", "REFLECTION_CAVE"):
    pool = {t["name"] for t in AREAS[k].get("trainer_pool", [])}
    spots = list(_tm[k].get("trainer_spots") or [])
    for r in (_tm[k].get("rooms") or {}).values():
        spots += r.get("trainer_spots") or []
    check(spots and set(spots) <= pool, f"{k}: {len(spots)} of X's trainers, each with X's team")
pairs = [t for k in B5 for t in AREAS[k].get("trainer_pool", []) if " & " in t["name"]]
check(pairs and all(t.get("double") for t in pairs), f"the pairs battle two at once ({[t['name'] for t in pairs]})")
check(all(_tm["REFLECTION_CAVE"]["rooms"][r].get("wild_tables") for r in ("b1f", "b2f")), "Reflection Cave's lower floors keep its wild Pokemon")

print("2) Geosenge Town: Korrina")
st = town("GEOSENGE_TOWN", (42, 58), face=(1, 0))
settle(300)   # (the season's greeting first)
st = g.current_state
go(1, 0, 2)
cur = until(BATTLES, 1500)
t = team_of(cur)
check(type(cur).__name__ in BATTLES and t.count((448, 25)) == 2, f"Korrina stops you with her two Lucario, Lv. 25 ({type(cur).__name__}, {t}; {said[:1]})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
check(flags.get("xy_korrina_geosenge_battled"), "Korrina beaten; on to Shalour")
shot("01_geosenge")
st = town("GEOSENGE_TOWN", (9, 12), room="center")
settle(200)
check(talk(st, "Monsieur"), "the Center's Monsieur (TM66 Payback waits on the Journal's Feat swap: clean-journal-kalos-payback-feat)")
st = town("GEOSENGE_TOWN", (5, 9), room="house_stone")
settle(200)
check(talk(st, "Scientist") and story.inventory.get("EVERSTONE", 0) >= 1, "the house by the Center: an Everstone")

print("3) Route 11 and Reflection Cave")
st = walked("KALOS_ROUTE_11", (25, 18))
settle(300)
go(1, 0, 2)
settle(500)
check(flags.get("xy_holo_clip"), f"near the cave, Sycamore's Holo Clip ({said[-1:]})")
shot("02_route11")
b1 = _tm["REFLECTION_CAVE"]["rooms"]["b1f"]
check(any("TM291" in json.dumps(o) and "Tierno" in json.dumps(o) for o in b1["people"]), "Tierno waits on B1F with TM70 (Flash)")
st = walked("REFLECTION_CAVE", (41, 51))
go(1, 0)
settle(300)
shot("03_reflection")

print("4) Shalour City and the Tower of Mastery")
st = town("SHALOUR_CITY", (35, 114), face=(0, -1))
go(0, -1, 2)
settle(600)
check(flags.get("xy_intriguing_stone") and story.inventory.get("INTRIGUING_STONE", 0) >= 1,
      f"on the beach Tierno hands you the Intriguing Stone ({said[-1:]})")
shot("04_shalour")
st = town("SHALOUR_CITY", (6, 11), room="guru")
cur = until(BATTLES, 2500)
t = team_of(cur)
check(type(cur).__name__ in BATTLES and (678, 28) in t and (359, 28) in t and any(lv == 30 for _s, lv in t),
      f"the guru has one Mega Ring - your rival battles you for it ({type(cur).__name__}, {t})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
check(flags.get("xy_tower_rival_battled"), "your rival beaten; now Korrina's Gym")
shot("05_guru")
gl = AREAS["SHALOUR_CITY"]["gym"]["leader"]
check(gl["team"] == [619, 67, 701] and gl["levels"] == [29, 28, 32] and gl["badge_reward"] == "RUMBLE" and gl["rewards"].get("TM293"),
      "Korrina: X's Mienfoo, Machoke and Hawlucha; the Rumble Badge; TM98 Power-Up Punch (TM293 here)")
st = town("SHALOUR_CITY", (58, 60), room="gym", face=(0, -1))
check(st.gym_closed() is None, "after the tower, Korrina's Gym is open")
gt = [c.get("text") for o in _tm["SHALOUR_CITY"]["rooms"]["gym"]["people"] for c in _opts(o) if isinstance(c, dict)]
check({"Roller Skater Shun", "Roller Skater Rolanda", "Roller Skater Dash", "Roller Skater Kate"} <= set(gt), "the Gym's four roller skaters, as X has them")
shot("06_gym")
st = town("SHALOUR_CITY", (8, 9), room="house_bell")
settle(200)
check(talk(st, "Madame") and story.inventory.get("SOOTHE_BELL", 0) >= 1, "west of the Center: a Soothe Bell")
st = town("SHALOUR_CITY", (8, 9), room="tower_4f")
settle(200)
check(talk(st, "Ace Trainer") and story.inventory.get("TM039", 0) >= 1, "the tower's Ace Trainer: TM47 (Low Sweep)")

print("5) the balcony: the Mega Ring and Lucario")
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE"]
st = town("SHALOUR_CITY", (1, 13), room="tower_top")
settle(1200)
luc = [p for p in ALL() if p and p.id == 448]
check(story.inventory.get("MEGA_RING", 0) >= 1 and luc and luc[-1].level == 32 and getattr(luc[-1], "held_item", None) == "LUCARIONITE",
      f"Korrina gives you the Mega Ring - and a Lucario holding the Lucarionite ({said[-2:]})")
shot("07_balcony")
st = town("SHALOUR_CITY", (11, 14), room="tower_top", face=(1, 0))
settle(200)
talk(st, "Korrina")
cur = until(BATTLES, 1500)
t = team_of(cur)
check(type(cur).__name__ in BATTLES and t == [(448, 32)], f"then Mega Evolution against Mega Evolution: her Lucario, Lv. 32 ({t})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
check(flags.get("xy_korrina_mega_battled"), "Korrina beaten on the balcony")

print("6) X's music")
for area, at, room, want in (("GEOSENGE_TOWN", (42, 58), None, "t_04"), ("SHALOUR_CITY", (35, 114), None, "c_04"),
                             ("SHALOUR_CITY", (20, 30), "tower", "m_tower")):
    st = town(area, at, room=room)
    p = g.music.region_track("town", "KALOS") or ""
    check(p.replace("\\", "/").endswith("music/kalos/%s.ogg" % want), f"{area}{':' + room if room else ''} plays X's own {want}")

print(f"##### {len(fails)} failures")
