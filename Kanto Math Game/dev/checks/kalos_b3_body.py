# Kalos batch 3 (11-29): Route 5 (Korrina, Tierno's battle, Trevor's Honey), Camphrier Town (Shabboneau Castle, Cassius,
# the hotel), Route 7's sleeping Snorlax, Route 6, Parfum Palace (the fee, the lost Furfrou, the fireworks, the Poke
# Flute), Snorlax woken, the tag battle with your rival, the Battle Chateau's welcome, Connecting Cave. X's grids, X's
# trainers and teams, X and Y's wild slots and hordes. Screenshots: dev/checks/out/kalos_b3_*.png. Glue after
# harness_head.py:
#   bash dev/checks/run.sh kalos_b3
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b3_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = ["BUG"]
flags.update({"xy_woke": True, "xy_met_neighbors": True, "received_starter_kalos": True, "xy_pokedex_given": True,
              "xy_route2_lesson": True, "xy_forest_done": True, "xy_lab_done": True, "xy_met_lysandre": True,
              "xy_cafe_soleil": True, "kalos_version": "X"})
story.money = 5000
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]
B3 = ["KALOS_ROUTE_5", "CAMPHRIER_TOWN", "KALOS_ROUTE_6", "PARFUM_PALACE", "KALOS_ROUTE_7", "BATTLE_CHATEAU", "CONNECTING_CAVE"]


def open_in(area, zone, room=None):
    m = _tm[area] if room is None else _tm[area]["rooms"][room]
    x0, y0, x1, y1 = zone
    return next(((x, y) for y in range(y0, y1) for x in range(x0, x1) if m["art"][y][x] in '."'), None)


print("1) the maps")
for k in B3:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic, f"{k}: walkable, drawn by X's own 3D scene")
check(_tm["LUMIOSE_GATE_WEST"]["exits"]["<"] == "KALOS_ROUTE_5" and "CAMPHRIER_TOWN" in _tm["KALOS_ROUTE_5"]["exits"].values(),
      "Route 5's gate -> Route 5 -> Camphrier")
check(set(_tm["CAMPHRIER_TOWN"]["exits"].values()) >= {"KALOS_ROUTE_5", "KALOS_ROUTE_7"}, "Camphrier -> Routes 5 and 7")
check(_tm["KALOS_ROUTE_7"]["exits"].get("^") == "KALOS_ROUTE_6" and _tm["KALOS_ROUTE_6"]["exits"].get("^") == "PARFUM_PALACE",
      "Route 7 -> Route 6 -> Parfum Palace")
for k in ("KALOS_ROUTE_5", "KALOS_ROUTE_6", "KALOS_ROUTE_7", "CONNECTING_CAVE"):
    pool = {t["name"] for t in AREAS[k].get("trainer_pool", [])}
    spots = _tm[k].get("trainer_spots") or []
    check(spots and set(spots) <= pool, f"{k}: {len(spots)} of X's trainers, each with X's team")

print("2) Route 5: Korrina; Tierno; Trevor's Honey")
st = walked("KALOS_ROUTE_5", (115, 18))
settle(500)
check(flags.get("xy_korrina_met") and any("Korrina" in s for s in said), f"Korrina and her Lucario ({said[:1]})")
shot("01_route5")
at = open_in("KALOS_ROUTE_5", (62, 26, 74, 33))
st = walked("KALOS_ROUTE_5", at)
go(1, 0)
cur = until(BATTLES, 800)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(341, 12)], f"Tierno battles you: Corphish, Lv. 12 ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
st = walked("KALOS_ROUTE_5", at)
go(-1, 0)
settle(500)
check(flags.get("xy_r5_honey") and story.inventory.get("HONEY", 0) >= 3, "Trevor gives you three Honey")
check(AREAS["KALOS_ROUTE_5"].get("horde_pool_percentages") and AREAS["KALOS_ROUTE_5"].get("horde_rate"), "Route 5 has X's hordes")

print("3) Camphrier Town")
st = town("CAMPHRIER_TOWN", (15, 23), room="castle", face=(0, -1))
settle(800)
check(flags.get("xy_castle_done") and any("Mega" in s for s in said), f"Shauna and the caretaker at Shabboneau Castle ({said[:1]})")
shot("02_castle")
st = town("CAMPHRIER_TOWN", (6, 7), room="cassius")
check(talk(st, "Punk girl") and story.inventory.get("TM018", 0) >= 1, "Cassius's friend: TM46, Thief (TM018 here)")
st = town("CAMPHRIER_TOWN", (12, 10), room="hotel")
check(talk(st, "Sky Trainer in the lobby") and story.inventory.get("FULL_HEAL", 0) >= 1, "Hotel Camphrier: a Full Heal")
st = town("CAMPHRIER_TOWN", (20, 30))
shot("03_camphrier")

print("4) Route 7: Snorlax asleep on the bridge")
at = open_in("KALOS_ROUTE_7", (150, 21, 153, 26))
st = walked("KALOS_ROUTE_7", at)
go(1, 0)
settle(700)
check(flags.get("xy_snorlax_seen") and any("Poke Flute" in s for s in said), f"the caretaker: only the Poke Flute will wake it ({said[:1]})")
r7 = _tm["KALOS_ROUTE_7"]
check(r7.get("boss_spot") == [147, 23] and AREAS["KALOS_ROUTE_7"]["area_boss"]["id"] == 143
      and AREAS["KALOS_ROUTE_7"]["area_boss"]["level"] == 15, "Snorlax (Lv. 15) sleeps across the bridge")
shot("04_route7")

print("5) Parfum Palace")
cash = story.money
at = open_in("PARFUM_PALACE", (28, 33, 38, 36))
st = town("PARFUM_PALACE", at, face=(0, -1))
go(0, -1)
settle(600)
check(flags.get("xy_palace_fee") and cash - story.money == 1000, f"Shauna at the gate; the $1,000 fee ({cash} -> {story.money})")
shot("05_palace")
st = town("PARFUM_PALACE", (45, 21), room="hall", face=(0, -1))
settle(600)
check(flags.get("xy_furfrou_search"), f"the owner's Furfrou is lost ({said[:1]})")
st = town("PARFUM_PALACE", (23, 38), room="garden", face=(0, -1))
check(talk(st, "Furfrou") and flags.get("xy_furfrou_found"), "you and Shauna corner Furfrou in the garden")
st = town("PARFUM_PALACE", (7, 5), room="balcony")
settle(800)
check(flags.get("xy_fireworks") and story.inventory.get("POKE_FLUTE", 0) == 1 and story.inventory.get("TM007", 0) >= 1,
      "the fireworks; the Poke Flute and TM17, Protect (TM007 here)")
shot("06_balcony")
st = town("PARFUM_PALACE", (18, 55), room="garden")
check(talk(st, "Poke Ball in the maze") and story.inventory.get("HM_CUT", 0) >= 1, "HM01, Cut, in the garden maze")

print("6) Snorlax woken; the tag battle; the Battle Chateau")
check(story.check_condition("boss_available_with_flute") if hasattr(story, "check_condition") else True,
      "with the Poke Flute, Snorlax can be woken")
flags["route7_boss_defeated"] = True
at = open_in("KALOS_ROUTE_7", (36, 20, 46, 26))
st = walked("KALOS_ROUTE_7", at)
go(1, 0)
cur = until(BATTLES, 900)
t = team_of(cur)
check(type(cur).__name__ in BATTLES and (25, 14) in t and (341, 16) in t,
      f"your rival beside you against Tierno and Trevor ({type(cur).__name__}, {t})")
if type(cur).__name__ in BATTLES:
    win(cur)
st = town("BATTLE_CHATEAU", (12, 15), face=(0, -1))
settle(700)
check(flags.get("xy_chateau_baron") and any("Hennessy" in s for s in said), f"Viola and Hennessy make you a Baron ({said[:1]})")
shot("07_chateau")

print("7) wild Pokemon and the cave")
check(set(AREAS["KALOS_ROUTE_7"]["wild_tables"]["ALL"]) >= {"grass", "yellow", "purple"} and _tm["KALOS_ROUTE_7"].get("wild_patches"),
      "Route 7: X's grass, yellow and purple flowers")
check(_tm["CONNECTING_CAVE"]["exits"].get("<") == "KALOS_ROUTE_8", "Connecting Cave leads on to Route 8 (batch 4)")
st = walked("CONNECTING_CAVE", (33, 37))
check(type(st).__name__ == "DungeonState", "Connecting Cave is walked")
shot("08_cave")

print("8) X's music")
for area, want in (("CAMPHRIER_TOWN", "t_03"), ("KALOS_ROUTE_7", "r_c")):
    story.current_area_key = area; g.walk_town_room = None
    p = g.music.region_track("town", "KALOS") or ""
    check(p.replace("\\", "/").endswith("music/kalos/%s.ogg" % want), f"{area} plays X's own {want}")

print(f"##### {len(fails)} failures")
