# Kalos batch 2 (11-29): Lumiose City's first visit, as X splits it - Route 4's gate (Dexio's TM27), South Boulevard's two
# halves from X's rails, Sina's welcome, Sycamore's Lab (the lift, the Luxury Balls, Sycamore's battle, the Kanto starter
# and its Mega Stone, False Swipe), Lysandre on the way out, Cafe Soleil (Lysandre, Diantha, the rival's challenge), the
# blackout's guards, Route 5's gate (Mr. Bonding). Screenshots: dev/checks/out/kalos_b2_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b2
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b2_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = ["BUG"]
flags.update({"xy_woke": True, "xy_mom_morning": True, "xy_met_neighbors": True, "received_starter_kalos": True,
              "xy_pokedex_given": True, "xy_aquacorde_done": True, "xy_route2_lesson": True, "xy_forest_done": True,
              "xy_alexa": True, "xy_sina_dexio": True, "kalos_version": "X"})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
LUM = ["LUMIOSE_GATE_SOUTH", "LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST", "LUMIOSE_GATE_WEST"]


def here():
    st = g.current_state
    return story.current_area_key, getattr(st, "room", None), tuple(getattr(st, "player", ()) or ())


print("1) the maps: X's rails and rooms, X's scenes")
for k in LUM:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic, f"{k}: walkable, drawn by X's own 3D scene")
check(_tm["KALOS_ROUTE_4"]["exits"]["^"] == "LUMIOSE_GATE_SOUTH" and _tm["LUMIOSE_GATE_SOUTH"]["exits"] == {"^": "LUMIOSE_CITY", "v": "KALOS_ROUTE_4"},
      "Route 4 -> X's gate -> South Boulevard")
check(set(_tm["LUMIOSE_CITY"]["rooms"]) >= {"center", "lab", "lab_2f", "lab_3f"} and "cafe_soleil" in _tm["LUMIOSE_SOUTH_WEST"]["rooms"],
      "the Center, the Lab's three floors, Cafe Soleil")
check(_tm["LUMIOSE_GATE_WEST"]["exits"].get("<") == "KALOS_ROUTE_5", "Route 5's gate leads on (batch 3)")
st = town("LUMIOSE_CITY", (47, 72))
check(st._live() is not None, "South Boulevard is drawn live from X's own scene")
shot("01_south_boulevard")

print("2) Route 4's gate: Dexio's TM27; Sina's welcome")
st = town("LUMIOSE_GATE_SOUTH", (5, 13), face=(0, -1))
settle(400)
check(flags.get("xy_dexio_tm") and story.inventory.get("TM274", 0) >= 1, f"Dexio gives you TM27, Return ({said[:1]})")
shot("02_gate")
st = town("LUMIOSE_CITY", (131, 63))
settle(400)
check(flags.get("xy_lumiose_arrived"), f"Sina welcomes you to the City of Light ({said[:1]})")

print("3) Sycamore's Lab")
st = town("LUMIOSE_CITY", (9, 2), room="lab", face=(0, -1))
go(0, -1)
settle(80)
check(here()[1] == "lab_3f", f"the lift takes you to the third floor ({here()})")
st = town("LUMIOSE_CITY", (11, 5), room="lab_3f")
cur = until(BATTLES, 1500)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(1, 10), (4, 10), (7, 10)],
      f"Sycamore battles you: Bulbasaur, Charmander, Squirtle, Lv. 10 ({team_of(cur)}; {said[:1]})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
st = town("LUMIOSE_CITY", (11, 5), room="lab_3f")
pick = until(("PickListState",), 800)
check(type(pick).__name__ == "PickListState", f"then you pick one of the Kanto three ({type(pick).__name__})")
if type(pick).__name__ == "PickListState":
    said.clear()
    pick.pick(4)
    settle(200)
check(any(p.id == 4 and p.level == 10 for p in story.player_team) and story.inventory.get("CHARIZARDITE_X", 0) == 1,
      "Charmander, Lv. 10, and its Mega Stone - Charizardite X in X")
settle(600)
check(flags.get("xy_lab_done") and any("Camphrier" in s for s in said), f"Tierno and Trevor arrive; Sycamore sends you to Camphrier ({[s for s in said if 'Camphrier' in s][:1]})")
shot("03_lab_3f")
st = town("LUMIOSE_CITY", (11, 5), room="lab_3f")
check(talk(st, "Scientist by the desk") and story.inventory.get("TM057", 0) >= 1, "the third floor's scientist: TM54, False Swipe (TM057 here)")
st = town("LUMIOSE_CITY", (4, 7), room="lab_2f")
check(talk(st, "Scientist by the plants") and story.inventory.get("LUXURY_BALL", 0) >= 5, "the second floor's scientist: five Luxury Balls")
st = town("LUMIOSE_CITY", (11, 10), room="lab")
settle(800)
check(flags.get("xy_met_lysandre") and any("Cafe Soleil" in s for s in said) and any("Lysandre" in s for s in said),
      f"Lysandre on the ground floor; Serena asks to meet at Cafe Soleil ({said[:1]})")

print("4) Cafe Soleil; the blackout; Route 5's gate")
st = town("LUMIOSE_SOUTH_WEST", (6, 12), room="cafe_soleil", face=(0, -1))
settle(900)
check(flags.get("xy_cafe_soleil") and any("Diantha" in s for s in said), f"Lysandre and Diantha at Cafe Soleil; Serena's challenge ({said[:1]})")
shot("04_cafe_soleil")
guards = [o for m in (_tm["LUMIOSE_CITY"], _tm["LUMIOSE_SOUTH_WEST"]) for o in m["people"] if isinstance(o, dict) and o.get("text") == "Guard"]
check(len(guards) == 2 and all("blackout" in o["event"]["lines"][0] for o in guards), "the blackout's guards keep the avenues and the north shut")
st = town("LUMIOSE_GATE_WEST", (13, 5), face=(-1, 0))
settle(400)
check(flags.get("xy_mr_bonding"), f"Mr. Bonding in Route 5's gate ({said[:1]})")
st = town("LUMIOSE_SOUTH_WEST", (42, 128))
check(st._live() is not None, "the boulevard's west side is drawn live too")
shot("05_south_west")

print("5) X's music")
for area, want in (("LUMIOSE_CITY", "c_02"), ("LUMIOSE_GATE_SOUTH", "gate")):
    story.current_area_key = area; g.walk_town_room = None
    p = g.music.region_track("town", "KALOS") or ""
    check(p.replace("\\", "/").endswith("music/kalos/%s.ogg" % want), f"{area} plays X's own {want}")

print(f"##### {len(fails)} failures")
