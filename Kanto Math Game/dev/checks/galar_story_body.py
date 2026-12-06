# Galar's walked story (12-06): Sword / Shield's opening on Shield's own maps (2 m a tile, rooms 1 m, live 3D), from a
# new game. The pilot: you wake in Postwick (Mum), Hop outside, Route 1 to Wedgehurst for Leon's arrival, back to Hop's
# garden for the starter, Hop's first battle; Wedgehurst's Center, shop and rooms. Batch 1: the crash, the Slumbering
# Weald (three wild Pokemon, the mist battle you can't win or lose, Leon), Sonia's Pokedex, Route 2 (Leon's Poke Balls,
# its trainers, Hop's second battle at Magnolia's), the Dynamax Band, Hop's TM, the train.
# Maps: dev/builders/town_maps/galar.py; events src/world/story_events.py (galar_*), src/world/galar_story.py.
# Screenshots dev/checks/out/galar_p*. Only what galar_playthrough can't show, once it exists (Checks, 12-06).
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story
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
for key in ("POSTWICK", "GALAR_ROUTE_1", "WEDGEHURST", "GALAR_ROUTE_2", "GALAR_ROUTE_2_LAKESIDE", "SLUMBERING_WEALD"):
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(bool(m.get("art")) and pic.startswith("sw_ground/"), f"{key}: {len(m.get('art', [''])[0])} x {len(m.get('art', []))}, scene {pic}")
check(_tm["POSTWICK"]["exits"].get("^") == "GALAR_ROUTE_1" and _tm["GALAR_ROUTE_1"]["exits"].get("^") == "WEDGEHURST",
      "Postwick - Route 1 - Wedgehurst, edge to edge")
check(set(_tm["POSTWICK"].get("rooms", {})) == {"home", "hop_house", "hop_2f"}
      and set(_tm["WEDGEHURST"].get("rooms", {})) == {"center", "lab", "station", "boutique", "house_1", "house_2"},
      "the nine rooms: your house, Hop's two floors; Wedgehurst's Center, lab, station, boutique, two houses")
check(_tm["WEDGEHURST"]["exits"].get(">") == "GALAR_ROUTE_2" and _tm["GALAR_ROUTE_2"]["exits"].get("<") == "WEDGEHURST"
      and _tm["POSTWICK"]["exits"].get("g") == "SLUMBERING_WEALD" and _tm["SLUMBERING_WEALD"]["exits"].get("g") == "POSTWICK"
      and set(_tm["GALAR_ROUTE_2"].get("rooms", {})) == {"magnolia", "magnolia_2"},
      "batch 1's joins: Wedgehurst - Route 2 (its lakeside), Postwick - the Weald; Magnolia's house and back room")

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
check(pool.get("819") == 47 and pool.get("821") == 21 and g.loader.area_data["STORY_PROGRESSION"]["GALAR_ROUTE_1"].get(
    "grass_pool_percentages") == "GALAR_ROUTE_1_PERCENTAGES", f"Route 1's wild Pokemon as Shield's file has them, in its grass ({pool})")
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
check(type(cur).__name__ in BATTLES and team_of(cur) == [(831, 3), (810, 5)],
      f"Hop battles you with Wooloo, then Grookey - the one weak to Scorbunny ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(400)
check(flags.get("gl_hop_battled"), "Hop's battle done")
t = town("POSTWICK", (28, 12)); settle(400)
check(flags.get("gl_weald_open"), "the crash: the Weald's gate is open, the Wooloo gone in")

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
check(wb["until"]["condition"] == ["gl_pokedex"], "Route 2 opens once Sonia's given you the Pokedex")
pb = _tm["POSTWICK"]["barred"][0]
check(pb["until"]["condition"] == ["gl_weald_open"] and [2, 26] in pb["tiles"], "the Slumbering Weald's gate: shut till the crash")

print("6) the Slumbering Weald: Hop, three wild Pokemon, the Pokemon in the mist, Leon")
from src.world import galar_story as _gs
t = walked("SLUMBERING_WEALD", (64, 108)); settle(300)
check(flags.get("gl_weald_in"), f"in through the gate after the Wooloo ({said[:1]})")
shot("p6_weald")
for n, (xy, want) in enumerate((((56, 113), (819, 3)), ((41, 124), (821, 4)), ((31, 127), (819, 4))), 1):
    t = walked("SLUMBERING_WEALD", xy); settle(200)
    b = until(("WildBattleState",), 600)
    ok = type(b).__name__ == "WildBattleState" and (int(b.opponent_pokemon.id), int(b.opponent_pokemon.level)) == want
    check(ok and flags.get("gl_weald_w%d" % n), f"wild Pokemon {n} jumps out: {want} ({type(b).__name__})")
    if hasattr(b, "on_flee_complete"):
        b.on_flee_complete(); settle(100)
t = walked("SLUMBERING_WEALD", (24, 95)); settle(200)
b = until(("MistBattle",), 600)
check(type(b).__name__ == "MistBattle" and int(b.opponent_pokemon.id) == 889 and b.opponent_pokemon.display_name == "?????",
      f"the Pokemon in the mist: Shield's Zamazenta, shown as ????? ({type(b).__name__})")
if type(b).__name__ == "MistBattle":
    hp = b.opponent_hp
    dmg, lines, _ = b._use_move(b.player_pokemon, b.opponent_pokemon, "TACKLE", "YOU", "FOE", b.opp_max_hp, b.opponent_hp)
    dmg2, lines2, _ = b._use_move(b.opponent_pokemon, b.player_pokemon, "TACKLE", "FOE", "YOU", b.player_max_hp, b.player_hp)
    check(dmg == 0 and dmg2 == 0 and "mist" in " ".join(lines), f"your moves pass through it; it only howls ({lines[-1:]}, {lines2[:1]})")
    b.handle_run()
    check("escape" in " ".join(b.dialogue_box.text_lines or []), "no running from it")
    b.dialogue_box.callback = None
    b.turn_count = b.mist_turns - 1
    b.chosen_move = b._battle_moves(b.player_pokemon)[0]
    b.resolve_turn(True)
    check(b._mist_over in b.turn_actions, "after three turns the mist ends it")
    b.turn_actions.clear(); b._mist_over(); settle(5)
    b.dialogue_box.callback and b.dialogue_box.callback()
    settle(500)
t = g.current_state
check(flags.get("gl_weald_mist") and flags.get("gl_weald_done") and getattr(t, "area_key", None) == "POSTWICK"
      and getattr(t, "room", None) == "home", f"Leon finds you and takes you home ({getattr(t, 'area_key', None)}, {getattr(t, 'room', None)}, {said[-1:]})")

print("7) Wedgehurst: Leon and Sonia at the lab - the Pokedex; Route 2 opens")
t = town("WEDGEHURST", (9, 32)); settle(400)
check(flags.get("gl_wh_lab"), f"Hop points you to the lab ({said[:1]})")
t = town("WEDGEHURST", (24, 25), room="lab"); settle(600)
check(flags.get("gl_pokedex"), f"Sonia's Pokedex ({said[-2:]})")

print("8) Route 2: Leon's Poke Balls, the trainers, Hop's second battle, the endorsement, the Dynamax Band")
balls = getattr(story, "balls_left", 0)
t = walked("GALAR_ROUTE_2", (4, 90)); settle(500)
check(flags.get("gl_r2_balls") and getattr(story, "balls_left", 0) >= balls + 20, f"Leon's 20 Poke Balls ({balls} -> {getattr(story, 'balls_left', 0)})")
shot("p8_route2")
pool = {tr["name"]: tr for tr in g.loader.area_data["STORY_PROGRESSION"]["GALAR_ROUTE_2"]["trainer_pool"]}
check(sorted(_tm["GALAR_ROUTE_2"]["trainer_spots"]) == ["Lass Lauren", "Youngster Benjamin", "Youngster Jake"]
      and all(n in pool for n in _tm["GALAR_ROUTE_2"]["trainer_spots"]), "Route 2's three trainers stand on the route")
t = walked("GALAR_ROUTE_2", (50, 39)); settle(300)
cur = until(BATTLES, 900)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(831, 6), (821, 5), (810, 8)],
      f"Hop's second battle: Wooloo, Rookidee, Grookey Lv 8 ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(600)
check(flags.get("gl_hop_battle_2") and flags.get("gl_dynamax_band") and story.inventory.get("DYNAMAX_BAND"),
      f"Leon's endorsement, the Wishing Stars, the Dynamax Band next morning ({said[-2:]})")
t = town("GALAR_ROUTE_2", (24, 9), room="magnolia")
check(isinstance(t, _WTS) and getattr(t, "room", None) == "magnolia" and talk(t, "Professor Magnolia"), "Magnolia's house")
shot("p8_magnolia")

print("9) Wedgehurst station: Hop's TM, Mum, the train")
t = town("WEDGEHURST", (7, 28)); settle(400)
check(flags.get("gl_swift") and story.inventory.get("TM032"), f"Hop's TM (Swift) ({said[-1:]})")
t = town("WEDGEHURST", (7, 24), room="station")
check(talk(t, "Mum"), "Mum sees you off")
t = town("WEDGEHURST", (7, 24), room="station")
talk(t, "Station staff"); settle(300)
check(story.current_area_key == "WILD_AREA", f"the train to the Wild Area ({story.current_area_key})")

print(f"##### {len(fails)} failures")
