# Kalos batch 6 (11-30): Shalour's gate (your rival's Surf), Route 12 (Lapras, the ranch), Azure Bay, Coumarine City
# (the bay, the monorail, Hillcrest: Sycamore's Fly, your rival's Mega Evolution battle, Ramos's Gym), Coumarine's gate
# (the Mountain Pokedex), Route 13 (the Power Plant Pass) and the Kalos Power Plant (Team Flare, Aliana).
# Screenshots: dev/checks/out/kalos_b6_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b6
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b6_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE"]
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "xy_cafe_soleil": True, "route7_boss_defeated": True,
              "xy_fossil_got": True, "kalos_version": "X", "xy_tower_rival_battled": True, "xy_korrina_mega_battled": True,
              "xy_mega_ring_got": True, "xy_mega_ring": True})
story.inventory["MEGA_RING"] = 1
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]
B6 = ["KALOS_ROUTE_12", "AZURE_BAY", "COUMARINE_CITY", "KALOS_ROUTE_13", "KALOS_POWER_PLANT"]
CM = _tm["COUMARINE_CITY"]

print("1) the maps")
for k in B6:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic, f"{k}: walkable, drawn by X's own 3D scene")
gate12 = _tm["SHALOUR_CITY"]["rooms"]["gate"]
check(gate12["exits"].get(">") == "KALOS_ROUTE_12" and _tm["KALOS_ROUTE_12"]["exits"].get("<") == "SHALOUR_CITY",
      "Shalour's east gate -> Route 12")
check("COUMARINE_CITY" in _tm["KALOS_ROUTE_12"]["exits"].values() and _tm["KALOS_ROUTE_12"]["exits"].get("^") == "AZURE_BAY"
      and _tm["AZURE_BAY"]["exits"].get("v") == "KALOS_ROUTE_12", "Route 12 -> Coumarine, and north across the water to Azure Bay")
from src.dungeon.art import EXIT_CHARS as _EC; from src.states.overworld.walk_town import MORE_EXIT_CHARS as _MEC   # (a letter the walked
_way = lambda r, to: [c for c, t in CM["rooms"][r]["exits"].items() if t == to and c in _EC | _MEC]   #  room reads: "r" never was one)
check(_way("seaside", "ROOM:hill_station") and _way("hill_station", "ROOM:seaside"),
      "the monorail: Seaside Station <-> Hillcrest Station")
check(CM["rooms"]["gate"]["exits"].get("v") == "KALOS_ROUTE_13" and _tm["KALOS_ROUTE_13"]["exits"].get("^") == "COUMARINE_CITY"
      and _tm["KALOS_ROUTE_13"]["exits"].get("p") == "KALOS_POWER_PLANT", "Hillcrest's gate -> Route 13 -> the Power Plant")
for k in ("KALOS_ROUTE_12", "AZURE_BAY", "KALOS_POWER_PLANT"):
    pool = {t["name"] for t in AREAS[k].get("trainer_pool", [])}
    spots = list(_tm[k].get("trainer_spots") or [])
    for r in (_tm[k].get("rooms") or {}).values():
        spots += r.get("trainer_spots") or []
    check(spots and set(spots) <= pool, f"{k}: {len(spots)} of X's trainers, each with X's team")
r13 = _tm["KALOS_ROUTE_13"]
check(len((r13.get("wild_patches") or {}).get("rough", [])) > 50 and ((AREAS["KALOS_ROUTE_13"].get("wild_tables") or {}).get("ALL") or {}).get("rough"),
      "Route 13's dirt patches: X's rough-terrain Pokemon")
check(r13.get("hidden", {}).get("32,64") == "POWER_PLANT_PASS"   # (11-30: X's own tile, from its hidden-item table - xhidden.py)
      and any(b.get("item") == "POWER_PLANT_PASS" and [20, 52] in b["tiles"] for b in r13.get("barred", [])),
      "the Power Plant Pass lies where X hides it, by the grunt's bridge; the door won't open without it")

print("2) Shalour's gate: Surf")
st = town("SHALOUR_CITY", (8, 5), room="gate")
settle(800)
check(story.inventory.get("HM_SURF", 0) >= 1 and flags.get("xy_surf"), f"your rival hands you HM03 Surf ({said[-2:]})")
shot("01_gate")

print("3) Coumarine: the bay, Sycamore, the monorail")
st = town("COUMARINE_CITY", (33, 33), face=(0, -1))
settle(300)
check(talk(st, "Fisherman") and story.inventory.get("GOOD_ROD", 0) >= 1, "the pier's Fisherman: the Good Rod")
shot("02_bay")
st = town("COUMARINE_CITY", (5, 13), room="seaside")
settle(1000)
check(story.inventory.get("HM_FLY", 0) >= 1 and flags.get("xy_fly"), f"in Seaside Station, Sycamore gives you HM02 Fly ({said[-1:]})")
shot("03_seaside")

print("4) Hillcrest: your rival, Ramos")
st = town("COUMARINE_CITY", (6, 12), room="hillcrest", face=(0, -1))
settle(200)
st = g.current_state
go(0, -1, 3)
cur = until(BATTLES, 2500)
t = team_of(cur)
check(type(cur).__name__ in BATTLES and (678, 31) in t and (359, 31) in t and any(lv == 33 for _s, lv in t),
      f"outside the Gym your rival wants to see Mega Evolution: Meowstic, Absol Lv. 31, starter Lv. 33 ({type(cur).__name__}, {t})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
check(flags.get("xy_coumarine_rival_battled"), "your rival beaten")
shot("04_hillcrest")
gl = AREAS["COUMARINE_CITY"]["gym"]["leader"]
check(gl["team"] == [189, 70, 673] and gl["levels"] == [30, 31, 34] and gl["badge_reward"] == "PLANT" and gl["rewards"].get("TM081"),
      "Ramos: X's Jumpluff, Weepinbell and Gogoat; the Plant Badge; TM86 Grass Knot (TM081 here)")
st = town("COUMARINE_CITY", (59, 81), room="gym", face=(0, -1))
check(st.gym_closed() is None, "with the Rumble Badge, Ramos's Gym is open")
gt = [c.get("text") for o in CM["rooms"]["gym"]["people"] for c in _opts(o) if isinstance(c, dict)]
check({"Pokemon Ranger Chaise", "Pokemon Ranger Brooke", "Pokemon Ranger Twiggy", "Pokemon Ranger Maurice"} <= set(gt),
      "the Gym's four Pokemon Rangers, as X and Bulbapedia have them")
shot("05_gym")

print("5) the gate to Route 13: the Mountain Pokedex")
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT"]
st = town("COUMARINE_CITY", (4, 11), room="gate", face=(0, -1))
settle(200)
st = g.current_state
go(0, -1, 3)
settle(900)
check(flags.get("xy_mountain_dex"), f"Sina and Dexio add the Mountain Kalos Pokedex ({said[-2:]})")
shot("06_gate13")

print("6) the Power Plant")
pp = _tm["KALOS_POWER_PLANT"]
hall = pp["rooms"]["hall"]
ev = [c.get("event") for o in hall["people"] for c in _opts(o) if isinstance(c, dict) and c.get("event")]
adm = next((e for e in ev if e.get("flag") == "xy_plant_admin_battled"), {})
ali = next((e for e in ev if e.get("flag") == "kalos_power_plant_cleared"), {})
check(adm.get("battle", {}).get("team") == [229] and adm["battle"]["levels"] == [36], "the Team Flare Admin's Houndoom, Lv. 36")
check(ali.get("battle", {}).get("team") == [262] and ali["battle"]["levels"] == [38], "Aliana's Mightyena, Lv. 38 - beating her restores the power")
check(any(e.get("gift_item", {}).get("FULL_RESTORE") == 2 and e.get("heal") for e in ev), "the masked Defenders of Kalos heal you and give 2 Full Restores")
check("kalos_power_plant_cleared" in AREAS["LUMIOSE_CENTRICO"]["gym"]["requirements"].get("flags", []), "Clemont's Gym waits on the power")
st = walked("KALOS_POWER_PLANT", (4, 60))
settle(100)
check(type(st).__name__ == "DungeonState", f"the Power Plant walks ({type(st).__name__})")
shot("07_plant")

print("7) X's music")
for area, at, room, want in (("COUMARINE_CITY", (33, 33), None, "c_05"), ("COUMARINE_CITY", (6, 12), "hillcrest", "c_05"),
                             ("COUMARINE_CITY", (4, 11), "gate", "gate")):
    st = town(area, at, room=room)
    p = g.music.region_track("town", "KALOS") or ""
    check(p.replace("\\", "/").endswith("music/kalos/%s.ogg" % want), f"{area}{':' + room if room else ''} plays X's own {want}")
mj = json.load(open("assets/audio/music/kalos/music.json", encoding="utf-8"))
check(mj["areas"].get("KALOS_POWER_PLANT") == "d_05" and mj["areas"].get("KALOS_ROUTE_13") == "r_d", "the Power Plant's own d_05; Route 13's r_d (X's map-track table)")

print(f"##### {len(fails)} failures")
