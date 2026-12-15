# Kalos batch 1 (11-29): Santalune Forest to Viola's Gym, Route 3, Santalune City, Route 22's open part and Route 4 to
# Lumiose's gate, on X's own walk grids and 3D scenes. The ways between them; Shauna's Paralyze Heal and the rival's
# Poke Ball in the forest; the Adventure Rules on Route 3; X's trainers with X's teams; Rinka's Roller Skates; the
# Trainers' School gift; the Great Ball; the Farfetch'd trade; the Gym up the pole, its trainers and Viola; Alexa after
# the badge; Sina and Dexio at Lumiose's gate; X's music. Screenshots: dev/checks/out/kalos_b1_*.png.
# Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b1
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b1_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = []
flags.update({"xy_woke": True, "xy_mom_morning": True, "xy_met_neighbors": True, "received_starter_kalos": True,
              "xy_pokedex_given": True, "xy_aquacorde_done": True, "xy_route2_lesson": True, "kalos_version": "X"})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]
B1 = ["SANTALUNE_FOREST", "KALOS_ROUTE_3", "SANTALUNE_CITY", "KALOS_ROUTE_4", "KALOS_ROUTE_22"]

print("1) the maps: X's grids, X's scenes, the ways between them")
for k in B1:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic, f"{k}: walkable, drawn by X's own 3D scene")
check(_tm["KALOS_ROUTE_2"]["exits"].get("^") == "SANTALUNE_FOREST" and _tm["SANTALUNE_FOREST"]["exits"] ==
      {"v": "KALOS_ROUTE_2", "^": "KALOS_ROUTE_3"}, "Route 2 -> Santalune Forest -> Route 3")
check(_tm["KALOS_ROUTE_3"]["exits"] == {"^": "SANTALUNE_CITY", "v": "SANTALUNE_FOREST"}, "Route 3 -> Santalune City")
check(set(_tm["SANTALUNE_CITY"]["exits"].values()) == {"KALOS_ROUTE_3", "KALOS_ROUTE_4", "KALOS_ROUTE_22"},
      "Santalune's three ways out: Routes 3, 4 and 22")
check(_tm["KALOS_ROUTE_4"]["exits"].get("^") == "LUMIOSE_GATE_SOUTH" and "KALOS_LEAGUE_GATE" in _tm["KALOS_ROUTE_22"]["exits"].values(),
      "Route 4 ends at Lumiose's gate (X's gate building, batch 2); Route 22 at the Pokemon League gate (batch 12)")
r22 = _tm["KALOS_ROUTE_22"]["art"]
check(any(set(r) != {"c"} for r in r22[35:]), "Route 22's south side, past the river, is walked now (Surf: batch 12)")
check(sum(r.count("(") for r in r22) == 15, "Route 22's three low ledges (X's ledge tags), hopped west only")

for k in B1:   # (every trainer the map stands has X's team in the area's pool)
    pool = {t["name"]: t for t in AREAS[k].get("trainer_pool", [])}
    spots = _tm[k].get("trainer_spots") or []
    check(spots and all(s in pool for s in spots) or k == "SANTALUNE_CITY", f"{k}: {len(spots)} trainers where X has them, each in the pool")
check(AREAS["SANTALUNE_FOREST"]["trainer_pool"][0]["team"] == [25] and AREAS["SANTALUNE_FOREST"]["trainer_pool"][0]["levels"] == [5],
      "Lass Anna: X's Pikachu, Lv. 5")

print("2) Santalune Forest: Shauna's Paralyze Heal, the rival's Poke Ball, everyone at the way out")
ph = story.inventory.get("PARALYZE_HEAL", 0)
st = walked("SANTALUNE_FOREST", (34, 68))
check(type(st).__name__ == "DungeonState", f"the forest is walked on the route maps ({type(st).__name__})")
go(0, -1, 2)
settle(400)
check(flags.get("xy_forest_entered") and story.inventory.get("PARALYZE_HEAL", 0) == ph + 1,
      f"Shauna catches you up and gives you a Paralyze Heal ({said[:1]})")
shot("01_forest")
st = walked("SANTALUNE_FOREST", (3, 13))
go(0, -1, 2)
settle(600)
check(flags.get("xy_forest_done"), f"Serena, Tierno and Trevor meet you at the way out ({said[:1]})")

print("3) Route 3: the Adventure Rules")
st = walked("KALOS_ROUTE_3", (24, 33))
settle(600)
check(flags.get("xy_route3_rules") and story.inventory.get("ADVENTURE_RULES", 0) == 1, f"Serena hands out the Adventure Rules ({said[:1]})")
shot("02_route3")

print("4) Santalune City: Rinka, the school, the Great Ball, the trade")
st = town("SANTALUNE_CITY", (30, 24))
shot("03_santalune")
check(st._live() is not None, "Santalune is drawn live from X's own scene")
balls = story.balls_left
st = town("SANTALUNE_CITY", (53, 4))
ok = talk(st, "Roller Skater Rinka")
cur = until(BATTLES, 800)
check(ok and type(cur).__name__ in BATTLES and team_of(cur) == [(263, 7)], f"Rinka battles you: Zigzagoon, Lv. 7 ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check(story.inventory.get("ROLLER_SKATES", 0) == 1, "Rinka gives you the Roller Skates")
from src.states.overworld import dungeon as _dn
st = town("SANTALUNE_CITY", (30, 24))
check(_dn.skating(g) and st._may_skate() and "ROLLER_SKATES" in g.loader.area_data["GAME_CONFIG"]["KEY_ITEMS"],
      "with the Roller Skates on, every step in Kalos goes at running speed (a key item)")
st = town("SANTALUNE_CITY", (5, 12), room="school")
talk(st, "Teacher")
check(story.inventory.get("X_ATTACK", 0) >= 1 and story.inventory.get("X_DEFENSE", 0) >= 1, "the Trainers' School teacher gives an X Attack and an X Defense")
st = town("SANTALUNE_CITY", (5, 9), room="house_east")
gb = story.inventory.get("GREAT_BALL", 0)
talk(st, "Grown-up by the window")
check(story.inventory.get("GREAT_BALL", 0) == gb + 1, "a Great Ball from the house by the cafe")
tr = next((o for o in _tm["SANTALUNE_CITY"]["rooms"]["house_trade"]["people"] if isinstance(o, dict) and o.get("text") == "Trader"), {})
check(tr.get("event", {}).get("trade") == {"want": 659, "give": 83}, "the trader swaps his Farfetch'd for your Bunnelby")
st = town("SANTALUNE_CITY", (10, 13), room="center")
check(any(isinstance(o, dict) and o.get("action") == "HEAL" for o in _tm["SANTALUNE_CITY"]["rooms"]["center"]["people"]),
      "the Pokemon Center's nurse heals")
shot("04_center")

print("5) Viola's Gym: up the pole, the web's trainers, Viola")
st = town("SANTALUNE_CITY", (6, 7), room="gym_lobby", face=(0, -1))
shot("05_gym_lobby")
go(0, -1)
settle(60)
st = g.current_state
check(getattr(st, "room", None) == "gym" and tuple(st.player)[1] >= 55, f"the pole lifts you onto the web's near end ({getattr(st, 'room', None)}, {getattr(st, 'player', None)})")
shot("06_gym")
for label, team in (("Lass Charlotte", [(14, 7), (415, 9)]), ("Youngster David", [(165, 10)]), ("Youngster Zachary", [(665, 10)])):
    st = town("SANTALUNE_CITY", (16, 58), room="gym")
    ok = talk(st, label)
    cur = until(BATTLES, 800)
    check(ok and team_of(cur) == team, f"{label}: X's team ({team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        win(cur)
st = town("SANTALUNE_CITY", (16, 25), room="gym", face=(0, -1))
check(st.gym_closed() is None, "Viola will take you on: nothing else is asked first")
ok = talk(st, "Gym")
check(ok and type(g.current_state).__name__ not in ("CityState", "WalkTownState") and any("Viola" in x for x in said),
      f"talking to Viola opens her Gym challenge ({type(g.current_state).__name__}; {said[:1]})")
_vl = AREAS["SANTALUNE_CITY"]["gym"]["leader"]
check(_vl["team"] == [283, 666] and _vl["levels"] == [10, 12] and _vl["badge_reward"] == "BUG"
      and _vl["rewards"].get("TM285") == 1, "Viola: X's Surskit Lv. 10 and Vivillon Lv. 12; the Bug Badge and her TM (Infestation)")
story.badges["KALOS"] = ["BUG"]   # (the challenge and battle themselves: the game's own Gym flow, as Unova's suites)
st = town("SANTALUNE_CITY", (16, 25), room="gym", face=(0, -1))
check(any(isinstance(o, dict) and o.get("text") == "Viola" and st._shown(o) for v in st.people.values() for o in _opts(v)),
      "after the badge Viola talks about seeing the world through a lens")

print("6) Alexa after the badge; Route 4's Sina and Dexio")
st = town("SANTALUNE_CITY", (19, 7), face=(0, -1))
go(0, -1)
settle(500)
check(flags.get("xy_alexa"), f"Alexa stops you on your way north ({said[:1]})")
st = walked("KALOS_ROUTE_4", (17, 13))
go(0, -1)
settle(600)
check(flags.get("xy_sina_dexio") and any("Dexio" in s for s in said), f"Sina and Dexio wait at Lumiose's gate ({said[:1]})")
shot("07_route4")

print("7) wild Pokemon: X and Y's own slots; each flower colour its own")
import random as _r
_wt4 = AREAS["KALOS_ROUTE_4"].get("wild_tables", {}).get("ALL", {})
_p4 = _tm["KALOS_ROUTE_4"].get("wild_patches") or {}
check(set(_wt4) == {"yellow", "red"} and len(_p4.get("yellow", [])) == 314 and len(_p4.get("red", [])) == 134,
      f"Route 4: X's yellow and red flower patches, each with its own table ({sorted(_wt4)}, {[(k, len(v)) for k, v in _p4.items()]})")
_r2 = {s_[0] for s_ in AREAS["KALOS_ROUTE_2"]["wild_tables"]["ALL"]["grass"]}
check({13, 10} <= _r2, "Route 2's grass holds Weedle (X) and Caterpie (Y) in one table")
for colour in ("red", "yellow"):
    st = walked("KALOS_ROUTE_4", tuple(_p4[colour][0]))
    got = set()
    for i in range(40):
        st._wild_spot = tuple(_p4[colour][i % len(_p4[colour])])
        p_ = st._from_wild_tables(_r.Random(i))
        if p_ is not None:
            got.add(int(p_.id))
    from src.world import wild_tables as _wtm
    want = {_wtm._our_id(s_[0], s_[1]) for s_ in _wt4[colour]}   # (a slot's form: Flabebe's flower colour, 12-01)
    check(got and got <= want, f"Route 4's {colour} flowers give the {colour} table's Pokemon ({sorted(got)} of {sorted(want)})")

print("8) X's music")
for area, want in (("SANTALUNE_FOREST", "d_01"), ("SANTALUNE_CITY", "c_01"), ("KALOS_ROUTE_4", "r_c"), ("KALOS_ROUTE_3", "r_b")):
    story.current_area_key = area; g.walk_town_room = None
    p = g.music.region_track("town", "KALOS") or ""
    check(p.replace("\\", "/").endswith("music/kalos/%s.ogg" % want), f"{area} plays X's own {want}")

print(f"##### {len(fails)} failures")
