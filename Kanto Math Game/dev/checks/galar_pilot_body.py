# Galar's walkable pilot (12-06): Sword / Shield's opening on Shield's own maps (2 m a tile, rooms 1 m, live 3D), from a
# new game: you wake in Postwick (Mum), Hop outside, Route 1 to Wedgehurst for Leon's arrival, back to Hop's garden for
# the starter, Hop's first battle, Leon's word; Wedgehurst's Center, shop and rooms; the Route 2 and Weald gates.
# Maps: dev/builders/town_maps/galar.py; events src/world/story_events.py (galar_*). Screenshots dev/checks/out/galar_p*.
# Folds into galar_story when batch 1 lands (Checks, 12-06).
# Glue after harness_head.py:  bash dev/checks/run.sh galar_pilot
import json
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
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
flags = story.story_flags
BATTLES = ("TrainerIntroState", "TrainerBattleState")


def shot(name):
    if isinstance(g.current_state, _WTS) or hasattr(g.current_state, "draw"):
        g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/galar_{name}.png")


print("1) the maps: Shield's own ground, live; the rooms")
for key in ("POSTWICK", "GALAR_ROUTE_1", "WEDGEHURST"):
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(bool(m.get("art")) and pic.startswith("sw_ground/"), f"{key}: {len(m.get('art', [''])[0])} x {len(m.get('art', []))}, scene {pic}")
check(_tm["POSTWICK"]["exits"].get("^") == "GALAR_ROUTE_1" and _tm["GALAR_ROUTE_1"]["exits"].get("^") == "WEDGEHURST",
      "Postwick - Route 1 - Wedgehurst, edge to edge")
check(set(_tm["POSTWICK"].get("rooms", {})) == {"home", "hop_house", "hop_2f"}
      and set(_tm["WEDGEHURST"].get("rooms", {})) == {"center", "lab", "station", "boutique", "house_1", "house_2"},
      "the nine rooms: your house, Hop's two floors; Wedgehurst's Center, lab, station, boutique, two houses")

print("2) a new game in Galar: your room, Mum")
from src.states.menus import StarterSelectionState as _SSS, region_opening_state
for _f in [k for k in flags if k.startswith("gl_") or k.endswith("_galar")]:
    flags.pop(_f, None)
story.player_team = []
story.current_area_key = None
g.walk_town_pos = None; g.walk_town_room = None
story.starting_region = "GALAR"
g.rival_name = "Hop"; g.rival_character = "hop"
st = region_opening_state(g, "GALAR")
g.change_state(st)
until(("WalkTownState",), 1500); settle(200)
t = g.current_state
check(getattr(t, "area_key", None) == "POSTWICK" and getattr(t, "room", None) == "home",
      f"you wake at home in Postwick ({getattr(t, 'area_key', None)}, {getattr(t, 'room', None)}, {getattr(t, 'player', None)})")
check(flags.get("gl_woke"), "the morning scene")
shot("p1_home")
t = town("POSTWICK", (16, 9), room="home")
check(talk(t, "Mum") and "Hop" in " ".join(said), f"Mum sends you out to Hop ({said[:1]})")

print("3) Postwick: Hop; Route 1; Wedgehurst - Leon's arrival")
hd = [int(v) for v in next(k for k, r in _tm["POSTWICK"]["inside"].items() if r == "home").split(",")]
t = town("POSTWICK", (hd[0], hd[1] + 1)); settle(400)
check(flags.get("gl_hop_met"), f"Hop's waiting outside your house ({said[:1]})")
shot("p2_postwick")
t = walked("GALAR_ROUTE_1", (2, 20))
check(getattr(g.current_state, "area_key", None) == "GALAR_ROUTE_1", f"out on Route 1 ({type(g.current_state).__name__})")
pool = g.loader.area_data.get("GALAR_ROUTE_1_PERCENTAGES", {})
check(pool.get("819") == 47 and pool.get("821") == 21, f"Route 1's wild Pokemon as Shield's file has them ({pool})")
shot("p3_route1")
t = town("WEDGEHURST", (9, 32), face=(0, -1)); settle(600)
check(flags.get("gl_leon_arrived"), f"Leon steps off the train at Wedgehurst ({said[:2]})")
shot("p4_wedgehurst")

print("4) Hop's garden: the starters, Hop's battle")
t = town("POSTWICK", (28, 11)); settle(400)
s = until(("StarterSelectionState",), 600)
if not isinstance(s, _SSS):
    t = town("POSTWICK", (28, 11))
    talk(t, "Leon")
    s = until(("StarterSelectionState",), 300)
check(isinstance(s, _SSS) and s.region == "GALAR", f"Leon's three: the starter screen ({type(s).__name__})")
if isinstance(s, _SSS):
    s.load_starters()
    check(sorted(p.id for p in s.starters) == [810, 813, 816], f"Grookey, Scorbunny, Sobble ({[p.id for p in s.starters]})")
    s.selected_idx = [p.id for p in s.starters].index(813); s.complete_selection()
    if getattr(s, "dialogue_box", None) is not None and s.dialogue_box.callback:
        s.dialogue_box.callback()
settle(300)
check(flags.get("received_starter_galar") and story.player_team and story.player_team[0].id == 813
      and story.player_team[0].level == 5, f"Scorbunny, Lv. 5 ({[(p.id, p.level) for p in story.player_team if p]})")
cur = until(BATTLES, 900)
if type(cur).__name__ not in BATTLES:
    t = town("POSTWICK", (24, 13))
    talk(t, "Hop")
    cur = until(BATTLES, 300)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(816, 5)], f"Hop battles you with Sobble, Lv. 5 ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(400)
check(flags.get("gl_hop_battled"), "Hop's battle done")
t = town("POSTWICK", (28, 12)); settle(400)
check(flags.get("gl_pilot_end"), f"Leon's word: on to Wedgehurst and Route 2 ({said[-1:]})")

print("5) Wedgehurst: the Center, the shop, the rooms; the gates")
t = town("WEDGEHURST", (9, 10), room="center")
opts = [c for o in t.people.values() for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
check(any(c.get("action") == "HEAL" for c in opts) and any(c.get("action") == "SHOP" for c in opts),
      "the Pokemon Center heals, and its counter sells")
shot("p5_center")
for rm, (x, y) in {"lab": (11, 19), "station": (10, 5), "boutique": (8, 9), "house_1": (3, 6), "house_2": (3, 6)}.items():
    t = town("WEDGEHURST", (x, y), room=rm)
    check(isinstance(t, _WTS) and getattr(t, "room", None) == rm, f"Wedgehurst's {rm}")
wb = _tm["WEDGEHURST"]["barred"][0]
check(wb["until"]["condition"] == ["gl_hop_battled"] and _tm["WEDGEHURST"]["exits"].get(">") == "GALAR_ROUTE_2",
      "Route 2 opens after Hop's battle (its menu till batch 1)")
pb = _tm["POSTWICK"]["barred"][0]
check(pb["until"]["condition"] == ["gl_weald_open"], "the Slumbering Weald's gate stays shut (batch 1)")

print(f"##### {len(fails)} failures")
