# Kalos batch 10 (11-30): Team Flare's end - Lysandre Cafe's secret door, Lysandre Labs (warp and spin panels, the four
# scientists, the Elevator Key, AZ, Xerosic's buttons), Geosenge with the weapon risen (a story map), Team Flare's Secret
# HQ (Lysandre, the tag battles beside your rival, Shauna's lock-breaker, the Admins, your version's legend, Lysandre's
# Mega Gyarados), the crater and AZ's tale.
# Screenshots: dev/checks/out/kalos_b10_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b10
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b10_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC"]
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "kalos_version": "X", "kalos_power_plant_cleared": True,
              "xy_tower_lit": True, "xy_kings_rock": True, "xy_lysandre_broadcast": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]


def opts_of(m):
    return [c for o in m["people"] for c in _opts(o) if isinstance(c, dict)]


def fight(cur, want=None):
    t = team_of(cur)
    if type(cur).__name__ in BATTLES:
        win(cur)
    return t


print("1) the maps")
labs, hq, geo = _tm["LYSANDRE_LABS"], _tm["GEOSENGE_FLARE_HQ"], _tm["GEOSENGE_TOWN"]
for k in ("LYSANDRE_LABS", "GEOSENGE_FLARE_HQ"):
    check("xy_ground/" in json.dumps(_tm[k]["roofs"]), f"{k}: walkable, drawn by X's own 3D scene")
check(len(labs.get("links") or {}) == 14, f"the Labs' 14 warp panels, each to X's partner ({len(labs.get('links') or {})})")
check(sum(r.count(c) for r in labs["art"] for c in "3456") == 34, "the Labs' 34 spin panels, each its own way")
check({"defenders", "lab_ne", "mable", "rest", "reports", "hall", "b3"} <= set(labs["rooms"]), "the Labs' rooms, the hallway and B3F")
check(len(geo.get("story_maps") or []) == 2, "Geosenge: the weapon risen, then the crater (story maps)")
check({"hall", "chamber"} <= set(hq["rooms"]), "the Secret HQ: the lobby, the hall, the legend's chamber")
check(len(labs.get("trainer_spots") or []) == 8 and set(labs["trainer_spots"]) <= {t["name"] for t in AREAS["LYSANDRE_LABS"]["trainer_pool"]},
      "the Labs' eight Grunts stand where X has them, with X's teams")

print("2) Lysandre Cafe: the password")
st = town("LUMIOSE_PLAZAS", (6, 11), room="lysandre_cafe", face=(0, -1))
for name in ("Team Flare Grunt", "Team Flare Grunt "):
    st = g.current_state
    ok = talk(st, name)
    cur = until(BATTLES, 800)
    fight(cur)
check(flags.get("xy_cafe_grunt_2"), "two Grunts beaten: \"open sesame\" - the cabinet slides away")
shot("01_cafe")

print("3) Lysandre Labs")
st = town("LYSANDRE_LABS", (25, 30), face=(0, -1))
cur = until(BATTLES, 1500)
t = fight(cur)
check((130, 49) in t and (619, 45) in t, f"Lysandre's welcome: X's Mienfoo, Murkrow, Pyroar, Gyarados Lv. 49 ({t})")
check(flags.get("xy_labs_lysandre"), "Lysandre beaten")
shot("02_labs")
st = town("LYSANDRE_LABS", (8, 8), room="mable", face=(0, -1))
talk(st, "Mable")
cur = until(BATTLES, 800)
fight(cur)
check(story.inventory.get("XY_ELEVATOR_KEY", 0) >= 1, "Mable's Elevator Key")
st = town("LYSANDRE_LABS", (6, 22), room="b3", face=(0, -1))
st = g.current_state
talk(st, "Xerosic")
cur = until(BATTLES, 800)
t = fight(cur)
check((687, 48) in t, f"Xerosic's Crobat and Malamar ({t})")
st = town("LYSANDRE_LABS", (6, 22), room="b3", face=(0, -1))
talk(st, "Xerosic")
pk = g.current_state
if type(pk).__name__ == "PickListState":
    pk.pick("blue"); settle(100)
check(flags.get("lysandre_labs_cleared"), f"the blue button - and Xerosic wakes the weapon anyway ({said[-1:]})")
shot("03_b3")

print("4) Geosenge: the weapon risen")
st = town("GEOSENGE_TOWN", (2, 8))
check(st.town_map is geo["story_maps"][0]["map"] or st.town_map.get("exits", {}).get("^") == "GEOSENGE_FLARE_HQ",
      "Geosenge is X's ruined town now, the stairs to the HQ open at the northwest")
talk(st, "Team Flare Grunt")
cur = until(BATTLES, 800)
fight(cur)
check(flags.get("xy_hq_door_grunt"), "the Grunt at the stairs beaten")
shot("04_geosenge")

print("5) the Secret HQ")
st = town("GEOSENGE_FLARE_HQ", (11, 38), face=(0, -1))
cur = until(BATTLES, 1500)
t = fight(cur)
check((130, 51) in t, f"Lysandre in the lobby: Gyarados Lv. 51 ({t})")
st = town("GEOSENGE_FLARE_HQ", (70, 9), room="hall")
settle(600)
check(flags.get("xy_hq_shauna"), "Shauna catches up: friends stick together")
hall = opts_of(hq["rooms"]["hall"])
check(sum(1 for c in hall if (c.get("event", {}).get("battle", {}).get("battle_options") or {}).get("partner")) == 3,
      "three tag battles in the hall, your rival beside you")
for n in range(2, 8):
    flags["xy_hq_admin_%d" % n] = True
flags.update({"xy_hq_pair_1": True, "xy_hq_pair_2": True, "xy_hq_pair_3": True, "xy_hq_unlocked": True, "xy_hq_lure": True})
st = town("GEOSENGE_FLARE_HQ", (5, 12), room="chamber", face=(0, -1))
boss = [dict(c, boss=c["event"]["legend"]) for c in opts_of(hq["rooms"]["chamber"]) if (c.get("event") or {}).get("legend")]
check(any(c["boss"]["id"] == 716 and "world:kalos_story:version_x" in c["condition"] for c in boss)
      and any(c["boss"]["id"] == 717 and "world:kalos_story:version_y" in c["condition"] for c in boss),
      "the legend: Xerneas in X, Yveltal in Y, Lv. 50 - back until caught")
shot("05_chamber")
talk(st, "Xerneas")
cur = until(("WildBattleState",), 800)
check(type(cur).__name__ == "WildBattleState" and getattr(cur, "victory_flag", None) == "xy_legend_caught",
      f"talking to Xerneas starts the catchable battle ({type(cur).__name__})")
st = town("GEOSENGE_FLARE_HQ", (5, 12), room="chamber", face=(0, -1))
from src.world import story_events
fin = story_events.EVENTS["xy_hq_final"]
check(fin["battle"]["mega"] == 130 and fin["battle"]["levels"][-1] == 53 and fin["flag"] == "geosenge_flare_cleared",
      "Lysandre's last battle: Mega Gyarados Lv. 53; the weapon's last blast; out to Geosenge")

print("6) the crater, AZ")
flags["geosenge_flare_cleared"] = True
st = town("GEOSENGE_TOWN", (30, 70))
settle(900)
check(flags.get("xy_az_crater"), f"AZ at the crater: the king who built the weapon ({said[-2:]})")
shot("06_crater")

print(f"##### {len(fails)} failures")
