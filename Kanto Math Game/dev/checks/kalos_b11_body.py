# Kalos batch 11 (11-30): Route 18, Terminus Cave's open part, Couriway Town (Sycamore's battle), Route 19 (the three
# friends on the bridge, HM05 Waterfall), Snowbelle City (Wulfric's Gym), Route 20 (the Winding Woods) and the Pokemon
# Village (Wulfric). Built ahead of batch 10: "Team Flare done" is the Journal's geosenge_flare_cleared.
# Screenshots: dev/checks/out/kalos_b11_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b11
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b11_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC"]
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "kalos_version": "X", "xy_mega_ring_got": True,
              "kalos_power_plant_cleared": True, "pokeball_factory_cleared": True, "frost_cavern_cleared": True,
              "lysandre_labs_cleared": True, "geosenge_flare_cleared": True})
story.inventory["HM_SURF"] = 1
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]
B11 = ["KALOS_ROUTE_18", "TERMINUS_CAVE", "COURIWAY_TOWN", "KALOS_ROUTE_19", "SNOWBELLE_CITY", "KALOS_ROUTE_20", "POKEMON_VILLAGE"]
R18, TC, CW, R19, SB, R20, PV = (_tm[k] for k in B11)
from src.world import hms   # noqa: E402

print("1) the maps")
for k in B11:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic, f"{k}: walkable, drawn by X's own 3D scene")
gs = _tm["ANISTAR_CITY"]["rooms"]["gate_south"]
check(gs["exits"].get("<") == "KALOS_ROUTE_18" and R18["exits"].get("^") == "ANISTAR_CITY"
      and any(b.get("until", {}).get("flag_condition") == "geosenge_flare_cleared" for b in gs.get("barred") or []),
      "Anistar's south gate -> Route 18, its road shut till Team Flare is stopped")
check("COURIWAY_TOWN" in R18["exits"].values() and "KALOS_ROUTE_18" in CW["exits"].values(), "Route 18 <-> Couriway (X's edge)")
check(R18["exits"].get("e") == "TERMINUS_CAVE" and TC["exits"].get("v") == "KALOS_ROUTE_18"
      and {"1f", "b1f"} <= set(TC["rooms"]) and len(TC["rooms"]["1f"].get("links") or {}) == 2,
      "Route 18 -> Terminus Cave: its mouth, 1F and B1F (the deepest chamber shut till you're Champion)")
check(CW["rooms"]["gate"]["exits"].get("<") == "KALOS_ROUTE_19" and R19["exits"].get("^") == "COURIWAY_TOWN"
      and R19["exits"].get("<") == "SNOWBELLE_CITY" and SB["rooms"]["gate_east"]["exits"].get(">") == "KALOS_ROUTE_19",
      "Couriway's gate -> Route 19 -> Snowbelle's east gate")
check("KALOS_ROUTE_20" in SB["exits"].values() and R20["exits"].get("<") == "POKEMON_VILLAGE" and PV["exits"].get(">") == "KALOS_ROUTE_20",
      "Snowbelle -> Route 20 -> the Pokemon Village")
check(len(R20.get("links") or {}) >= 60, f"the Winding Woods: X's {len(R20.get('links') or {})} warp tiles, each to its own partner")
for k in ("KALOS_ROUTE_18", "TERMINUS_CAVE", "KALOS_ROUTE_19", "KALOS_ROUTE_20"):
    pool = {t["name"] for t in AREAS[k].get("trainer_pool", [])}
    spots = list(_tm[k].get("trainer_spots") or [])
    for r in (_tm[k].get("rooms") or {}).values():
        spots += r.get("trainer_spots") or []
    check(spots and set(spots) <= pool and len(spots) == len(pool), f"{k}: {len(spots)} of X's trainers, each with X's team")
check(all(((AREAS[k].get("wild_tables") or {}).get("ALL") or {}) for k in ("KALOS_ROUTE_18", "TERMINUS_CAVE", "KALOS_ROUTE_19",
                                                                            "KALOS_ROUTE_20", "POKEMON_VILLAGE")),
      "X's wild tables on Routes 18-20, Terminus Cave and the Pokemon Village")
check(AREAS["KALOS_ROUTE_19"].get("on_enter_event") is None, "Route 19's menu-era battles on arrival gone (the bridge scene has them)")

print("2) Route 18's bridge, Couriway's Sycamore")
st = walked("KALOS_ROUTE_18", (26, 23))
go(1, 0, 8)
p = tuple(getattr(getattr(g.current_state, "run", None), "player", None) or (0, 0))
check(p[0] >= 34, f"across X's bridge over the gorge ({p})")
shot("01_route18")
st = town("COURIWAY_TOWN", (19, 41), face=(0, -1))
go(0, -1)
cur = until(BATTLES, 2500)
t = team_of(cur)
check(type(cur).__name__ in BATTLES and sorted(t) == [(3, 50), (6, 50), (9, 50)],
      f"by the falls, Sycamore battles you with Venusaur, Charizard and Blastoise, Lv. 50 ({t})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
check(flags.get("xy_couriway_sycamore_battled"), "Sycamore beaten")
shot("02_couriway")

print("3) Route 19: Shauna, Tierno and Trevor on the bridge")
want = {"xy_r19_shauna": 706, "xy_r19_tierno": 663, "xy_r19_trevor": 671}
walked("KALOS_ROUTE_19", (37, 48))
def step(dx, dy):   # (one step, no retry: a scene's battle may start on it)
    st = g.current_state
    if hasattr(st, "step"):
        st.step(dx, dy)
    settle(40)


for who, sp in want.items():
    step(-1, 0)
    cur = until(BATTLES, 2500)
    t = team_of(cur)
    check(type(cur).__name__ in BATTLES and sp in [s for s, _l in t], f"{who[7:].title()} battles you ({t})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)
    step(1, 0)
step(-1, 0)
settle(900)
check(story.inventory.get("HM_WATERFALL", 0) >= 1 and flags.get("xy_waterfall"), f"Shauna gives HM05 Waterfall ({said[-1:]})")
check(all(v != "HM_WATERFALL" for d in vars(hms).values() if isinstance(d, dict) and isinstance(d.get("KALOS"), dict)
          for v in d["KALOS"].values()), "Waterfall is X's story gift, not the Fairy Badge's")
shot("03_route19")

print("4) Snowbelle and the Pokemon Village: Wulfric")
st = town("SNOWBELLE_CITY", (44, 17), room="gym", face=(0, -1))
check(st.gym_closed() is not None, "Wulfric's Gym is shut while he's out in the Winding Woods")
st = walked("POKEMON_VILLAGE", (60, 22))
go(-1, 0, 2)
settle(1200)
check(flags.get("xy_wulfric_met"), f"in the Pokemon Village, Wulfric ({said[-1:]})")
shot("04_village")
st = town("SNOWBELLE_CITY", (10, 74), room="gym", face=(0, -1))
check(st.gym_closed() is None, "back at Snowbelle, his Gym is open")
gl = AREAS["SNOWBELLE_CITY"]["gym"]["leader"]
check(gl["team"] == [460, 615, 713] and gl["levels"] == [56, 55, 59] and gl["badge_reward"] == "ICEBERG" and gl["rewards"].get("TM135"),
      "Wulfric: X's Abomasnow, Cryogonal and Avalugg; the Iceberg Badge; TM13 Ice Beam (TM135 here)")
gt = [c.get("text") for o in SB["rooms"]["gym"]["people"] for c in _opts(o) if isinstance(c, dict)]
check({"Ace Trainer Imelda", "Ace Trainer Viktor", "Ace Trainer Shannon", "Ace Trainer Theo"} <= set(gt), "the Gym's four Ace Trainers")
shot("05_gym")

print("5) X's music")
mj = json.load(open("assets/audio/music/kalos/music.json", encoding="utf-8"))
check(mj["areas"].get("SNOWBELLE_CITY") == "c_08" and mj["areas"].get("KALOS_ROUTE_18") == "r_f" and mj["areas"].get("POKEMON_VILLAGE") == "d_06",
      "Snowbelle's own c_08, Routes 18-19 r_f, the Village d_06 (X's map-track table)")

print(f"##### {len(fails)} failures")
