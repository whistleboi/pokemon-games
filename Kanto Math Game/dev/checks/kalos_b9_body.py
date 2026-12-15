# Kalos batch 9 (11-30): Route 17 (Mamoswine Road, walked on foot), Anistar City (Sina's Repeat Balls, the legend's
# tale, your rival before the Gym, Olympia's sphere-maze Gym) and Lysandre's broadcast.
# Built ahead of Lumiose (batch 7): its "Lumiose done" is the Voltage Badge here.
# Screenshots: dev/checks/out/kalos_b9_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b9
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b9_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY"]
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "kalos_version": "X", "xy_mega_ring_got": True,
              "kalos_power_plant_cleared": True, "pokeball_factory_cleared": True, "frost_cavern_cleared": True})
story.inventory["HM_SURF"] = 1
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]
B9 = ["KALOS_ROUTE_17", "ANISTAR_GATE_WEST", "ANISTAR_CITY"]
R17, AN, DGE = _tm["KALOS_ROUTE_17"], _tm["ANISTAR_CITY"], _tm["DENDEMILLE_GATE_EAST"]

print("1) the maps")
for k in B9:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic and k in AREAS, f"{k}: walkable, drawn by X's own 3D scene")
check(DGE["exits"].get(">") == "KALOS_ROUTE_17" and R17["exits"].get("<") == "DENDEMILLE_GATE_EAST",
      "Dendemille's east gate opens onto Route 17")
check(any(b.get("until", {}).get("flag_condition") == "frost_cavern_cleared" for b in DGE.get("barred") or []),
      "Route 17's snow waits on Frost Cavern (Mamoswine won't carry you till Abomasnow is safe)")
check(R17["exits"].get(">") == "ANISTAR_GATE_WEST" and _tm["ANISTAR_GATE_WEST"]["exits"].get(">") == "ANISTAR_CITY"
      and "ANISTAR_GATE_WEST" in AN["exits"].values(), "Route 17 -> Anistar's gate -> Anistar City")
check(len((R17.get("wild_patches") or {}).get("rough", [])) > 400
      and ((AREAS["KALOS_ROUTE_17"].get("wild_tables") or {}).get("ALL") or {}).get("rough"),
      "Route 17's deep snow: X's rough-terrain Pokemon (Snover, Sneasel, Delibird, Abomasnow)")
check(AREAS["KALOS_ROUTE_17"].get("trainer_pool") == [], "Route 17's made-up menu trainer gone (X's only one is a Sky Trainer)")

print("2) Route 17: your rival's Holo Clip")
st = walked("KALOS_ROUTE_17", (125, 94))
go(1, 0, 2)
settle(300)
check(flags.get("xy_r17_clip"), f"near Anistar's gate, your rival calls ahead ({said[-1:]})")
shot("01_route17")

print("3) Anistar: Sina, your rival, the Gym")
st = town("ANISTAR_CITY", (19, 43), face=(-1, 0))
go(-1, 0, 2)
settle(900)
check(flags.get("xy_anistar_sina") and story.inventory.get("REPEAT_BALL", 0) >= 10, f"Sina's 10 Repeat Balls ({said[-2:]})")
shot("02_anistar")
st = town("ANISTAR_CITY", (52, 19), face=(1, 0))
go(1, 0)
cur = until(BATTLES, 2500)
t = team_of(cur)
check(type(cur).__name__ in BATTLES and (678, 44) in t and (359, 44) in t and len(t) == 4 and any(lv == 46 for _s, lv in t),
      f"before the Gym your rival battles: Meowstic, an Eeveelution, Absol Lv. 44, the starter's last form Lv. 46 ({t})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
st = g.current_state
go(0, -1)
settle(600)
check(flags.get("xy_anistar_rival_battled") and flags.get("xy_anistar_heal"), "your rival beaten, and heals your team")
gym = AN["rooms"]["gym"]
gl = AREAS["ANISTAR_CITY"]["gym"]["leader"]
check(gl["team"] == [561, 199, 678] and gl["levels"] == [44, 45, 48] and gl["badge_reward"] == "PSYCHIC" and gl["rewards"].get("TM129"),
      "Olympia: X's Sigilyph, Slowking and Meowstic; the Psychic Badge; TM04 Calm Mind (TM129 here)")
gt = [c.get("text") for o in gym["people"] for c in _opts(o) if isinstance(c, dict)]
check({"Psychic Paschal", "Psychic Harry", "Psychic Arthur", "Hex Maniac Melanie"} <= set(gt) and len(gym.get("links") or {}) == 8,
      "the sphere maze: X's four trainers, and four two-way warp panels down to Olympia")
st = town("ANISTAR_CITY", (37, 59), room="gym", face=(0, -1))
check(st.gym_closed() is None, "with the Fairy Badge, Olympia's Gym is open")
shot("03_gym")

print("4) after the Gym: Lysandre's broadcast")
story.badges["KALOS"].append("PSYCHIC")
st = town("ANISTAR_CITY", (52, 19), face=(1, 0))
go(1, 0)
settle(1200)
check(flags.get("xy_lysandre_broadcast") and "ultimate weapon" in heard(),
      f"your rival's rematch cut short: Lysandre tells all Kalos he leads Team Flare ({said[-1:]})")
shot("04_broadcast")

print("5) Anistar's people")
st = town("ANISTAR_CITY", (8, 10), room="house_legend", face=(0, -1))
check(talk(st, "Monsieur") and "Xerneas" in heard(), "the storyteller tells of Xerneas (version X)")
st = town("ANISTAR_CITY", (8, 9), room="house_hp", face=(0, -1))
check(talk(st, "Psychic") and story.inventory.get("TM272", 0) >= 1, "the Psychic's TM10 Hidden Power (TM272 here)")

print("6) X's music")
mj = json.load(open("assets/audio/music/kalos/music.json", encoding="utf-8"))
check(mj["areas"].get("ANISTAR_CITY") == "c_07" and mj["areas"].get("KALOS_ROUTE_17") == "r_e",
      "Anistar's own c_07, Route 17's r_e (X's map-track table)")

print(f"##### {len(fails)} failures")
