# Kalos batch 12 (11-30): to the League - Route 21 (the Draco Meteor tutor), the League gate (Ace Trainer Robbie's badge
# check), Victory Road's caves (X's 21 trainers, the healing Ranger, your rival's last battle), Route 22's south side and
# the Chamber of Emptiness, the Pokemon League (the four Elite Four in any order, Diantha and her Mega Gardevoir, the Hall
# of Fame), and X's parade in Lumiose (the Honor of Kalos, AZ's battle, his Floette's return).
# Screenshots: dev/checks/out/kalos_b12_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b12
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b12_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC", "ICEBERG"]
flags.update({"received_starter_kalos": True, "kalos_version": "X", "geosenge_flare_cleared": True, "lysandre_labs_cleared": True,
              "xy_tower_lit": True, "xy_kings_rock": True, "xy_az_crater": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]


def fight():
    cur = until(BATTLES, 1500)
    t = team_of(cur)
    if type(cur).__name__ in BATTLES:
        win(cur)
    return t


print("1) the maps")
for k in ("KALOS_ROUTE_21", "KALOS_LEAGUE_GATE", "VICTORY_ROAD_KALOS", "KALOS_POKEMON_LEAGUE"):
    check(k in _tm and "xy_ground/" in json.dumps(_tm[k].get("roofs") or {}), f"{k}: walkable, drawn by X's own 3D scene")
vr = _tm["VICTORY_ROAD_KALOS"]
check(len(vr["rooms"]) == 7, f"Victory Road: X's seven caves ({len(vr['rooms'])})")
spots = [n for r in vr["rooms"].values() for n in (r.get("trainer_spots") or [])]
check(len(spots) == 21 and set(spots) <= {t["name"] for t in AREAS["VICTORY_ROAD_KALOS"]["trainer_pool"]},
      f"X's 21 Victory Road trainers, each with X's team ({len(spots)})")
check(_tm["SNOWBELLE_CITY"]["rooms"]["gate_west"]["exits"].get("<") == "KALOS_ROUTE_21", "Snowbelle's west gate -> Route 21")
check(_tm["KALOS_ROUTE_22"]["exits"].get(">") == "KALOS_LEAGUE_GATE" and "chamber" in _tm["KALOS_ROUTE_22"].get("rooms", {}),
      "Route 22's east end is the League gate's; the Chamber of Emptiness between the falls")
lg = _tm["KALOS_POKEMON_LEAGUE"]["rooms"]
check({"malva", "siebold", "wikstrom", "drasna", "radiant", "hof", "hall", "center"} <= set(lg), "the League: the hall, four chambers, the Radiant Chamber, the Hall of Fame")

print("2) the League gate")
st = town("KALOS_LEAGUE_GATE", (13, 61), face=(0, -1))
talk(st, "Ace Trainer Robbie")
t = fight()
check((230, 57) in t and flags.get("xy_robbie"), f"eight Badges: Robbie's Carbink, Raichu and Kingdra ({t})")
shot("01_gate")

print("3) Victory Road: your rival")
st = town("VICTORY_ROAD_KALOS", (38, 12), room="c4")
st = walked("VICTORY_ROAD_KALOS", (38, 13))
flags.pop("xy_vr_rival_seen", None)
from src.world import story_events
ev = story_events.EVENTS["xy_vr_rival"]
check(ev["battle"]["levels"] == [57, 57, 58, 59, 61] and ev["battle"]["rewards"].get("MAX_REVIVE") == 2,
      "your rival's last battle: X's five, Lv. 57-61, and two Max Revives")
rv = vr["rooms"]["c4"]
check(any(c.get("then") == "event:xy_vr_rival" for s in rv.get("scenes", []) for c in s.get("cast", [])), "the scene at X's spot by the ruins")
shot("02_victory_road")

print("4) the Elite Four and Diantha")
for name, room_ in (("Malva", "malva"), ("Siebold", "siebold"), ("Wikstrom", "wikstrom"), ("Drasna", "drasna")):
    st = town("KALOS_POKEMON_LEAGUE", (19, 9), room=room_, face=(0, -1))
    talk(st, name)
    t = fight()
    check(flags.get("xy_e4_" + room_) and any(lv == 65 for _s, lv in t), f"{name}: X's four, the last Lv. 65 ({t})")
shot("03_e4")
st = town("KALOS_POKEMON_LEAGUE", (19, 20), room="radiant", face=(0, -1))
talk(st, "Diantha")
t = fight()
check(flags.get("beat_kalos_champion") and (282, 68) in t, f"Champion Diantha: Mega Gardevoir Lv. 68 ({t})")
shot("04_diantha")

print("5) the Hall of Fame, the parade, AZ")
hof = lg["hof"]
check(any(s.get("event", {}).get("scene") == "hall_of_fame" and s["event"].get("travel") == "LUMIOSE_CENTRICO" for s in hof.get("scenes", [])),
      "the Hall of Fame records your team, then the parade in Lumiose")
az = story_events.EVENTS["xy_az_battle"]
check(az["battle"]["team"] == [324, 561, 623],
      "AZ's Torkoal, Sigilyph and Golurk; the Honor of Kalos; home to Vaniville")
flags["xy_hall_of_fame"] = True
flags["hall_of_fame_due_KALOS_POKEMON_LEAGUE"] = True
st = town("LUMIOSE_CENTRICO", (55, 82))
t = fight()
check(flags.get("xy_parade") and (623, 60) in t, f"the parade: Sycamore's medal, then AZ's battle ({t})")
settle(400)
check(story.inventory.get("HONOR_OF_KALOS", 0) >= 1, "the Honor of Kalos")
settle(600)
check(not flags.get("hall_of_fame_due_KALOS_POKEMON_LEAGUE") and flags.get("xy_home_champion"),
      "home to Vaniville: X's ending done, and only then the call to move on")
shot("05_parade")

print(f"##### {len(fails)} failures")
