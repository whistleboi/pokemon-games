# Unova batch 12c (11-25): Unova two years ago on Pokemon White's own maps (questions/UNOVA.md 19, 20) - the Memory Link from
# today's Juniper to the past's Nuvema (White's 389-396, you as yourself with your own team) and back; Fly stays in its era;
# the past's places draw White's own 3D scenes (assets/3d/unova_past).
#   bash dev/checks/run.sh unova_b12c
import json
from src.states.overworld import CityState, PlayState

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.player_character = "nate"
flags = story.story_flags
flags["unova_version"] = "BLACK_2"; story.starting_region = "UNOVA"
story.badges["UNOVA"] = ["BASIC", "TOXIC", "INSECT", "BOLT", "QUAKE", "JET", "LEGEND", "WAVE"]
for k in ("beat_unova_champion", "b2_hall_of_fame", "move_offer_unova", "visited_ASPERTIA_CITY", "visited_NUVEMA_TOWN"):
    flags[k] = True
said = []
tmaps = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
prog = json.load(open("assets/data/unova_area_data.json", encoding="utf-8"))
SP = prog["STORY_PROGRESSION"]
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())

print("1) the past's Nuvema, from Pokemon White's file")
pn = tmaps["PAST_NUVEMA_TOWN"]
check(SP["PAST_NUVEMA_TOWN"].get("era") == "past" and pn["roofs"]["_picture"]["f"].startswith("w1_ground/"),
      "PAST_NUVEMA_TOWN: an area of the past, drawn from White's maps")
check({"hero", "hero_2f", "bianca", "cheren", "lab"} <= set(pn["rooms"]), "the hero's house, Bianca's, Cheren's, Juniper's lab")
from src.dungeon import live3d
check(live3d.has_scene(g, 389, "w1") and live3d.has_scene(g, 389) and live3d.scene_of(g, "w1_ground/389.png") is not None
      and live3d.scene_of(g, "w1_ground/389.png") is not live3d.scene_of(g, "b2_ground/389.png"),
      "White's 3D scene for Nuvema, kept apart from Black 2's (same zone number)")

print("2) the Memory Link")
st = town("NUVEMA_TOWN", (6, 12), "lab")
talk(st, "Professor Juniper"); settle(400)
check(story.current_area_key == "PAST_NUVEMA_TOWN" and flags.get("unova_past"), f"today's Juniper sends you two years back ({story.current_area_key})")
cur = g.current_state
check(getattr(cur, "room", None) == "lab", "into the past's lab")
st = cur if isinstance(cur, CityState) else town("PAST_NUVEMA_TOWN", (6, 12), "lab")
talk(st, "Professor Juniper"); settle(400)
check(story.current_area_key == "NUVEMA_TOWN", f"the past's Juniper sends you back to today ({story.current_area_key})")

print("3) Fly keeps to its era")
from src.states.systems.fly_map import fly_ok
story.current_area_key = "NUVEMA_TOWN"
check(not fly_ok(g, "PAST_NUVEMA_TOWN") and fly_ok(g, "ASPERTIA_CITY"), "today: no flying into the past")
story.current_area_key = "PAST_NUVEMA_TOWN"
check(not fly_ok(g, "ASPERTIA_CITY"), "the past: no flying out to today")
story.current_area_key = "NUVEMA_TOWN"

print("4) the past from Nuvema to Striaton")
T = {k: tmaps[k] for k in ("PAST_NUVEMA_TOWN", "PAST_UNOVA_ROUTE_1", "PAST_ACCUMULA_TOWN", "PAST_UNOVA_ROUTE_2", "PAST_STRIATON_CITY",
                           "PAST_DREAMYARD", "PAST_DREAMYARD_B1F")}
check(T["PAST_NUVEMA_TOWN"]["exits"].get("^") == "PAST_UNOVA_ROUTE_1"
      and set(T["PAST_UNOVA_ROUTE_1"]["exits"].values()) == {"PAST_ACCUMULA_TOWN", "PAST_NUVEMA_TOWN"}
      and T["PAST_ACCUMULA_TOWN"]["rooms"]["gate_w"]["exits"].get("<") == "PAST_UNOVA_ROUTE_2"
      and set(T["PAST_UNOVA_ROUTE_2"]["exits"].values()) == {"PAST_STRIATON_CITY", "PAST_ACCUMULA_TOWN"}
      and {"PAST_UNOVA_ROUTE_2", "PAST_DREAMYARD"} <= set(T["PAST_STRIATON_CITY"]["exits"].values()),
      "Nuvema -> Route 1 -> Accumula -> its gate -> Route 2 -> Striaton -> the Dreamyard, all two years ago")
check(all(str(m["roofs"]["_picture"]["f"]).startswith("w1_ground/") and SP[k].get("era") == "past" for k, m in T.items()),
      "every one drawn from White's maps, an area of the past")
for k in ("PAST_UNOVA_ROUTE_1", "PAST_UNOVA_ROUTE_2", "PAST_DREAMYARD", "PAST_DREAMYARD_B1F"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(SP[k].get("wild_tables") and set(T[k].get("trainer_spots", [])) == pool, f"{k}: White's wild tables and trainers ({len(pool)})")
gyms = T["PAST_STRIATON_CITY"]["rooms"]["gym"]
check(len(gyms.get("barred") or []) == 3 and len(gyms.get("scenes") or []) == 9, "the Gym: three curtains, three switches before each")

print("5) the Trio Badge")
flags["starter_unova"] = 495
story.inventory["VS_SEEKER"] = 1   # (else the first trainer talk hands you one instead)
flags.pop("past_badge_trio", None)
st = town("PAST_STRIATON_CITY", (12, 5), "gym")
talk(st, "Chili")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(506, 12), (513, 14)], f"Snivy first: Chili steps up, with Black and White's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("past_badge_trio"), "the Trio Badge, a keepsake")

print("6) back from any Center two years ago")
st = town("PAST_STRIATON_CITY", (6, 17), "center")
talk(st, "Trainer with a C-Gear"); settle(400)
check(story.current_area_key == "NUVEMA_TOWN", f"the C-Gear's Memory Link takes you home ({story.current_area_key})")

print("7) Route 3 to Pinwheel Forest, two years ago")
T2 = {k: tmaps[k] for k in ("PAST_UNOVA_ROUTE_3", "PAST_WELLSPRING_CAVE", "PAST_WELLSPRING_CAVE_B1F", "PAST_NACRENE_CITY",
                            "PAST_PINWHEEL_FOREST_OUTSIDE", "PAST_PINWHEEL_FOREST")}
check(tmaps["PAST_STRIATON_CITY"]["exits"].get("^") == "PAST_UNOVA_ROUTE_3"
      and tmaps["PAST_STRIATON_CITY"]["gated_exits"].get("PAST_UNOVA_ROUTE_3") == ["past_badge_trio"],
      "Striaton's north road to Route 3, once you hold the Trio Badge")
check(set(T2["PAST_UNOVA_ROUTE_3"]["exits"].values()) == {"PAST_NACRENE_CITY", "PAST_STRIATON_CITY", "PAST_WELLSPRING_CAVE"}
      and T2["PAST_NACRENE_CITY"]["exits"].get("<") == "PAST_PINWHEEL_FOREST_OUTSIDE"
      and "PAST_UNOVA_ROUTE_3" in T2["PAST_NACRENE_CITY"]["exits"].values()
      and set(T2["PAST_PINWHEEL_FOREST_OUTSIDE"]["exits"].values()) == {"PAST_PINWHEEL_FOREST", "PAST_NACRENE_CITY"},
      "Route 3 -> Nacrene -> Pinwheel Forest; Wellspring Cave off Route 3")
for k in ("PAST_UNOVA_ROUTE_3", "PAST_WELLSPRING_CAVE_B1F", "PAST_PINWHEEL_FOREST_OUTSIDE", "PAST_PINWHEEL_FOREST"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(SP[k].get("wild_tables") and set(T2[k].get("trainer_spots", [])) == pool, f"{k}: White's wild tables and trainers ({len(pool)})")

print("8) Lenora and the Basic Badge")
nac = T2["PAST_NACRENE_CITY"]["rooms"]
check(nac["gym"].get("barred") and nac["gym"]["barred"][0]["until"]["condition"] == ["w1_nacrene_book"],
      "the library's stairs wait for the librarian's book riddle")
flags.pop("past_badge_basic", None)
flags["w1_nacrene_book"] = True
st = town("PAST_NACRENE_CITY", (5, 12), "office")
talk(st, "Lenora")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(507, 18), (505, 20)], f"Lenora battles with White's own team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("past_badge_basic"), "the Basic Badge, a keepsake")

print("9) Skyarrow Bridge and Castelia, two years ago")
sky, cas = tmaps["PAST_SKYARROW_BRIDGE"], tmaps["PAST_CASTELIA_CITY"]
check(tmaps["PAST_PINWHEEL_FOREST"]["exits"].get("^") == "PAST_SKYARROW_BRIDGE"
      and sky["rooms"]["gate"]["exits"].get("<") == "PAST_PINWHEEL_FOREST" and sky["exits"].get("^") == "PAST_CASTELIA_CITY",
      "Pinwheel Forest -> the bridge's gate -> Skyarrow Bridge -> Castelia")
check(any(v == "PAST_SKYARROW_BRIDGE" for v in cas["rooms"]["bridge_gate"]["exits"].values()),
      "Castelia's bridge gate leads back onto the bridge")
check({"plaza", "gym_street", "prime_pier", "center", "gym"} <= set(cas["rooms"]) and str(sky["roofs"]["_picture"]["f"]).startswith("w1_ground/"),
      "the avenue's streets and piers, the Center, the Gym; White's maps")

print("10) Burgh and the Insect Badge")
flags.pop("past_badge_insect", None)
for k in ("w1_cas_called", "w1_cas_pier", "w1_cas_trio", "w1_cas_munna", "w1_cas_yache"):
    flags.pop(k, None)
st = town("PAST_CASTELIA_CITY", (17, 4), "gym")
check(not talk(st, "Burgh"), "Burgh's out chasing Team Plasma till Bianca's Munna is back (BW; questions/UNOVA.md 24)")
st = town("PAST_CASTELIA_CITY", (23, 49), "gym_street", face=(0, -1))
check(talk(st, "Cheren") and flags.get("w1_cas_called"), "Gym Street: Cheren comes out of the Gym, Burgh calls you to Prime Pier")
st = town("PAST_CASTELIA_CITY", (15, 13), "prime_pier", face=(0, -1))
check(talk(st, "Bianca") and flags.get("w1_cas_pier"), "Prime Pier: Bianca's Munna stolen, a Grunt runs - after her!")
st = town("PAST_CASTELIA_CITY", (10, 33), "gym_street", face=(0, -1))
talk(st, "Team Plasma Grunt")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(551, 17), (551, 17)], f"the Grunt outside the building: two Sandile, Lv 17 (White's 552) ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("w1_cas_trio"), "...beaten")
story.inventory.pop("YACHE_BERRY", None)
st = town("PAST_CASTELIA_CITY", (7, 6), "plasma_hideout", face=(0, -1))
talk(st, "Ghetsis"); settle(200)
check(flags.get("w1_cas_munna"), "inside: Ghetsis tells the legend, gives the Munna back, Team Plasma withdraws")
st = town("PAST_CASTELIA_CITY", (7, 6), "plasma_hideout", face=(0, -1))
talk(st, "Iris"); settle(200)
check(story.inventory.get("YACHE_BERRY"), "Iris's Yache Berry for helping Bianca")
st = town("PAST_CASTELIA_CITY", (17, 4), "gym")
talk(st, "Burgh")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(544, 21), (557, 21), (542, 23)], f"Burgh battles with Black and White's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("past_badge_insect"), "the Insect Badge, a keepsake")

print("11) Route 4, the desert, Relic Castle and Nimbasa, two years ago")
cas = tmaps["PAST_CASTELIA_CITY"]
r4, nim = tmaps["PAST_UNOVA_ROUTE_4"], tmaps["PAST_NIMBASA_CITY"]
check(cas["rooms"]["gate_route4"]["exits"] and "PAST_UNOVA_ROUTE_4" in cas["rooms"]["gate_route4"]["exits"].values()
      and set(r4["exits"].values()) == {"PAST_CASTELIA_CITY", "PAST_NIMBASA_CITY", "PAST_DESERT_RESORT_ENTRANCE"}
      and r4["gated_exits"].get("PAST_NIMBASA_CITY") == ["past_badge_insect"],
      "Castelia's gate -> Route 4 -> Nimbasa (past the works once you hold the Insect Badge), the desert off it")
check(tmaps["PAST_DESERT_RESORT_ENTRANCE"]["rooms"]["gate"]["exits"].get("^") == "PAST_DESERT_RESORT"
      and "PAST_RELIC_CASTLE" in tmaps["PAST_DESERT_RESORT"]["exits"].values(), "the desert's gate, the Desert Resort, Relic Castle")
check(nim["rooms"]["gate_s"]["exits"].get("v") == "PAST_UNOVA_ROUTE_4" and {"park", "gym", "center"} <= set(nim["rooms"]),
      "Nimbasa: its south gate, the amusement park, Elesa's Gym, the Center")
for k in ("PAST_UNOVA_ROUTE_4", "PAST_DESERT_RESORT", "PAST_RELIC_CASTLE"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(SP[k].get("wild_tables") and set(tmaps[k].get("trainer_spots", [])) == pool, f"{k}: White's wild tables and trainers ({len(pool)})")

print("12) Elesa's roller coaster and the Bolt Badge")
st = town("PAST_NIMBASA_CITY", (7, 41), "gym")
st.player = (6, 42); st.facing = (0, -1)
step = getattr(st, "_try_move", None) or getattr(st, "move_player", None)
pos0 = tuple(st.player)
go(0, -1, 1, 120); settle(300)
st = g.current_state
check(tuple(getattr(st, "player", pos0)) == (13, 28), f"the entrance's car carries you up to the next platform ({getattr(st, 'player', None)})")
flags.pop("past_badge_bolt", None)
st = town("PAST_NIMBASA_CITY", (28, 6), "gym")
talk(st, "Elesa")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(587, 25), (587, 25), (523, 27)], f"Elesa battles with Black and White's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("past_badge_bolt"), "the Bolt Badge, a keepsake")

print("13) Route 5, the drawbridge and Driftveil, two years ago")
nim, r5, db, dr = (tmaps[k] for k in ("PAST_NIMBASA_CITY", "PAST_UNOVA_ROUTE_5", "PAST_DRIFTVEIL_DRAWBRIDGE", "PAST_DRIFTVEIL_CITY"))
check(nim["rooms"]["gate_w"]["exits"].get("<") == "PAST_UNOVA_ROUTE_5" and set(r5["exits"].values()) == {"PAST_NIMBASA_CITY", "PAST_DRIFTVEIL_DRAWBRIDGE"}
      and r5["gated_exits"].get("PAST_DRIFTVEIL_DRAWBRIDGE") == ["past_badge_bolt"]
      and set(db["exits"].values()) == {"PAST_DRIFTVEIL_CITY", "PAST_UNOVA_ROUTE_5"} and "PAST_DRIFTVEIL_DRAWBRIDGE" in dr["exits"].values(),
      "Nimbasa's west gate -> Route 5 -> the drawbridge (down once Elesa's beaten) -> Driftveil")
check({"gym", "mine", "center", "market"} <= set(dr["rooms"]), "Driftveil: the Gym's hall and its mine, the Center, the market")
pool = {t["name"] for t in SP["PAST_UNOVA_ROUTE_5"]["trainer_pool"]}
check(SP["PAST_UNOVA_ROUTE_5"].get("wild_tables") and set(r5.get("trainer_spots", [])) == pool, f"Route 5: White's wild tables and trainers ({len(pool)})")

print("14) Clay's elevator and the Quake Badge")
st = town("PAST_DRIFTVEIL_CITY", (9, 6), "gym")
st.player = (9, 5); st.facing = (0, -1)
go(0, -1, 1, 120); settle(300)
st = g.current_state
check(getattr(st, "room", None) == "mine" and tuple(st.player) == (15, 21), f"the elevator takes you down into the mine ({getattr(st, 'room', None)}, {getattr(st, 'player', None)})")
flags.pop("past_badge_quake", None)
st = town("PAST_DRIFTVEIL_CITY", (15, 7), "mine")
talk(st, "Clay")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(552, 29), (536, 29), (530, 31)], f"Clay battles with Black and White's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("past_badge_quake"), "the Quake Badge, a keepsake")
# (12-13, the Journal's playthrough: Clerk Isaac stood on the lift's own tile, the mine's only way out)
_mine = dr["rooms"]["mine"]
_lift = [tuple(sc["trigger"]["zone"][:2]) for sc in _mine.get("scenes") or [] if isinstance(sc.get("trigger"), dict) and sc["trigger"].get("zone")]
check(_lift and all(_mine["art"][y][x] != "N" for x, y in _lift), f"nobody stands on the mine's lift ({_lift})")
flags["w1_gym_isaac"] = True
st = town("PAST_DRIFTVEIL_CITY", (15, 22), "mine")
st.facing = (0, 1)
go(0, 1, 1, 120); settle(300)
st = g.current_state
check(getattr(st, "room", None) == "gym", f"the lift takes you back up to the Gym's hall ({getattr(st, 'room', None)}, {getattr(st, 'player', None)})")

print("15) the Cold Storage and Route 6, two years ago")
cs, r6 = tmaps["PAST_COLD_STORAGE"], tmaps["PAST_UNOVA_ROUTE_6"]
dr = tmaps["PAST_DRIFTVEIL_CITY"]
check(dr["exits"].get("<") == "PAST_UNOVA_ROUTE_6" and dr["exits"].get("v") == "PAST_COLD_STORAGE"
      and dr["edge_to"].get("0,21") == [62, 52] and dr["edge_to"].get("17,63") == [17, 1],
      "Driftveil: west to Route 6, south to the Cold Storage")
check(cs["exits"] == {"^": "PAST_DRIFTVEIL_CITY"} and cs["edge_to"].get("17,0") == [17, 62] and {"store", "inner"} <= set(cs["rooms"]),
      "the Cold Storage: its yard, the warehouse and the container at the back")
check(set(r6["exits"].values()) == {"PAST_CHARGESTONE_CAVE_ENTRANCE", "PAST_DRIFTVEIL_CITY"} and {"lab", "house"} <= set(r6["rooms"]),
      "Route 6: Driftveil to Chargestone, the Season Research Lab and the rest house")
for k, m in (("PAST_COLD_STORAGE", cs), ("PAST_UNOVA_ROUTE_6", r6)):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(SP[k].get("wild_tables") and set(m.get("trainer_spots", [])) == pool, f"{k}: White's wild tables and trainers ({len(pool)})")
st = town("PAST_COLD_STORAGE", (20, 28), "store", face=(0, -1))
talk(st, "Worker Patton")
cur = until(("TrainerIntroState", "TrainerBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(582, 24), (532, 24)], f"Worker Patton in the warehouse battles with White's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "BattleState"):
    win(cur)
settle(300)

print("16) the lab's Deerling, in every season")
import datetime, types
from src.world import unova_story, seasons
ev = r6["rooms"]["lab"]["people"]
ev = next(c["event"] for o in ev for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict) and c.get("text") == "Scientist with the notes")
keep_team, keep_today = list(story.player_team), seasons._today
got = []
try:
    story.player_team[:] = [types.SimpleNamespace(id=585, display_name="Deerling")]
    for k in ("w1_lab_deerling", "w1_lab_deerling_seen"):
        flags.pop(k, None)
    story.inventory.pop("LEAF_STONE", None)
    for month in (1, 1, 2, 3, 4):
        seasons._today = lambda m=month: datetime.date(2026, m, 1)
        unova_story.event(types.SimpleNamespace(game=g), ev, [], got.append)
finally:
    story.player_team[:] = keep_team
    seasons._today = keep_today
check(flags.get("w1_lab_deerling") and story.inventory.get("LEAF_STONE") == 1 and "already" in " ".join(got[1]),
      "show a Deerling in all four coats (once a season) for a Leaf Stone")

print("17) Chargestone Cave and Mistralton, two years ago")
ce, c1, c2, c3, mi = (tmaps[k] for k in ("PAST_CHARGESTONE_CAVE_ENTRANCE", "PAST_CHARGESTONE_CAVE", "PAST_CHARGESTONE_CAVE_B1F",
                                         "PAST_CHARGESTONE_CAVE_B2F", "PAST_MISTRALTON_CITY"))
check(set(ce["exits"].values()) == {"PAST_UNOVA_ROUTE_6", "PAST_CHARGESTONE_CAVE"} and c1["exits"].get("^") == "PAST_MISTRALTON_CITY"
      and c2["exits"].get("v") == "PAST_CHARGESTONE_CAVE_B2F" and mi["exits"].get("v") == "PAST_CHARGESTONE_CAVE",
      "Route 6 -> Chargestone's three floors -> Mistralton")
check([len(m.get("stones", [])) for m in (c1, c2, c3)] == [10, 5, 6] and c1.get("stone_model"), "the floating stones you push, as Black 2's")
check({"gym", "center", "house_kids", "cargo", "house_tm"} <= set(mi["rooms"]), "Mistralton: Skyla's Gym, the Center, the cargo service, houses")

print("18) Skyla's cannons and the Jet Badge")
st = town("PAST_MISTRALTON_CITY", (14, 32), "gym", face=(0, -1))
st.player = (14, 32); st.facing = (0, -1)
go(0, -1, 1, 120); settle(300)
st = g.current_state
check(getattr(st, "room", None) == "gym" and tuple(st.player) == (25, 37), f"the first cannon shoots you to the east platform ({getattr(st, 'player', None)})")
flags.pop("past_badge_jet", None)
flags["w1_ct_bell"] = True   # (part 9: Skyla is back at her Gym once the bell is rung with her)
st = town("PAST_MISTRALTON_CITY", (15, 6), "gym", face=(0, -1))
talk(st, "Skyla")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(528, 33), (521, 33), (581, 35)], f"Skyla battles with Black and White's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("past_badge_jet"), "the Jet Badge, a keepsake")

print("19) Route 7 and Celestial Tower, two years ago")
r7, mi = tmaps["PAST_UNOVA_ROUTE_7"], tmaps["PAST_MISTRALTON_CITY"]
check(mi["exits"].get("^") == "PAST_UNOVA_ROUTE_7" and set(r7["exits"].values()) == {"PAST_MISTRALTON_CITY", "PAST_TWIST_MOUNTAIN_ENTRANCE", "PAST_CELESTIAL_TOWER"}
      and r7["edge_to"].get("20,63") == [52, 33] and mi["edge_to"].get("52,32") == [20, 62],
      "Mistralton -> Route 7 -> Celestial Tower and Twist Mountain")
trade = r7["rooms"]["house_w"]["people"]
check(any(isinstance(c, dict) and {k: (c.get("event") or {}).get("trade", {}).get(k) for k in ("want", "give", "level", "nickname")} == {"want": 525, "give": 587, "level": 30, "nickname": "Minipete"} for o in trade
          for c in (o if isinstance(o, list) else [o])), "the west house's hiker: his Emolga for your Boldore, as BW (White's file: Minipete, Lv 30)")
cts = [tmaps[k] for k in ("PAST_CELESTIAL_TOWER", "PAST_CELESTIAL_TOWER_2F", "PAST_CELESTIAL_TOWER_3F", "PAST_CELESTIAL_TOWER_4F",
                          "PAST_CELESTIAL_TOWER_ROOF")]
check(all(c["exits"] for c in cts) and cts[4]["exits"] == {"v": "PAST_CELESTIAL_TOWER_4F"} and "16,10" in cts[4].get("sign_events", {}),
      "Celestial Tower: five floors up to the roof's bell")
for k in ("PAST_UNOVA_ROUTE_7", "PAST_CELESTIAL_TOWER_2F", "PAST_CELESTIAL_TOWER_3F", "PAST_CELESTIAL_TOWER_4F"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    spots = set(tmaps[k].get("trainer_spots", []))
    check(SP[k].get("wild_tables") and spots and spots <= pool, f"{k}: White's wild tables and trainers ({len(spots)})")

print("20) Skyla on the tower's roof, and the bell")
flags.pop("w1_ct_bell", None)
gym_skyla = [c for c in mi["rooms"]["gym"]["people"][[i for i, o in enumerate(mi["rooms"]["gym"]["people"]) if isinstance(o, list)][0]]
             if c.get("text") == "Skyla"][0]
check("w1_ct_bell" in gym_skyla["condition"], "Skyla's Gym battle waits till the bell's been rung with her")
st = town("PAST_CELESTIAL_TOWER_ROOF", (16, 15))
check(talk(st, "Skyla"), "Skyla waits on the roof")
ev = cts[4]["sign_events"]["16,10"]["event"]
check(ev.get("flag") == "w1_ct_bell", "ringing the bell sends you back to her Gym")

print("21) Twist Mountain, two years ago")
tw = {z: tmaps[k] for z, k in ((198, "PAST_TWIST_MOUNTAIN_ENTRANCE"), (200, "PAST_TWIST_MOUNTAIN"), (199, "PAST_TWIST_MOUNTAIN_MIDDLE"),
                               (201, "PAST_TWIST_MOUNTAIN_UPPER"), (202, "PAST_TWIST_MOUNTAIN_NORTH"))}
check(tw[198]["gated_exits"].get("PAST_TWIST_MOUNTAIN") == ["past_badge_jet"] and tw[198]["edge_to"].get("12,10"),
      "the mouth: in with the Jet Badge")
pairs = 0
bad = []
for z, m in tw.items():
    for tile, land in m.get("edge_to", {}).items():
        x, y = (int(v) for v in tile.split(","))
        ch = m["art"][y][x]
        tgt = m["exits"].get(ch)
        if not tgt or not tgt.startswith("PAST_TWIST"):
            continue
        far = tmaps[tgt]["art"]
        pairs += 1
        if far[land[1]][land[0]] in "c" or far[land[1]][land[0]] in "<>^vn":
            bad.append((z, tile, tgt, land))
check(pairs >= 40 and not bad, f"every passage comes out beside its own partner ({pairs} passages, bad {bad[:3]})")
check({"side"} <= set(tw[202]["rooms"]) and {"side"} <= set(tw[199]["rooms"]), "the two side caves (TM093 Flash Cannon in one)")
for z, m in tw.items():
    k = {198: "PAST_TWIST_MOUNTAIN_ENTRANCE", 200: "PAST_TWIST_MOUNTAIN", 199: "PAST_TWIST_MOUNTAIN_MIDDLE",
         201: "PAST_TWIST_MOUNTAIN_UPPER", 202: "PAST_TWIST_MOUNTAIN_NORTH"}[z]
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(set(m.get("trainer_spots", [])) == pool, f"{k}: White's trainers ({len(pool)})")

print("22) Icirrus and Brycen's ice Gym, two years ago")
ic, n2, dt = tmaps["PAST_ICIRRUS_CITY"], tmaps["PAST_TWIST_MOUNTAIN_NORTH"], tmaps["PAST_DRAGONSPIRAL_TOWER"]
check(n2["exits"].get("^") == "PAST_ICIRRUS_CITY" and "PAST_TWIST_MOUNTAIN_NORTH" in ic["exits"].values()
      and ic["exits"].get("^") == "PAST_DRAGONSPIRAL_TOWER", "Twist Mountain -> Icirrus -> Dragonspiral Tower")
check({"gym", "center", "house_c", "aha", "fan_club"} <= set(ic["rooms"]), "Icirrus: the Gym, Center, a house, Aha's quiz, the Fan Club")
_win = next(sm["map"] for sm in ic["story_maps"] if sm["when"] == ["season:WINTER"])
_rk = _win["rooms"].get("rocket") or {}
_gift = [p for p in _rk.get("people", []) if isinstance(p, dict) and ((p.get("event") or {}).get("gift_item") or {}).get("RAGE_CANDY_BAR")]
check([k for k, v in _win["inside"].items() if v == "rocket"] == ["50,57"] and not [k for k, v in ic["inside"].items() if v == "rocket"]
      and _gift, "the ex-Rocket's house (12-13): its door over the frozen wetlands in winter only; his wife's RageCandyBar")
gy = ic["rooms"]["gym"]
art = gy["art"]
check(gy.get("slide_ice") and sum(r.count("%") for r in art) > 400, "the Gym's floor is White's ice, slid across")
H, W = len(art), len(art[0])
standing = {(x, y) for y, r in enumerate(art) for x, ch in enumerate(r) if ch in "NX"}
_WAYS = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}
_INV = {v: k for k, v in _WAYS.items()}
_cflags = sorted({f["flag"] for f in gy.get("flips", {}).values()})
_flip_at = {tuple(int(v) for v in k.split(",")): _cflags.index(f["flag"]) for k, f in gy.get("flips", {}).items()}
_fl = {(tuple(s["at"]), w): (tuple(v[:2]), s["when"]["flag_condition"]) for s in gy.get("slide_turns", []) for w, v in (s.get("fling") or {}).items()}
check(len(_cflags) == 3 and len(_fl) == 8 and len({v[0] for v in _fl.values()}) == 8 and all(art[v[0][1]][v[0][0]] == "." for v in _fl.values())
      and len(gy.get("leaps", {})) == 13,
      f"White's puzzle: 3 curves and their switches, 8 rides off the curves each to its own blue tile, 12 ramp tiles and the chute "
      f"({len(_cflags)}, {len(_fl)}, {len(gy.get('leaps', {}))})")
def _on(st_, cond):
    return (not st_[_cflags.index(cond[4:])]) if cond.startswith("not ") else st_[_cflags.index(cond)]
def _bars(st_):
    out = set()
    for b in gy.get("barred", []):
        if (b.get("flag") in _cflags and st_[_cflags.index(b["flag"])]) or (b.get("when") and not _on(st_, b["when"]["flag_condition"])):
            continue
        out |= {tuple(t) for t in b["tiles"]}
    return out
def _move(p, d, st_, rides):
    bl, cur, moved = _bars(st_), p, False
    for _ in range(300):
        if moved and art[cur[1]][cur[0]] == "%" and rides:
            ride = _fl.get((cur, _INV[d]))
            if ride and _on(st_, ride[1]):
                return ride[0], st_
        nxt = (cur[0] + d[0], cur[1] + d[1])
        lp = gy["leaps"].get("%d,%d,%s" % (nxt[0], nxt[1], _INV[d]))
        if lp:
            cur, moved = tuple(lp[:2]), True
            d = _WAYS[lp[2]] if len(lp) > 2 else d
            if art[cur[1]][cur[0]] != "%":
                break
            continue
        if not (0 <= nxt[0] < W and 0 <= nxt[1] < H and art[nxt[1]][nxt[0]] in ".%v" and nxt not in standing and nxt not in bl):
            break
        cur, moved = nxt, True
        if cur in _flip_at:
            st_ = tuple(not v if i == _flip_at[cur] else v for i, v in enumerate(st_))
            bl = _bars(st_)
        if art[cur[1]][cur[0]] != "%":
            break
    return (cur, st_) if moved else None
def _reach(rides):
    door = next((x, y) for y, r in enumerate(art) for x, ch in enumerate(r) if ch == "v")
    s0 = ((door[0], door[1] - 2), (False,) * len(_cflags))
    seen_, todo_ = {s0}, [s0]
    while todo_:
        p, st_ = todo_.pop()
        for d in _WAYS.values():
            r_ = _move(p, d, st_, rides)
            if r_ and r_ not in seen_:
                seen_.add(r_); todo_.append(r_)
    at_ = {p for p, _ in seen_}
    return [q for q in standing if not any((q[0] + a, q[1] + b) in at_ for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
unreached = _reach(True)
check(not unreached and (17, 14) in _reach(False),
      f"every trainer and Brycen are reached from the door - slides, switches, rides and ramps; without the rides Brycen isn't "
      f"({len(standing)} people, missed {unreached[:4]})")
for k_ in ("grant", "miriam", "kendrew", "mikiko", "chandra", "thomas"):
    flags["w1_gym_" + k_] = True
for f_ in _cflags:
    flags[f_] = False
t = town("PAST_ICIRRUS_CITY", (17, 61), "gym", face=(0, -1))
def _go(dx, dy, n=160):
    t.anim = 0
    t._step_tile(dx, dy); settle(n)
    return tuple(t.player)
_r1 = (_go(0, -1, 40), _go(0, -1))
_r2 = _go(1, 0)
_go(1, 0, 40)
for _ in range(5):
    _go(0, -1, 40)
_sw = (tuple(t.player), flags.get("w1_icirrus_curve_0"), (19, 54) in t.barred and (17, 54) not in t.barred)
_go(-1, 0, 40)
_r4 = _go(-1, 0)
for _ in range(6):
    _go(1, 0, 40)
_r5 = _go(1, 0)
check(_r1 == ((17, 60), (11, 58)) and _r2 == (22, 58) and _sw == ((23, 53), True, True) and _r4 == (22, 47) and _r5 == (46, 47),
      f"in the Gym as Bulbapedia's walkthrough: up off the door, the curve sends you to the blue tile {_r1}; right to Grant {_r2}; "
      f"the switch turns the curve {_sw}; off it again to the northeast {_r4}; over the jump {_r5}")
flags.pop("past_badge_freeze", None); story.inventory.pop("TM284", None)
st = town("PAST_ICIRRUS_CITY", (17, 15), "gym", face=(0, -1))
talk(st, "Brycen")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(583, 37), (615, 37), (614, 39)], f"Brycen battles with White's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("past_badge_freeze") and story.inventory.get("TM284"), f"the Freeze Badge, a keepsake, and TM284 Frost Breath ({flags.get('past_badge_freeze')}, {story.inventory.get('TM284')}, {[k for k in story.inventory if k.startswith('TM')][:5]})")

print("23) Dragonspiral Tower, two years ago")
check(dt["exits"] == {"v": "PAST_ICIRRUS_CITY"} and {"grounds", "f1", "f2", "f3", "f4", "f5", "f6", "top"} <= set(dt["rooms"]),
      "the tower's grounds and its seven floors")
check(SP["PAST_ICIRRUS_CITY"].get("wild_tables") and SP["PAST_DRAGONSPIRAL_TOWER"].get("wild_tables"), "White's wild tables for both")

print("24) Route 8, the Moor, Tubeline Bridge and Route 9, two years ago")
ic, r8, mo, tl, r9, op = (tmaps[k] for k in ("PAST_ICIRRUS_CITY", "PAST_UNOVA_ROUTE_8", "PAST_MOOR_OF_ICIRRUS", "PAST_TUBELINE_BRIDGE",
                                             "PAST_UNOVA_ROUTE_9", "PAST_OPELUCID_CITY"))
check(ic["exits"].get(">") == "PAST_UNOVA_ROUTE_8" and set(r8["exits"].values()) == {"PAST_ICIRRUS_CITY", "PAST_MOOR_OF_ICIRRUS"}
      and r8["rooms"]["gate"]["exits"].get(">") == "PAST_TUBELINE_BRIDGE" and set(tl["exits"].values()) == {"PAST_UNOVA_ROUTE_8", "PAST_UNOVA_ROUTE_9"}
      and r9["rooms"]["gate_w"]["exits"].get("<") == "PAST_TUBELINE_BRIDGE" and r9["exits"].get(">") == "PAST_OPELUCID_CITY",
      "Icirrus -> Route 8 (and the Moor) -> Tubeline Bridge -> Route 9 -> Opelucid")
check({"mall", "stockroom", "gate_w"} <= set(r9["rooms"]) and r9["rooms"]["stockroom"].get("sign_events"),
      "Shopping Mall Nine and its stockroom's appliances (Rotom's forms)")
for k in ("PAST_UNOVA_ROUTE_8", "PAST_MOOR_OF_ICIRRUS", "PAST_UNOVA_ROUTE_9"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(SP[k].get("wild_tables") and set(tmaps[k].get("trainer_spots", [])) == pool, f"{k}: White's wild tables and trainers ({len(pool)})")

print("25) Opelucid: Drayden at home, Iris leads the Gym (White's Leader), two years ago")
check(op["rooms"]["gate_w"]["exits"].get("<") == "PAST_UNOVA_ROUTE_9" and {"gym", "center", "drayden", "drayden_2f", "house_w", "house_n"} <= set(op["rooms"]),
      "Opelucid: the Gym, the Center, Drayden's house and the others")
flags.pop("w1_ope_drayden_met", None); flags.pop("past_badge_legend", None); story.inventory.pop("TM044", None)
flags["w1_dark_stone"] = True   # (part 32: Drayden waits for the Dark Stone, as BW)
st = town("PAST_OPELUCID_CITY", (21, 18), face=(0, -1))
check(talk(st, "Gym guard"), "the guard: the Leader's at home")
st = town("PAST_OPELUCID_CITY", (4, 6), "drayden", face=(0, -1))
talk(st, "Drayden"); settle(200)
check(flags.get("w1_ope_drayden_met"), "meeting Drayden at his house")
st = town("PAST_OPELUCID_CITY", (21, 18), face=(0, -1))
check(not talk(st, "Gym guard"), "the guard's gone: the Gym is open")
st = town("PAST_OPELUCID_CITY", (27, 4), "gym", face=(0, -1))
check(not talk(st, "Drayden"), "no Drayden in the Gym: White's Leader is Iris")
talk(st, "Iris")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(611, 41), (621, 41), (612, 43)], f"Iris battles with Black and White's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("past_badge_legend") and story.inventory.get("TM044"), "the Legend Badge, a keepsake, and TM044 Dragon Tail")
print("25b) 12-13: a White 2 player's past is Pokemon Black's: the futuristic Opelucid, Drayden leads the Gym")
_sm = op.get("story_maps") or [{}]
check(op["roofs"]["_picture"]["f"] == "w1_ground/120.png" and _sm[0].get("when") == ["not:unova_version:WHITE_2"]
      and _sm[0]["map"]["roofs"]["_picture"]["f"] == "w1_ground/615.png", "Opelucid: Black's look (120) for White 2, White's (615) for Black 2")
flags["unova_version"] = "WHITE_2"
flags.pop("w1_ope_drayden_met", None); flags.pop("past_badge_legend", None); story.inventory.pop("TM044", None)
st = town("PAST_OPELUCID_CITY", (4, 6), "drayden", face=(0, -1))
talk(st, "Drayden"); settle(200)
check(flags.get("w1_ope_drayden_met"), "White 2: meeting Drayden at his house")
st = town("PAST_OPELUCID_CITY", (27, 4), "gym", face=(0, -1))
check(not talk(st, "Iris"), "White 2: no Iris in the Gym")
talk(st, "Drayden")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t == [(611, 41), (621, 41), (612, 43)], f"White 2: Drayden battles with Black's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("past_badge_legend") and story.inventory.get("TM044"), "White 2: Drayden's Legend Badge and TM044")
flags["unova_version"] = "BLACK_2"

print("26) Route 10's Badge Check Gates and Victory Road, two years ago")
op, r10, vr = tmaps["PAST_OPELUCID_CITY"], tmaps["PAST_UNOVA_ROUTE_10"], tmaps["PAST_VICTORY_ROAD"]
check(op["rooms"]["gate_n"]["exits"].get("^") == "PAST_UNOVA_ROUTE_10" and r10["exits"].get("v") == "PAST_OPELUCID_CITY",
      "Opelucid's north gate -> Route 10")
gates = [r10["rooms"]["gate%d" % i] for i in range(1, 10)]
want = ["past_badge_trio", "past_badge_basic", "past_badge_insect", "past_badge_bolt", "past_badge_quake", "past_badge_jet",
        "past_badge_freeze", "past_badge_legend"]
check([g["barred"][0]["until"]["flag_condition"] for g in gates[:8]] == want and gates[8]["exits"].get("^") == "PAST_VICTORY_ROAD",
      "eight Badge Check Gates, Trio to Legend, then the hall to Victory Road")
check(vr["exits"].get("v") == "PAST_UNOVA_ROUTE_10" and len(vr["rooms"]) == 15 and len(vr["inside"]) == 17,
      f"Victory Road: the mountainside, its 14 caves and the Trial Chamber ({len(vr['rooms'])} rooms, {len(vr['inside'])} doors)")
bad = []
for name, c in vr["rooms"].items():
    for L, tgt in c["exits"].items():
        if tgt.startswith("OUT:") and vr["inside"].get(tgt[4:]) != name:
            bad.append((name, L, tgt))
check(not bad, f"every cave's way out leads to its own door on the mountainside ({bad[:3]})")
# (the whole chain: the mountainside's parts and its caves, walked from Route 10's way in up to the summit door)
def _parts(art):
    H, W = len(art), len(art[0]); comp = {}
    for y in range(H):
        for x in range(W):
            if art[y][x] != "c" and (x, y) not in comp:
                k = len(set(comp.values())); st = [(x, y)]; comp[(x, y)] = k
                while st:
                    a_, b_ = st.pop()
                    for c_, d_ in ((a_ + 1, b_), (a_ - 1, b_), (a_, b_ + 1), (a_, b_ - 1)):
                        if 0 <= c_ < W and 0 <= d_ < H and art[d_][c_] != "c" and (c_, d_) not in comp:
                            comp[(c_, d_)] = k; st.append((c_, d_))
    return comp
mc = _parts(vr["art"])
near = lambda comp, t: {comp[(t[0] + a_, t[1] + b_)] for a_, b_ in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if (t[0] + a_, t[1] + b_) in comp}
graph = {}
def _join(a_, b_):
    graph.setdefault(a_, set()).add(b_); graph.setdefault(b_, set()).add(a_)
for d, name in vr["inside"].items():
    for p in near(mc, tuple(int(v) for v in d.split(","))):
        _join(("m", p), ("c", name))
for name, c in vr["rooms"].items():
    for L, tgt in c["exits"].items():
        if tgt.startswith("ROOM:"):
            _join(("c", name), ("c", tgt[5:]))
start = [("m", p) for x in range(31, 34) for p in near(mc, (x, 73))]
seen, todo = set(start), list(start)
while todo:
    for n_ in graph.get(todo.pop(), ()):
        if n_ not in seen:
            seen.add(n_); todo.append(n_)
summit = {("m", p) for p in near(mc, (31, 14))}
check(all(("c", n) in seen for n in vr["rooms"]) and summit & seen,
      f"from Route 10 up through the caves: every cave and the summit reached ({sum(1 for n in vr['rooms'] if ('c', n) in seen)}/14)")
pool = {t["name"] for t in SP["PAST_UNOVA_ROUTE_10"]["trainer_pool"]}
check(SP["PAST_UNOVA_ROUTE_10"].get("wild_tables") and set(r10.get("trainer_spots", [])) == pool, f"Route 10: White's trainers ({len(pool)})")

print("27) the League two years ago: the Elite Four, and N's Castle rising")
vr, lg = tmaps["PAST_VICTORY_ROAD"], tmaps["PAST_POKEMON_LEAGUE"]
check(vr["exits"].get("^") == "PAST_POKEMON_LEAGUE" and "PAST_VICTORY_ROAD" in lg["exits"].values(),
      "Victory Road's summit -> the League's forecourt, and back")
R = lg["rooms"]
check({"plaza", "chamber", "champion", "stairway", "center", "shauntal", "grimsley", "caitlin", "marshal"} <= set(R),
      "the plaza, the four Elite Four rooms, the chamber, the Champion's room, the stairway to the castle")
check(R["plaza"]["sign_events"]["31,44"]["event"]["requires"] == ["w1_e4_shauntal", "w1_e4_grimsley", "w1_e4_caitlin", "w1_e4_marshal"],
      "the statue's lift opens once all four are beaten")
for k in ("w1_e4_shauntal",):
    flags.pop(k, None)
st = town("PAST_POKEMON_LEAGUE", (15, 9), "shauntal", face=(0, -1))
talk(st, "Shauntal")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t and [lv for _p, lv in t] == [48, 48, 48, 50], f"Shauntal battles with White's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("w1_e4_shauntal"), "Shauntal beaten")
ch = R["champion"]
check(any(sc.get("flag") == "w1_castle_rose" for sc in ch.get("scenes", [])) and R["stairway"]["barred"][0]["until"]["flag_condition"] == "w1_castle_rose",
      "the Champion's room: N, Alder beaten, the castle rises; its gate opens once it has")

print("28) N's Castle: Zekrom, N, Ghetsis; Alder; the Hall of Fame")
nc = tmaps["PAST_N_CASTLE"]
check(R["stairway"]["exits"].get("^") == "PAST_N_CASTLE" and nc["exits"].get("v") == "PAST_POKEMON_LEAGUE",
      "the stairway behind the throne -> N's Castle, and back")
NR = nc["rooms"]
check({"hall2", "hall3", "hall4", "hall5", "throne", "r267", "nroom"} <= set(NR), "the castle's five floors, Anthea's room, N's room, the throne room")
ppl = lambda r: [c for o in r["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
_hall = [c["text"].strip() for c in ppl(nc)]
_ldr = [c for c in ppl(nc) if (c.get("condition") or []) == ["w1_castle_sages"]]
check(_hall.count("Sage") == 6 and {c["text"] for c in _ldr} == {"Lenora", "Burgh", "Elesa", "Clay", "Skyla", "Brycen", "Iris", "Drayden"}
      and all(c.get("action") == "EVENT" and "battle" not in c["event"] for c in ppl(nc)),
      "the entrance hall: six Sages, and White's eight Leaders holding them once they burst in - nobody fought, as Black and White")
zek = [c for c in ppl(NR["throne"]) if c.get("action") == "BOSS"]
check(zek and zek[0]["boss"]["id"] == 644 and zek[0]["boss"]["level"] == 50, "the Dark Stone wakes as Zekrom (Lv 50), to battle and catch")
for k in ("w1_n_beaten", "w1_ghetsis_beaten", "past_beat_alder"):
    flags.pop(k, None)
flags["w1_throne_talked"] = True; flags["w1_zekrom_awakened"] = True; flags["w1_dark_stone"] = True
for who, flag, want in (("N", "w1_n_beaten", 643), ("Ghetsis", "w1_ghetsis_beaten", None)):
    st = town("PAST_N_CASTLE", (14, 7) if who == "N" else (14, 42), "throne", face=(0, -1))
    talk(st, who)
    cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
    t = team_of(cur)
    check(t and (want is None or t[0][0] == want), f"{who} battles with White's team ({t})")
    if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
        win(cur)
    settle(300)
    check(flags.get(flag), f"{who} beaten")
st = town("PAST_POKEMON_LEAGUE", (17, 9), "champion", face=(0, -1))
talk(st, "Alder ")
cur = until(("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"), 800)
t = team_of(cur)
check(t and len(t) == 6 and max(lv for _p, lv in t) == 77, f"Alder battles with White's team ({t})")
if type(cur).__name__ in ("TrainerIntroState", "TrainerBattleState", "GymBattleState", "BattleState"):
    win(cur)
settle(300)
check(flags.get("past_beat_alder") and R["champion"]["links"].get("16,6") == ["hof", 8, 17]
      and R["hof"]["scenes"][0]["event"]["travel"] == "NUVEMA_TOWN", "Alder beaten: up to the Hall of Fame, and home to today")

print("29) Route 11 to Lacunosa, two years ago")
op, r11, vb, r12, lac = (tmaps[k] for k in ("PAST_OPELUCID_CITY", "PAST_UNOVA_ROUTE_11", "PAST_VILLAGE_BRIDGE", "PAST_UNOVA_ROUTE_12",
                                              "PAST_LACUNOSA_TOWN"))
check(op["rooms"]["gate_e"]["exits"].get(">") == "PAST_UNOVA_ROUTE_11" and set(r11["exits"].values()) == {"PAST_OPELUCID_CITY", "PAST_VILLAGE_BRIDGE"}
      and vb["rooms"]["gate_w"]["exits"].get("<") == "PAST_UNOVA_ROUTE_11" and vb["rooms"]["gate_e"]["exits"].get(">") == "PAST_UNOVA_ROUTE_12"
      and set(r12["exits"].values()) == {"PAST_VILLAGE_BRIDGE", "PAST_LACUNOSA_TOWN"} and lac["exits"].get("<") == "PAST_UNOVA_ROUTE_12",
      "Opelucid's east gate -> Route 11 -> Village Bridge -> Route 12 -> Lacunosa")
check({"house_1", "bakery", "waders", "house_4", "rest"} <= set(vb["rooms"]), "Village Bridge's houses, the restaurant, the Hip Waders, the rest house")
day = [c for o in lac["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
night = [c for o in lac["rooms"]["house_ne"]["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
check(day and all(c.get("condition") == ["not:time:night"] for c in day) and night and all(c.get("condition") == ["time:night"] for c in night),
      "Lacunosa: its people out by day, indoors by night, as Black and White")
for k in ("PAST_UNOVA_ROUTE_11", "PAST_VILLAGE_BRIDGE", "PAST_UNOVA_ROUTE_12"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(SP[k].get("wild_tables") and set(tmaps[k].get("trainer_spots", [])) == pool, f"{k}: White's wild tables and trainers ({len(pool)})")

print("30) Route 13, Undella and the bay, two years ago")
lac, r13, und, bay = (tmaps[k] for k in ("PAST_LACUNOSA_TOWN", "PAST_UNOVA_ROUTE_13", "PAST_UNDELLA_TOWN", "PAST_UNDELLA_BAY"))
check(lac["exits"].get(">") == "PAST_UNOVA_ROUTE_13" and set(r13["exits"].values()) >= {"PAST_LACUNOSA_TOWN", "PAST_UNDELLA_TOWN"}
      and und["rooms"]["gate"]["exits"].get("^") == "PAST_UNOVA_ROUTE_13" and und["exits"].get(">") == "PAST_UNDELLA_BAY"
      and bay["exits"] == {"<": "PAST_UNDELLA_TOWN"}, "Lacunosa -> Route 13 -> the Undella Gate -> Undella -> the bay")
summer = [c for o in und["rooms"]["villa_e"]["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
check(summer and all(c.get("condition") == ["season:summer"] for c in summer), "Undella's holiday crowd: summer only, as Black and White")
for k in ("PAST_UNOVA_ROUTE_13", "PAST_UNDELLA_BAY"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(SP[k].get("wild_tables") and set(tmaps[k].get("trainer_spots", [])) == pool, f"{k}: White's wild tables and trainers ({len(pool)})")

print("31) Route 14 and the Abundant Shrine, two years ago")
und, r14, ash = (tmaps[k] for k in ("PAST_UNDELLA_TOWN", "PAST_UNOVA_ROUTE_14", "PAST_ABUNDANT_SHRINE"))
check(und["exits"].get("v") == "PAST_UNOVA_ROUTE_14" and set(r14["exits"].values()) == {"PAST_UNDELLA_TOWN", "PAST_ABUNDANT_SHRINE"}
      and ash["exits"] == {"v": "PAST_UNOVA_ROUTE_14"} and "house" in ash["rooms"],
      "Undella's beach -> Route 14 -> the Abundant Shrine (White Forest's gate closed)")
check(sum(c.get("action") == "BOSS" for o in ash["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)) == 1,
      "the past's own Landorus (Jordan 11-29: two of each; section 43)")
for k in ("PAST_UNOVA_ROUTE_14", "PAST_ABUNDANT_SHRINE"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(SP[k].get("wild_tables") and set(tmaps[k].get("trainer_spots", [])) == pool, f"{k}: White's wild tables and trainers ({len(pool)})")

print("34) White Forest and Route 15, two years ago")
r14, r15, wf = (tmaps[k] for k in ("PAST_UNOVA_ROUTE_14", "PAST_UNOVA_ROUTE_15", "PAST_WHITE_FOREST"))
check(r14["rooms"]["gate"]["exits"].get("s") == "PAST_WHITE_FOREST" and r15["rooms"]["gate"]["exits"].get(">") == "PAST_WHITE_FOREST"
      and set(wf["exits"].values()) == {"PAST_UNOVA_ROUTE_14", "PAST_UNOVA_ROUTE_15"} and {"center", "house"} <= set(wf["rooms"]),
      "Route 14's Black Gate -> White Forest (its Center, its house) -> the Black Gate to Route 15")
check({"lab", "trailer"} <= set(r15["rooms"]) and "PAST_MARVELOUS_BRIDGE" not in str(r15), "Route 15: the Transfer Lab and the trailer; west, a dead end (Marvelous Bridge is Black 2's)")
pool = {t["name"] for t in SP["PAST_UNOVA_ROUTE_15"]["trainer_pool"]}
check(SP["PAST_UNOVA_ROUTE_15"].get("wild_tables") and set(r15.get("trainer_spots", [])) == pool, f"Route 15: White's trainers ({len(pool)})")

print("35) Route 16 and Lostlorn Forest, two years ago")
nim, r16, ll = (tmaps[k] for k in ("PAST_NIMBASA_CITY", "PAST_UNOVA_ROUTE_16", "PAST_LOSTLORN_FOREST"))
check(nim["rooms"]["gate_e"]["exits"].get(">") == "PAST_UNOVA_ROUTE_16" and set(r16["exits"].values()) == {"PAST_NIMBASA_CITY", "PAST_LOSTLORN_FOREST"}
      and ll["exits"] == {"v": "PAST_UNOVA_ROUTE_16"} and "camper" in ll["rooms"], "Nimbasa's east gate -> Route 16 -> Lostlorn Forest (its camper)")
check(all(not str(v).startswith("PAST_MARVELOUS") for v in r16["rooms"]["bridge_gate"]["exits"].values()),
      "Route 16's Bridge Gate: Marvelous Bridge (Black 2's) shut")
pool = {t["name"] for t in SP["PAST_UNOVA_ROUTE_16"]["trainer_pool"]}
check(SP["PAST_UNOVA_ROUTE_16"].get("wild_tables") and set(r16.get("trainer_spots", [])) == pool, f"Route 16: White's trainers ({len(pool)})")

print("36) the past's Hall of Fame sets its flag and lands you in today's lab (the Journal's PT_FULL, 11-26)")
from src.states.overworld import common as _common
flags.pop("past_hall_of_fame", None); g.walk_town_pos = g.walk_town_room = None
_hof_ev = tmaps["PAST_POKEMON_LEAGUE"]["rooms"]["hof"]["scenes"][0]["event"]
_common._run_story_event(g.current_state, dict(_hof_ev), lambda c: True, lambda l: None)
check(flags.get("past_hall_of_fame") and g.walk_town_room == ("NUVEMA_TOWN", "lab") and tuple(g.walk_town_pos[1]) == (6, 12),
      f"the Hall of Fame event: past_hall_of_fame set, home into Nuvema's lab ({flags.get('past_hall_of_fame')}, {g.walk_town_room}, {g.walk_town_pos})")
settle(200)

print("37) Routes 17 and 18 and the P2 Laboratory, two years ago")
r1, r17, r18, p2 = (tmaps[k] for k in ("PAST_UNOVA_ROUTE_1", "PAST_UNOVA_ROUTE_17", "PAST_UNOVA_ROUTE_18", "PAST_P2_LABORATORY"))
check(r1["rooms"]["gate"]["exits"].get("<") == "PAST_UNOVA_ROUTE_17" and set(r17["exits"].values()) >= {"PAST_UNOVA_ROUTE_18", "PAST_P2_LABORATORY", "PAST_UNOVA_ROUTE_1"}
      and set(r18["exits"].values()) == {"PAST_UNOVA_ROUTE_17"} and set(p2["exits"].values()) == {"PAST_UNOVA_ROUTE_17"} and "lab" in p2["rooms"],
      "Route 1's gate -> Route 17 (the sea) -> Route 18, and the P2 Laboratory's island")
_eg = [c for o in r18["rooms"]["house"]["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict) and (c.get("event") or {}).get("gift_egg")]
check(_eg and _eg[0]["event"]["gift_egg"] == 636, "Route 18's Ranger: BW's Larvesta Egg")
for k in ("PAST_UNOVA_ROUTE_17", "PAST_UNOVA_ROUTE_18", "PAST_P2_LABORATORY"):
    pool = {t["name"] for t in SP[k]["trainer_pool"]}
    check(SP[k].get("wild_tables") and set(tmaps[k].get("trainer_spots", [])) == pool, f"{k}: White's wild tables and trainers ({len(pool)})")

print("38) Giant Chasm, two years ago")
r13, gm, gcv, gfo = (tmaps[k] for k in ("PAST_UNOVA_ROUTE_13", "PAST_GIANT_CHASM", "PAST_GIANT_CHASM_CAVE", "PAST_GIANT_CHASM_FOREST"))
check(r13["exits"].get("^") == "PAST_GIANT_CHASM" and set(gm["exits"].values()) == {"PAST_UNOVA_ROUTE_13", "PAST_GIANT_CHASM_CAVE"}
      and set(gcv["exits"].values()) == {"PAST_GIANT_CHASM", "PAST_GIANT_CHASM_FOREST"} and gfo["exits"] == {"v": "PAST_GIANT_CHASM_CAVE"},
      "Route 13's north edge -> the Chasm's mouth -> the cave -> the crater forest")
check(gfo["art"][21][62] != "c" and "kyurem" in gfo["rooms"] and gcv["art"][48][23] == "c",
      "Kyurem's cave open (part 33: the past's own, shiny); the forest's second state shut")
check(gfo["art"][47][21] != "c" and gfo["art"][47][22] != "c", "the crater forest's north-west path open (White's grid walls its one row at y 47)")
check(all(SP[k].get("wild_tables") for k in ("PAST_GIANT_CHASM_CAVE", "PAST_GIANT_CHASM_FOREST")), "White's wild tables in the cave and the forest")

print("39) Lostlorn's Zoroark (BW's event: a beast with you)")
_zl = [c for o in tmaps["PAST_LOSTLORN_FOREST"]["people"] for c in (o if isinstance(o, list) else [o])
       if isinstance(c, dict) and (c.get("boss") or {}).get("id") == 571]
check(len(_zl) == 3 and {c["condition"][0] for c in _zl} == {"party_has:243", "party_has:244", "party_has:245"}
      and all(c["boss"]["level"] == 25 and "not:w1_ll_zoroark" in c["condition"] for c in _zl),
      "a stranger by the camper when Raikou, Entei or Suicune is with you: a Zoroark, Lv 25, once")

print("40) the Badge Case: a page for the past's badges from the first trip back, kept into today; today's page in B2W2's order")
from src.states.systems.badge_case import BadgeCaseState
_keep = {k: flags.get(k) for k in ["unova_past", "unlocked_unova_badges"] + ["past_badge_" + b for b in (
    "trio", "basic", "insect", "bolt", "quake", "jet", "freeze", "legend")]}
for k in _keep:
    flags.pop(k, None)
flags["unlocked_unova_badges"] = True
bc = BadgeCaseState(g, g.current_state)
check("UNOVA_PAST" not in bc.unlocked_regions, "no past page before the first trip back")
check([bc._badge_name("UNOVA", i) for i in (1, 2, 7, 8)] == ["Basic Badge", "Toxic Badge", "Legend Badge", "Wave Badge"],
      f"today's page in Black 2's order ({[bc._badge_name('UNOVA', i) for i in range(1, 9)]})")
flags["unova_past"] = True; flags["past_badge_trio"] = True; flags["past_badge_freeze"] = True
story.current_area_key = "ASPERTIA_CITY"   # (today: the page stays)
bc = BadgeCaseState(g, g.current_state)
check("UNOVA_PAST" in bc.unlocked_regions and bc.unlocked_regions.index("UNOVA_PAST") == bc.unlocked_regions.index("UNOVA") + 1,
      f"the past page right after today's Unova ({bc.unlocked_regions})")
check([bc._badge_name("UNOVA_PAST", i) for i in range(1, 9)] == ["Trio Badge", "Basic Badge", "Insect Badge", "Bolt Badge",
      "Quake Badge", "Jet Badge", "Freeze Badge", "Legend Badge"] and sorted(bc.earned_badges["UNOVA_PAST"]) == ["FREEZE", "TRIO"]
      and not bc._starred("UNOVA_PAST", 1),
      f"Black and White's eight, earned by their flags ({[bc._badge_name('UNOVA_PAST', i) for i in range(1, 9)]}, {bc.earned_badges.get('UNOVA_PAST')})")
bc.current_page_idx = bc.unlocked_regions.index("UNOVA_PAST")
try:
    bc.draw(); _drew = True
except Exception as e_:
    _drew = repr(e_)
check(_drew is True, f"the past page draws ({_drew})")
for k, v in _keep.items():
    if v is None:
        flags.pop(k, None)
    else:
        flags[k] = v

for f_ in fails:
    print("  -", f_)
print(f"##### {len(fails)} failures")
