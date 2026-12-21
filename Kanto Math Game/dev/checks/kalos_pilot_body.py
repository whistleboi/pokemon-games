# Kalos's walkable pilot (11-29): Pokemon X's opening in Vaniville, Aquacorde and Route 2, played the way a new game
# meets it, on X's own walk grids (kalos_geo.json) and X's own 3D scenes. Wake in your room; Mom downstairs; the rival
# and Shauna at the door; Route 1; Aquacorde's meeting place, the starter, the Pokedex, the letter, Shauna's battle;
# Mom's gifts at home; Route 2's catching lesson and Youngster Austin. Screenshots: dev/checks/out/kalos_*.png.
# Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_pilot
import json
import os as _os
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.menus import StarterSelectionState as _SSS, region_opening_state

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"   # (a boy: the rival is Serena)
g.rival_name = "SERENA"
said = []


def _note(st):
    box = getattr(st, "npc_dialogue", None) if getattr(st, "npc_active", False) else getattr(st, "dialogue_box", None)
    if box is not None and getattr(box, "visible", True):
        for line in getattr(box, "text_lines", []) or []:
            if not said or said[-1] != line:
                said.append(line)


def play(until, n=3000):
    for _ in range(n):
        if until():
            return True
        st = g.current_state
        if type(st).__name__ in ("HallOfFameState", "IntroSpeechState"):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        elif getattr(st, "npc_active", False):
            _note(st)
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        elif not isinstance(st, _WTS) and getattr(st, "dialogue_box", None) is not None and getattr(st.dialogue_box, "visible", False):
            _note(st)
            st.dialogue_box.advance()
        st.update(); st.draw()
    return until()


def idle():
    return isinstance(g.current_state, _WTS) and not g.current_state._busy() and g.current_state.anim == 0


def walk(path):
    for c in path:
        d = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}[c]
        play(idle, 400)
        if isinstance(g.current_state, _WTS):
            g.current_state.step(*d)
        play(lambda: isinstance(g.current_state, _WTS) and g.current_state.anim == 0, 60)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_{name}.png")


flags = story.story_flags
for f in [k for k in flags if k.startswith("xy_") or k.endswith("_kalos")]:
    flags.pop(f, None)
story.player_team = []
story.starting_region = "KALOS"
story.badges["KALOS"] = []
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_geo = json.load(open("dev/builders/town_maps/kalos_geo.json", encoding="utf-8"))

print("1) the maps: X's own walk grids, drawn by X's own 3D scenes")
for key, zone in (("VANIVILLE_TOWN", 0), ("KALOS_ROUTE_1", 258), ("AQUACORDE_TOWN", 8), ("KALOS_ROUTE_2", 259)):
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(len(m.get("art", [])) == _geo[str(zone)]["h"] and pic == "xy_ground/K%d.png" % zone
          and _os.path.exists("assets/3d/kalos/K%d.npz" % zone),
          f"{key}: X's zone {zone}, {_geo[str(zone)]['w']} x {_geo[str(zone)]['h']}, its scene {pic}")
v = _tm["VANIVILLE_TOWN"]
check(set(v.get("rooms", {})) >= {"home", "bedroom", "neighbors", "neighbors_2f", "house_road", "house_road_2f"},
      f"Vaniville's rooms ({sorted(v.get('rooms', {}))})")
check(g.story_manager.get_region_start("KALOS").get("start_room", [None])[0] == "bedroom", "a new Kalos game wakes you in your bedroom")
_mom = [o for o in json.loads(json.dumps(v["rooms"]["home"]["people"])) for o in (o if isinstance(o, list) else [o]) if str(o.get("text", "")).startswith("Mom")]
check(_mom and all(o.get("_look") == "sheet:b2_mom.png" for o in _mom), "Mom walks as Black 2's Mom (b2_mom.png, Jordan 12-08)")

print("2) the opening, from the title screen's new game")
flags.pop("kalos_version", None)
st = region_opening_state(g, "KALOS")
g.change_state(st)
from src.states.version_pick import VersionState
check(isinstance(st, VersionState) and st.region == "KALOS", f"first: Pokemon X or Pokemon Y, as Hoenn's Ruby or Sapphire ({type(st).__name__})")
if isinstance(st, VersionState):
    st.choose("Y")
from src.world import kalos_version as _kv
check(flags.get("kalos_version") == "Y" and _kv.words(story)["legend"] == "Yveltal"
      and story.special_condition("world:kalos_story:version_y") and not story.special_condition("world:kalos_story:version_x"),
      "Pokemon Y picked: Yveltal's story")
play(lambda: isinstance(g.current_state, _WTS), 1500)
t = g.current_state
check(isinstance(t, _WTS) and t.area_key == "VANIVILLE_TOWN" and t.room == "bedroom",
      f"you start in your bedroom ({getattr(t, 'area_key', None)}, {getattr(t, 'room', None)}, {getattr(t, 'player', None)})")
play(lambda: flags.get("xy_woke") and idle(), 600)
check(flags.get("xy_woke"), "a Fletchling wakes you")
from src.dungeon import live3d as _l3
_sc = _l3.scene_of(g, "xy_ground/K2.png", at=(0, 0))
_xcam = json.load(open("assets/data/game_cameras.json", encoding="utf-8"))["kalos"]
check(_sc is not None and _sc.cam is not None and [round(float(v), 3) for v in _sc.cam] == [round(v, 3) for v in _xcam["cam"]]
      and [round(float(v), 3) for v in _sc.cam[:3]] == [40.74, 14.136, 30.0]
      and len(_sc.cam_areas) == len(_xcam["areas"]["K2"]) == 3,   # (X's own camera since 12-17, Jordan: "use the real game cameras")
      f"your house draws from X's own 3D scene, with X's own camera and its 3 camera areas ({_sc is not None and [round(float(v), 2) for v in _sc.cam]})")
shot("01_bedroom")

print("3) downstairs: Mom; outside: the rival and Shauna")
t.player = (9, 5); t.anim = 0; t.facing = (0, 1)
walk("d")
play(lambda: getattr(g.current_state, "room", None) == "home" and idle(), 600)
t = g.current_state
check(getattr(t, "room", None) == "home", f"the stairs lead downstairs ({getattr(t, 'room', None)}, {getattr(t, 'player', None)})")
said.clear()
t.player = (10, 9); t.anim = 0
walk("dl")
play(lambda: flags.get("xy_mom_morning") and idle(), 1500)
check(flags.get("xy_mom_morning") and any("neighbours" in s for s in said), f"Mom sends you out to say hello ({said[:1]})")
t = g.current_state
door = next(xy for xy, val in t.exits.items() if str(val).startswith("OUT:"))
t.player = (door[0], door[1] - 1); t.anim = 0
walk("d")
play(lambda: getattr(g.current_state, "room", 1) is None and idle(), 600)
t = g.current_state
check(t.area_key == "VANIVILLE_TOWN" and t.room is None, f"out of the front door into Vaniville ({t.player})")
said.clear()
for _ in range(4):
    if flags.get("xy_met_neighbors"):
        break
    walk("d")
    play(lambda: flags.get("xy_met_neighbors") and idle(), 1200)
check(flags.get("xy_met_neighbors") and any("Serena" in s for s in said) and any("Shauna" in s for s in said)
      and any("Rhyhorn" in s for s in said), f"Serena and Shauna meet you at the door; Rhyhorn roars ({said[:2]})")
shot("02_vaniville")
# (12-07, Jordan: "sky and cloud textures" - X's own sky dome, a/0/0/9, baked to assets/3d/kalos/_sky.png by
#  kalos_map_tools/xsky.py and wrapped round the camera; X's drifting cloud shadows, _cloud_shadow.png, over the ground)
import re as _re
_vp = _re.search(r"xy_ground/K\d+\.png", json.dumps(json.load(open("assets/data/town_maps.json", encoding="utf-8"))["VANIVILLE_TOWN"]["roofs"]["_picture"]))
_sc = _l3.scene_of(g, _vp.group(0), at=(0, 0))
_cx = float(_sc.lo[0] + _sc.hi[0]) / 2   # (above the town's south edge, looking north and a little up: the sky over it)
_e = (_cx, float(_sc.hi[1]) + 2.0, float(_sc.hi[2]) + 4.0)
_cam = {"eye": _e, "target": (_cx, _e[1] + 6.0, float(_sc.lo[2])), "fov": 60.0, "sky": True, "t": 0.0}
_img = _sc.render((96, 64), _cam)
_px = [tuple(_img.get_at((x, y)))[:3] for x in range(0, 96, 2) for y in range(0, 20, 2)]
_blue = [q for q in _px if q[2] > 180 and q[2] > q[0] + 40 and q != (150, 190, 235)]
_white = [q for q in _px if min(q) > 200]
check(_sc.sky_pic and len(_blue) > 30 and (150, 190, 235) not in _px,
      f"Kalos's sky: X's own sky picture behind Vaniville, not the flat colour ({len(_blue)} / {len(_px)} sky blue, {len(_white)} cloud)")
_flat = _sc.render((96, 64), _cam, backdrop=False)
check(any(tuple(_flat.get_at((x, y)))[:3] == (150, 190, 235) for x in range(0, 96, 4) for y in range(0, 32, 2)),
      "the edge tests still see the flat sky colour (backdrop=False)")
_mz = float(_sc.lo[2] + _sc.hi[2]) / 2
_down = {"eye": (_cx, float(_sc.hi[1]) + 12.0, _mz + 10.0), "target": (_cx, float(_sc.lo[1]), _mz), "fov": 50.0, "sky": True}
_a = _sc.render((96, 64), dict(_down, t=0.0))
_b = _sc.render((96, 64), dict(_down, t=20.0))
_moved = sum(1 for x in range(0, 96, 3) for y in range(16, 64, 3) if tuple(_a.get_at((x, y)))[:3] != tuple(_b.get_at((x, y)))[:3])
pygame.image.save(_img, f"{S}/kalos_pilot_sky.png"); pygame.image.save(_a, f"{S}/kalos_pilot_cloud_shade.png")
check(_sc.shade_pic and _moved > 20, f"X's cloud shadows drift over the ground ({_moved} spots changed in 20 s)")

print("4) Route 1 to Aquacorde: the meeting place, the starter, the Pokedex, the letter")
t = g.current_state
ex = sorted(xy for xy, val in t.exits.items() if val == "KALOS_ROUTE_1")
print("   ..  Vaniville's ways to Route 1:", ex, "edge_to", list(getattr(t, "_edge_to", {}).items())[:3])
if ex:
    t.player = (ex[0][0], ex[0][1] + 1); t.anim = 0; t.facing = (0, -1)
    walk("u")
    play(lambda: getattr(g.current_state, "area_key", None) not in (None, "VANIVILLE_TOWN") and getattr(g.current_state, "anim", 0) == 0, 600)
r = g.current_state
check(story.current_area_key == "KALOS_ROUTE_1", f"north out of town onto Route 1 ({story.current_area_key}, {type(r).__name__})")
shot("03_route1")

# (the rest uses the batch suites' shared helpers: town(), walked(), go(), win(), team_of())
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
BATTLES = ("TrainerIntroState", "TrainerBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())

print("5) Route 1 to Aquacorde: the meeting place, the starter, the Pokedex, the letter, Shauna's battle")
st = walked("KALOS_ROUTE_1", (4, 27))
check(type(st).__name__ == "DungeonState", f"Route 1 is walked on the route maps ({type(st).__name__})")
for _ in range(40):
    if story.current_area_key != "KALOS_ROUTE_1":
        break
    if not hasattr(g.current_state, "step"):
        settle(20); continue
    go(0, -1)
settle(60)
check(story.current_area_key == "AQUACORDE_TOWN", f"Route 1's north end leads into Aquacorde ({story.current_area_key})")
st = town("AQUACORDE_TOWN", (20, 67), face=(0, -1))
said.clear()
for _ in range(6):
    if isinstance(g.current_state, _SSS):
        break
    if hasattr(g.current_state, "step"):
        go(0, -1)
    until(("StarterSelectionState",), 400)
s = g.current_state
check(isinstance(s, _SSS) and s.region == "KALOS" and any("Tierno" in x for x in said),
      f"at the meeting place Shauna introduces Tierno and Trevor; Tierno's box opens the starter screen ({type(s).__name__}; {said[:1]})")
print("   ..  at the starter screen:", getattr(g, "walk_town_pos", None), getattr(g, "walk_town_room", None), story.current_area_key)
if isinstance(s, _SSS):
    s.load_starters(); s.selected_idx = [p.id for p in s.starters].index(650); s.complete_selection()
    check(flags.get("received_starter_kalos") and story.player_team and story.player_team[0].id == 650, "you choose Chespin")
    s.dialogue_box.callback()
said.clear()
settle(600)
print("   ..  after the starter:", type(g.current_state).__name__, story.current_area_key, getattr(g.current_state, "room", None), getattr(g.current_state, "player", None), [k for k in flags if k.startswith("xy_")], said[:3])
check(flags.get("received_pokedex_kalos") and flags.get("xy_letter"), "Trevor gives you the Pokedex and Tierno the professor's letter")
st = town("AQUACORDE_TOWN", (20, 62), face=(0, 1))
go(0, 1)
cur = until(BATTLES, 800)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(656, 5)], f"Shauna battles you as you leave: Froakie, Lv. 5 ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
check(flags.get("xy_shauna_battled") and flags.get("xy_aquacorde_done"), "Shauna heals your Pokemon and heads off")

print("6) home with the letter: Mom's Town Map and Potion")
pot = story.inventory.get("POTION", 0)
st = town("VANIVILLE_TOWN", (11, 10), room="home")
settle(600)
check(flags.get("xy_letter_given") and story.inventory.get("POTION", 0) == pot + 1, "Mom reads Sycamore's letter and gives you a Potion")

print("7) Route 2: the catching lesson, Youngster Austin")
balls = story.balls_left
st = walked("KALOS_ROUTE_2", (8, 44))
for _ in range(8):
    if flags.get("xy_route2_lesson") or not hasattr(g.current_state, "step"):
        break
    go(0, -1)
settle(600)
check(flags.get("xy_route2_lesson") and story.balls_left == balls + 10, f"Serena shows you how to catch and shares 10 Poke Balls ({story.balls_left - balls})")
r2 = _tm["KALOS_ROUTE_2"]
check(r2.get("trainer_spots") == ["Youngster Austin"]
      and g.loader.area_data["STORY_PROGRESSION"]["KALOS_ROUTE_2"]["trainer_pool"][0]["team"] == [263],
      "Youngster Austin stands where X has him, with X's team (Zigzagoon, Lv. 5)")
check(r2["exits"].get("^") == "SANTALUNE_FOREST", "Route 2's far end leads on to Santalune Forest")
_pool = g.loader.area_data["KALOS_ROUTE_2_PERCENTAGES"]
check("13" in _pool and "10" in _pool, "Route 2's wild Pokemon hold both versions' (Weedle from X, Caterpie from Y: XY_DIFFS.md)")
check('"' not in "".join(_tm["KALOS_ROUTE_1"]["art"]), "Route 1 has no tall grass (no wild Pokemon in X)")

print("8) X's own music")
for area, want in (("VANIVILLE_TOWN", "t_01"), ("AQUACORDE_TOWN", "t_02"), ("KALOS_ROUTE_2", "r_b"), ("KALOS_ROUTE_1", "r_a")):
    story.current_area_key = area; g.walk_town_room = None
    p = g.music.region_track("town", "KALOS") or ""
    check(p.replace("\\", "/").endswith("music/kalos/%s.ogg" % want), f"{area} plays X's own {want} ({_os.path.basename(p)})")
p = g.music.region_track("trainer", "KALOS") or ""
check(p.endswith("vs_trainer.ogg"), f"a Trainer battle plays X's vs_trainer ({_os.path.basename(p)})")
print("##### %d failures" % len(fails))
