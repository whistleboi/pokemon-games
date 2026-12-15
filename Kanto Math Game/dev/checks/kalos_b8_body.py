# Kalos batch 8 (11-30): Route 14 (your rival at the Lumiose gate, the Scary House), Laverre City (Valerie's doll-house
# Gym), the Poke Ball Factory (Team Flare: the Admin, Celosia and Bryony beside your rival), Route 15, the Lost Hotel,
# Route 16 (the Super Rod), Dendemille Town (Sycamore and the legend) and Frost Cavern (Trevor beside you, Mable).
# Built a batch ahead of Lumiose (batch 7): its "Lumiose done" is the Voltage Badge here.
# Screenshots: dev/checks/out/kalos_b8_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b8
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b8_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE"]
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "xy_cafe_soleil": True, "route7_boss_defeated": True,
              "xy_fossil_got": True, "kalos_version": "X", "xy_tower_rival_battled": True, "xy_korrina_mega_battled": True,
              "xy_mega_ring_got": True, "xy_mega_ring": True, "kalos_power_plant_cleared": True})
story.inventory["MEGA_RING"] = 1; story.inventory["HM_SURF"] = 1
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]
B8 = ["KALOS_ROUTE_14", "LAVERRE_CITY", "POKEBALL_FACTORY", "KALOS_ROUTE_15", "LOST_HOTEL", "KALOS_ROUTE_16",
      "DENDEMILLE_GATE_WEST", "DENDEMILLE_TOWN", "DENDEMILLE_GATE_EAST", "FROST_CAVERN"]


def events_of(m):
    out = []
    for o in m.get("people") or []:
        for c in _opts(o):
            if isinstance(c, dict) and c.get("event"):
                ev = c["event"]
                out.append(ev if isinstance(ev, dict) else dict(g_events.get(ev) or {}, _key=ev))
    return out


from src.world import story_events as g_events   # noqa: E402

print("1) the maps")
for k in B8:
    pic = json.dumps((_tm.get(k, {}).get("roofs") or {}).get("_picture") or {})
    check(k in _tm and "xy_ground/" in pic, f"{k}: walkable, drawn by X's own 3D scene")
R14, LAV, FAC, R15, HOT, R16, DEN, FC = (_tm[k] for k in ("KALOS_ROUTE_14", "LAVERRE_CITY", "POKEBALL_FACTORY", "KALOS_ROUTE_15",
                                                         "LOST_HOTEL", "KALOS_ROUTE_16", "DENDEMILLE_TOWN", "FROST_CAVERN"))
check("LAVERRE_CITY" in R14["exits"].values() and "KALOS_ROUTE_14" in LAV["exits"].values(), "Route 14 <-> Laverre City (X's edge)")
check(LAV["rooms"]["gate"]["exits"].get(">") == "KALOS_ROUTE_15" and R15["exits"].get("<") == "LAVERRE_CITY",
      "Laverre's gate -> Route 15")
check("POKEBALL_FACTORY" in LAV["exits"].values() and FAC["exits"].get("v") == "LAVERRE_CITY", "Laverre's north -> the Poke Ball Factory")
check(R15["exits"].get("e") == "LOST_HOTEL" and HOT["exits"].get(">") == "KALOS_ROUTE_15" and HOT["exits"].get("e") == "KALOS_ROUTE_16"
      and R16["exits"].get("e") == "LOST_HOTEL" and HOT.get("split"), "the Lost Hotel: its north half off Route 15, its south half off Route 16")
check("KALOS_ROUTE_16" in R15["exits"].values() and "KALOS_ROUTE_15" in R16["exits"].values(), "Route 15 <-> Route 16 (X's edge)")
check(R15["exits"].get(">") == "DENDEMILLE_GATE_WEST" and _tm["DENDEMILLE_GATE_WEST"]["exits"].get(">") == "DENDEMILLE_TOWN"
      and "DENDEMILLE_GATE_WEST" in DEN["exits"].values(), "Route 15 -> Dendemille's west gate -> Dendemille")
check(DEN["exits"].get("^") == "FROST_CAVERN" and FC["exits"].get("v") == "DENDEMILLE_TOWN", "Dendemille's north path <-> Frost Cavern")
pads = {r: FC["rooms"][r].get("links") or {} for r in ("1f", "2f", "3f", "ice_room")}
xy = lambda k: tuple(int(v) for v in k.split(","))   # noqa: E731
back = all(any(v2[0] == r and abs(xy(k2)[0] - v[1]) + abs(xy(k2)[1] - v[2]) <= 1 for k2, v2 in pads[v[0]].items())
           for r, ls in pads.items() for v in ls.values())   # (each pad lands beside a pad of the far floor's leading back)
check(len(pads["1f"]) >= 12 and len(pads["2f"]) >= 21 and back,
      f"Frost Cavern's floors: each of X's warps to its own partner and back ({ {r: len(v) for r, v in pads.items()} })")
for k in ("KALOS_ROUTE_14", "KALOS_ROUTE_15", "LOST_HOTEL", "KALOS_ROUTE_16", "POKEBALL_FACTORY", "FROST_CAVERN"):
    pool = {t["name"] for t in AREAS[k].get("trainer_pool", [])}
    spots = list(_tm[k].get("trainer_spots") or [])
    for r in (_tm[k].get("rooms") or {}).values():
        spots += r.get("trainer_spots") or []
    check(spots and set(spots) <= pool and len(spots) == len(pool), f"{k}: {len(spots)} of X's trainers, each with X's team")
wt = lambda k: ((AREAS[k].get("wild_tables") or {}).get("ALL") or {})   # noqa: E731
check(wt("KALOS_ROUTE_14").get("rough") and wt("KALOS_ROUTE_15").get("red") and wt("KALOS_ROUTE_16").get("yellow")
      and wt("LOST_HOTEL").get("grass"), "X's wild tables: Route 14's swamp, Route 15's red flowers, Route 16's yellow, the hotel")
check(all(FC["rooms"][r].get("wild_tables") for r in ("1f", "2f", "3f")), "Frost Cavern's floors keep the cave's wild Pokemon")

print("2) Route 14: your rival at the Lumiose gate, the Scary House")
st = walked("KALOS_ROUTE_14", (16, 114))
go(0, -1)
cur = until(BATTLES, 2500)
t = team_of(cur)
check(type(cur).__name__ in BATTLES and (678, 35) in t and (359, 35) in t and any(lv == 37 for _s, lv in t),
      f"at the gate your rival battles: Meowstic, Absol Lv. 35, the starter's last form Lv. 37 ({type(cur).__name__}, {t})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(200)
check(flags.get("xy_r14_rival_battled"), "your rival beaten")
st = g.current_state
go(0, -1)
settle(600)
check(flags.get("xy_r14_friends"), f"Tierno turns up late, and Shauna calls everyone to the Scary House ({said[-2:]})")
shot("01_route14")
st = walked("KALOS_ROUTE_14", (4, 18))
go(0, -1)
settle(900)
check(flags.get("xy_scary_house"), f"in the Scary House the storyteller's tale, and his tip ({said[-3:]})")

print("3) Laverre City and Valerie's Gym")
st = town("LAVERRE_CITY", (4, 45), face=(0, -1))
check(talk(st, "Boy by the gate") and story.inventory.get("TM276", 0) >= 1, "the boy by the Route 14 way in: TM41 Torment (TM276 here)")
shot("02_laverre")
gym = LAV["rooms"]
seen, todo = {"gym"}, ["gym"]
while todo:
    for v in (gym[todo.pop()].get("links") or {}).values():
        if v[0] not in seen:
            seen.add(v[0]); todo.append(v[0])
check({"gym", "gym_r", "gym_l", "gym_top"} <= seen and gym["gym"]["exits"].get("v", "").startswith("OUT:"),
      f"Valerie's doll house: the warp panels lead from the entrance to her room ({sorted(seen)})")
gt = [c.get("text") for r in ("gym", "gym_r", "gym_l") for o in gym[r]["people"] for c in _opts(o) if isinstance(c, dict)]
check({"Furisode Girl Kali", "Furisode Girl Katherine", "Furisode Girl Linnea", "Furisode Girl Blossom"} <= set(gt),
      "the Gym's four Furisode Girls, as X has them")
gl = AREAS["LAVERRE_CITY"]["gym"]["leader"]
check(gl["team"] == [303, 122, 700] and gl["levels"] == [38, 39, 42] and gl["badge_reward"] == "FAIRY" and gl["rewards"].get("TM079"),
      "Valerie: X's Mawile, Mr. Mime and Sylveon; the Fairy Badge; TM99 Dazzling Gleam (TM079 here)")
st = town("LAVERRE_CITY", (15, 6), room="gym_top", face=(0, -1))
check(st.gym_closed() is None, "with the Voltage Badge, Valerie's Gym is open")
shot("03_gym")
story.badges["KALOS"].append("FAIRY")
st = town("LAVERRE_CITY", (23, 25), face=(0, -1))
go(0, -1)
settle(700)
check(flags.get("xy_laverre_tour"), f"out of the Gym, Shauna and Trevor ask you to the Poke Ball Factory ({said[-1:]})")

print("4) the Poke Ball Factory")
st = walked("POKEBALL_FACTORY", (65, 40))
go(0, -1)
settle(900)
check(flags.get("xy_factory_in"), f"Shauna lures the door's grunt away ({said[-2:]})")
shot("04_factory")
pres = FAC["rooms"]["president"]
ev = events_of(pres)
adm = next((e for e in ev if e.get("flag") == "xy_factory_admin_battled"), {})
boss = next((e for e in ev if e.get("flag") == "pokeball_factory_cleared"), {})
opt = (boss.get("battle") or {}).get("battle_options") or {}
check(adm.get("battle", {}).get("team") == [559, 229] and adm["battle"]["levels"] == [37, 38], "the Admin's Scraggy and Houndoom (X's trainer 304)")
check(boss.get("battle", {}).get("team") == [310] and opt.get("double") and opt.get("second_trainer", {}).get("team") == [510]
      and opt.get("partner", {}).get("levels") == [37, 39, 39],
      "Celosia's Manectric and Bryony's Liepard, Lv. 41, two on two with your rival beside you (Lv. 37 / 39 / 39)")
gift = next((e for e in ev if e.get("flag") == "xy_factory_gift_got"), {})
check(gift.get("gift_item") == {"MASTER_BALL": 1, "BIG_NUGGET": 1}, "the president gives both: a Master Ball and a Big Nugget")
bar = LAV["rooms"]["gate"].get("barred") or []
check(any(b.get("until", {}).get("flag_condition") == "pokeball_factory_cleared" for b in bar),
      "Team Flare keeps the gate to Route 15 till the factory is freed")

print("5) Routes 15 and 16, the Lost Hotel")
flags["pokeball_factory_cleared"] = True
st = walked("KALOS_ROUTE_15", (5, 8))
check(type(st).__name__ == "DungeonState", f"Route 15 walks ({type(st).__name__})")
shot("05_route15")
shack = R16["rooms"]["shack"]
check(any(e.get("gift_item", {}).get("SUPER_ROD") for e in events_of(shack)), "the Fishing Shack's Fisherman: the Super Rod")
check(any(e.get("gift_item", {}).get("TM043") for e in events_of(HOT)), "the Lost Hotel's skater teaches TM56 Fling (TM043 here)")
st = walked("LOST_HOTEL", (36, 3))
check(type(st).__name__ == "DungeonState", f"the Lost Hotel walks ({type(st).__name__})")
shot("06_lost_hotel")

print("6) Dendemille: Sycamore and Kalos's legend")
st = town("DENDEMILLE_TOWN", (16, 32), face=(-1, 0))
go(-1, 0)
settle(1200)
check(flags.get("xy_dendemille_sycamore") and "Xerneas" in heard(), f"Sycamore tells of the legend - Xerneas in X ({said[-3:]})")
shot("07_dendemille")

print("7) Frost Cavern")
st = walked("FROST_CAVERN", (74, 67))
go(0, -1, 8)
settle(600)
check(flags.get("xy_fc_mamoswine"), f"across the bridge, the worried Mamoswine and Trevor ({said[-1:]})")
shot("08_frost_cavern")
ev = events_of(FC["rooms"]["3f"])
gr = next((e for e in ev if e.get("flag") == "xy_fc_grunts_battled"), {})
mab = next((e for e in ev if e.get("flag") == "frost_cavern_cleared"), {})
o = (gr.get("battle") or {}).get("battle_options") or {}
check(o.get("double") and "Trevor" in o.get("partner", {}).get("name", "") and gr["battle"]["team"] == [42]
      and o.get("second_trainer", {}).get("team") == [310], "two grunts' Golbat and Manectric (Lv. 42), Trevor beside you")
check(mab.get("battle", {}).get("team") == [229] and mab["battle"]["levels"] == [48], "Mable's Houndoom, Lv. 48 - beating her frees Abomasnow")
check(any(e.get("gift_item", {}).get("ABOMASITE") for e in ev), "the calmed Abomasnow gives the Abomasite")
check("frost_cavern_cleared" in json.dumps(AREAS["DENDEMILLE_TOWN"]), "Route 17 waits on Frost Cavern (the menu's way on, till batch 9)")

print("8) X's music")
mj = json.load(open("assets/audio/music/kalos/music.json", encoding="utf-8"))
for k in ("LAVERRE_CITY", "DENDEMILLE_TOWN", "KALOS_ROUTE_14", "KALOS_ROUTE_15", "KALOS_ROUTE_16", "LOST_HOTEL", "FROST_CAVERN",
          "POKEBALL_FACTORY"):
    check(bool(mj["areas"].get(k)), f"{k} plays X's own {mj['areas'].get(k)}")
check(mj["areas"].get("LAVERRE_CITY") == "c_06" and mj["areas"].get("DENDEMILLE_TOWN") == "t_05",
      "Laverre's own c_06, Dendemille's t_05 (X's map-track table)")

print(f"##### {len(fails)} failures")
