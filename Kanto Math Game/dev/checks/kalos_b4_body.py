# Kalos batch 4 (11-29): Route 8 (Sina and Dexio's Coastal Pokedex, the Dowsing Machine), Ambrette Town (the Fossil Lab,
# Rock Smash, the Aquarium's Old Rod, the gate's Rocky Helmet), Route 9 on Rhyhorn, Glittering Cave (Team Flare, the tag
# battle, the Jaw / Sail Fossil), the Fossil restored, Cyllage City (Grant's Strength, the Bicycle) and Grant's Gym.
# Screenshots: dev/checks/out/kalos_b4_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b4
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b4_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = ["BUG"]
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "xy_cafe_soleil": True, "route7_boss_defeated": True,
              "kalos_version": "X"})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]
B4 = ["KALOS_ROUTE_8", "AMBRETTE_TOWN", "AMBRETTE_GATE", "KALOS_ROUTE_9", "GLITTERING_CAVE", "CYLLAGE_CITY"]

print("1) the maps")
for k in B4:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic, f"{k}: walkable, drawn by X's own 3D scene")
check(_tm["CONNECTING_CAVE"]["exits"]["<"] == "KALOS_ROUTE_8" and set(_tm["KALOS_ROUTE_8"]["exits"].values()) >= {"AMBRETTE_TOWN", "CYLLAGE_CITY", "CONNECTING_CAVE"},
      "Connecting Cave -> Route 8 -> Ambrette and Cyllage")
check(_tm["AMBRETTE_TOWN"]["rooms"]["aquarium"]["exits"].get("<") == "KALOS_ROUTE_8", "the Aquarium's back door opens onto Route 8")
check(_tm["AMBRETTE_GATE"]["exits"].get(">") == "KALOS_ROUTE_9" and _tm["KALOS_ROUTE_9"]["exits"].get("^") == "GLITTERING_CAVE",
      "Ambrette's gate -> Route 9 -> Glittering Cave")
for k in ("KALOS_ROUTE_8", "GLITTERING_CAVE"):
    pool = {t["name"] for t in AREAS[k].get("trainer_pool", [])}
    spots = _tm[k].get("trainer_spots") or []
    check(spots and set(spots) <= pool, f"{k}: {len(spots)} of X's trainers, each with X's team")
check(AREAS["KALOS_ROUTE_8"].get("horde_pool_percentages"), "Route 8 has X's hordes")

print("2) Route 8: Sina and Dexio; the Dowsing Machine")
st = walked("KALOS_ROUTE_8", (64, 23))
go(0, -1)
settle(500)
check(flags.get("xy_coastal_dex"), f"Sina and Dexio power up the Pokedex ({said[:1]})")
shot("01_route8")
st = walked("KALOS_ROUTE_8", (56, 67))
person = next((xy for xy, o in st.run.floor.people.items() if "Swimmer on the beach" in json.dumps(o)), None) if hasattr(st.run.floor, "people") else None
check(_tm["KALOS_ROUTE_8"]["people"] and any("DOWSING_MACHINE" in json.dumps(o) for o in _tm["KALOS_ROUTE_8"]["people"]),
      "a swimmer on the beach gives the Dowsing Machine")

print("3) Ambrette Town")
st = town("AMBRETTE_TOWN", (9, 14), room="fossil_lab", face=(0, -1))
settle(500)
check(flags.get("xy_fossil_lab") and any("Glittering Cave" in s for s in said), f"the Fossil Lab; your rival heads for Glittering Cave ({said[:1]})")
shot("02_fossil_lab")
st = town("AMBRETTE_TOWN", (28, 10))
check(talk(st, "Girl by the Pokemon Center") and story.inventory.get("HM_ROCK_SMASH", 0) >= 1, "TM94, Rock Smash, by the Pokemon Center")
st = town("AMBRETTE_TOWN", (5, 7), room="aquarium")
check(talk(st, "Fisherman by the Magikarp statue") and story.inventory.get("OLD_ROD", 0) >= 1, "the Aquarium's fisherman: an Old Rod")
st = town("AMBRETTE_GATE", (5, 5))
check(talk(st, "Scientist") and story.inventory.get("ROCKY_HELMET", 0) >= 1, "the gate's scientist: a Rocky Helmet")
shot("03_ambrette_gate")

print("4) Route 9 and Glittering Cave")
st = walked("KALOS_ROUTE_9", (4, 13))
check(type(st).__name__ == "DungeonState", "Route 9 is walked")
shot("04_route9")
st = walked("GLITTERING_CAVE", (40, 1))
go(0, -1)
cur = until(BATTLES, 1500)
t = team_of(cur)
check(type(cur).__name__ in BATTLES and (554, 23) in t and (240, 23) in t,
      f"deep in the cave your rival joins you against two Team Flare Grunts ({type(cur).__name__}, {t}; {said[:1]})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
check(flags.get("xy_glitter_tag"), "the tag battle won")
shot("05_glittering")
_asst = next(c for o in _tm["GLITTERING_CAVE"]["rooms"]["b1f"]["people"] for c in _opts(o)
             if isinstance(c, dict) and c.get("text") == "Fossil assistant" and "choose" in c.get("event", {}))
_ch = _asst["event"]["choose"]
check([c["value"] for c in _ch["choices"]] == ["JAW_FOSSIL", "SAIL_FOSSIL"] and _ch.get("gift"), "the assistant offers the Jaw or the Sail Fossil")
story.inventory["JAW_FOSSIL"] = 1; flags["xy_fossil_got"] = True   # (the pick itself: common.py's choose, as Orange's Bay Cave)
flags["xy_fossil_got"] = True
st = town("AMBRETTE_TOWN", (9, 8), room="fossil_lab")
settle(200)   # (the season's greeting first)
_ok = talk(st, "Fossil restorer")
print("   ..  restorer:", _ok, said[:2], [(p.id, p.level) for p in story.player_team if p], [(p.id, p.level) for p in story.pc_pokemon if p][-2:])
check(_ok and any(p.id == 696 and p.level == 20 for p in list(story.player_team) + list(story.pc_pokemon) if p), "the Fossil Lab restores it: Tyrunt, Lv. 20")

print("5) Cyllage City and Grant's Gym")
st = town("CYLLAGE_CITY", (75, 71), face=(0, -1))
go(0, -1, 2)
settle(500)
check(flags.get("xy_grant_strength") and story.inventory.get("HM_STRENGTH", 0) >= 1, f"Grant gives you Strength after the race ({said[:1]})")
shot("06_cyllage")
st = town("CYLLAGE_CITY", (8, 7), room="cycle_shop")
check(talk(st, "Cycle shop owner") and story.inventory.get("BICYCLE", 0) >= 1, "the cycle shop's quiz: a Bicycle")
gl = AREAS["CYLLAGE_CITY"]["gym"]["leader"]
check(gl["team"] == [698, 696] and gl["levels"] == [25, 25] and gl["badge_reward"] == "CLIFF" and gl["rewards"].get("TM036"),
      "Grant: X's Amaura and Tyrunt, Lv. 25; the Cliff Badge; TM39 Rock Tomb (TM036 here)")
st = town("CYLLAGE_CITY", (19, 34), room="gym", face=(0, -1))
check(st.gym_closed() is None, "with the Fossil found, Grant's Gym is open")
gt = [c.get("text") for o in _tm["CYLLAGE_CITY"]["rooms"]["gym"]["people"] for c in _opts(o) if isinstance(c, dict)]
check({"Hiker Bernard", "Hiker Craig", "Rising Star Didier", "Rising Star Manon"} <= set(gt), "the Gym's four climbers, as X has them")
shot("07_gym")

print("6) X's music")
st = town("CYLLAGE_CITY", (75, 71))
for area, want in (("AMBRETTE_TOWN", "t_02"), ("CYLLAGE_CITY", "c_03")):
    story.current_area_key = area; g.walk_town_room = None
    p = g.music.region_track("town", "KALOS") or ""
    check(p.replace("\\", "/").endswith("music/kalos/%s.ogg" % want), f"{area} plays X's own {want}")

print(f"##### {len(fails)} failures")
