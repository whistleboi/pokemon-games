# Kalos batch 15 (12-01): the ride Pokemon and three map mechanics, as X plays them - Route 9's Rhyhorn and Route 17's
# Mamoswine (rough ground / deep snow only they cross, rocks they smash, on by talking to them - 12-14 gap G1, as X -
# off at the gates),
# Route 12's Skiddo (leaps the ledges, no picking things up while riding), the Gogoat Shuttle (Lumiose, $200 along one
# boulevard), Route 5's grind rails (Roller Skates), the Lost Hotel's Punk Guy (the backflip and the 360 first) and the
# Poke Ball Factory's belts (the switch turns them round). Each: shut before, works after the right thing.
#   bash dev/checks/run.sh kalos_b15ride
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.states.overworld import dungeon as _dg

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC"]
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "kalos_version": "X", "move_offer_kalos": True,
              "kalos_power_plant_cleared": True, "pokeball_factory_cleared": True, "frost_cavern_cleared": True,
              "xy_factory_in": True, "xy_factory_floor": True})
story.inventory.pop("HM_ROCK_SMASH", None)   # (the rides smash their own rocks: no HM needed)
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_rides = json.load(open("dev/builders/town_maps/kalos_rides.json", encoding="utf-8"))
RIDES = ("xy_ride_rhyhorn", "xy_ride_mamoswine", "xy_ride_skiddo")
for _k in ("KALOS_ROUTE_5", "KALOS_ROUTE_9", "KALOS_ROUTE_12", "KALOS_ROUTE_17", "LOST_HOTEL"):   # (the routes' own story
    for _s in _tm[_k].get("scenes") or []:                                                            #  scenes, played already:
        if _s.get("flag") and not _s.get("every"):                                                    #  Korrina's Lucario on Route 5)
            flags[_s["flag"]] = True
story.inventory["VS_SEEKER"] = 1   # (else it is handed over on the first route)


def here():
    return tuple(g.current_state.run.player)


def refresh(st):
    st._clear_boulders()
    st._sync_figures()


def walks(st, t):
    refresh(st)
    return st.run.floor.walkable(*t)


def edge(m, rough):
    """A plain tile you can stand on, beside a tile of rough (the step from it onto the rough)."""
    rough = {tuple(t) for t in rough}
    for y, r in enumerate(m["art"]):
        for x, c in enumerate(r):
            if c == "." and (x, y) not in rough:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + dx, y + dy) in rough:
                        return (x, y), (dx, dy)
    return None, None


def figure(st, text, cond=None):
    refresh(st)
    return next((m for m in st.run.floor.movers if m.kind == "figure" and isinstance(m.payload, dict)
                 and str(m.payload.get("text", "")).startswith(text) and (cond is None or cond(m.payload))), None)


def use(st, m):
    said.clear()
    st._use_figure(m)
    settle(80)
    refresh(g.current_state)


def ride_test(area, flag, gate, gate_at, who, rough, rock_words):
    print(f"   {area}: {who}")
    for f in RIDES:
        flags.pop(f, None)
    m = _tm[area]
    bars = [b for b in m.get("barred", []) if (b.get("until") or {}).get("flag_condition") == flag]
    check(len(bars) == 1 and len(bars[0]["tiles"]) > 100, f"{area}: X's rough ground barred till you ride ({len(bars[0]['tiles']) if bars else 0} tiles)")
    p, d = edge(m, bars[0]["tiles"] if bars else rough)
    st = walked(area, p)
    check(not flags.get(flag), f"{area}: coming onto the route, you're on foot (G1: no climbing on by itself)")
    rides = [o for o in m["people"] for o in (o if isinstance(o, list) else [o])
             if isinstance(o, dict) and o.get("text") == who and (o.get("event") or {}).get("flag_values", {}).get(flag)]
    check(len(rides) == 2, f"{area}: a {who} waits at each end of the route ({len(rides)})")
    mon = figure(st, who, lambda pl: pl.get("text") == who)
    check(mon is not None, f"{area}: the {who} stands by the way on")
    if mon is not None:
        use(st, mon)
    check(flags.get(flag), f"{area}: talk to the {who} and you ride it ({said[-2:]})")
    check(figure(g.current_state, who, lambda pl: pl.get("text") == who) is None, f"{area}: while you ride it, it isn't standing there too")
    flags.pop(flag, None)
    check(not walks(st, (p[0] + d[0], p[1] + d[1])), f"{area}: on foot, the rough ground is shut")
    st.run.player = p
    go(*d)
    check(here() == p, f"{area}: a step onto it on foot goes nowhere ({here()})")
    flags[flag] = True
    check(walks(st, (p[0] + d[0], p[1] + d[1])), f"{area}: riding, the rough ground opens")
    st.run.player = p
    go(*d)
    check(here() == (p[0] + d[0], p[1] + d[1]), f"{area}: riding, the step onto it is taken ({here()})")
    rocks = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "0"]
    check(len(rocks) == 10 and m.get("smash_wild"), f"{area}: X's ten rocks stand in the way ({len(rocks)})")
    rx, ry = rocks[0]
    side = next((rx + a, ry + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if walks(st, (rx + a, ry + b)))
    st.run.player = side
    said.clear()
    go(rx - side[0], ry - side[1])
    settle(60)
    check(str(g.current_state.run.floor.decor.get((rx, ry), "")) == "" and rock_words in heard(),
          f"{area}: riding, walking into a rock smashes it ({heard()[:70]})")
    st2 = town(gate, gate_at)
    check(not flags.get(flag), f"{area}: into {gate}, you get off ({said[-1:]})")


# ------------------------------------------------------------------------------------------------ 1) Route 9
print("1) Route 9's Rhyhorn")
ride_test("KALOS_ROUTE_9", "xy_ride_rhyhorn", "AMBRETTE_GATE", (13, 5), "Rhyhorn", _rides["route9_rough"], "Rhyhorn charged")
flags["xy_ride_rhyhorn"] = True
st = walked("KALOS_ROUTE_9", (3, 13))
start = (0, 3, 13)
cave = (0, 88, 2)
got = st._step_route(start, cave, "the cave", reach=True)
check(cave in got, "riding, the way (the Journal's search) reaches Glittering Cave from the gate")
for f in RIDES:
    flags.pop(f, None)
refresh(st)
got = st._step_route(start, cave, "the cave", reach=True)
check(cave not in got, "on foot, it doesn't")

# ------------------------------------------------------------------------------------------------ 4) Route 17
print("4) Route 17's Mamoswine")
ride_test("KALOS_ROUTE_17", "xy_ride_mamoswine", "DENDEMILLE_GATE_EAST", (13, 5), "Mamoswine",
          _tm["KALOS_ROUTE_17"]["wild_patches"]["rough"], "Mamoswine plowed")

for f in RIDES:
    flags.pop(f, None)
flags["xy_ride_mamoswine"] = True
st = walked("KALOS_ROUTE_17", (48, 54))
got = st._step_route((0, 48, 54), (0, 144, 94), "Anistar", reach=True)
check(flags.get("xy_ride_mamoswine") and (0, 144, 94) in got, "riding, the way (the Journal's search) reaches Anistar's gate")

# ------------------------------------------------------------------------------------------------ 2) Route 12
print("2) Route 12's Skiddo")
for f in RIDES:
    flags.pop(f, None)
m12 = _tm["KALOS_ROUTE_12"]
ledge = next((x, y) for y, r in enumerate(m12["art"]) for x, c in enumerate(r) if c == "(" and m12["art"][y][x - 1] == "." and m12["art"][y][x + 1] == ".")
below = (ledge[0] - 1, ledge[1])
st = walked("KALOS_ROUTE_12", below)
check(not flags.get("xy_ride_skiddo"), "on Route 12 you're on foot")
go(1, 0)
check(here() == below, f"on foot, a ledge can't be climbed ({ledge}: {here()})")
sk = figure(st, "Skiddo", lambda o: (o.get("condition") or [None])[0] == "not:xy_ride_skiddo")
check(sk is not None, "an awake Skiddo offers a ride")
if sk:
    use(st, sk)
check(flags.get("xy_ride_skiddo"), f"talking to it, you ride Skiddo ({said[-1:]})")
st = g.current_state
st.run.player = below
go(1, 0)
check(here() in (ledge, (ledge[0] + 1, ledge[1])), f"riding, Skiddo leaps up the ledge ({here()})")
st.run.player = (ledge[0] + 1, ledge[1])
go(-1, 0)
check(here() == ledge, f"riding, the ledge is level ground both ways ({here()})")
ball = figure(st, "Poke Ball", lambda o: "xy_ride_skiddo" in (o.get("condition") or []))
check(ball is not None, "a Poke Ball while riding: its riding line is up")
if ball:
    before = dict(story.inventory)
    use(st, ball)
    check(not flags.get("xy_ride_skiddo") and dict(story.inventory) == before, f"you can't pick it up riding: you get off first ({said[:1]})")
    ball2 = figure(g.current_state, "Poke Ball")
    if ball2:
        use(g.current_state, ball2)
    check(dict(story.inventory) != before, "on foot, the ball is picked up")
flags["xy_ride_skiddo"] = True
st = walked("KALOS_ROUTE_12", below)
check(not flags.get("xy_ride_skiddo"), "back on Route 12 you're on foot again (the Skiddo stay at the ranch)")

# ------------------------------------------------------------------------------------------------ 3) Gogoat Shuttle
print("3) The Gogoat Shuttle")
LU = _tm["LUMIOSE_CITY"]
gog = [o for p in LU["people"] for o in (p if isinstance(p, list) else [p]) if isinstance(o, dict) and o.get("text") == "Gogoat Shuttle"]
check(len(gog) == 3 and all((o["event"] or {}).get("flat") == 200 for o in gog), f"South Boulevard (zone 63) has its three Gogoat stops, $200 ({len(gog)})")
allstops = sum(1 for k in ("LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST", "LUMIOSE_NORTH", "LUMIOSE_NORTH_EAST") for p in _tm[k]["people"]
               for o in (p if isinstance(p, list) else [p]) if isinstance(o, dict) and o.get("text") == "Gogoat Shuttle")
check(allstops == 10, f"ten Gogoat stops on the two boulevards ({allstops})")
south = {s[1] for o in gog for s in o["event"]["cab"]}
check(south <= {"LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST"}, f"a South Boulevard Gogoat only goes along South Boulevard ({south})")
nexts = sorted(len(o["event"]["cab"]) for k in ("LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST", "LUMIOSE_NORTH", "LUMIOSE_NORTH_EAST")
               for p in _tm[k]["people"] for o in (p if isinstance(p, list) else [p])
               if isinstance(o, dict) and o.get("text") == "Gogoat Shuttle")
check(nexts == [1, 1, 1, 1, 2, 2, 2, 2, 2, 2], f"G1, X's set route: each Gogoat goes to the next stop east or west, the ends one way ({nexts})")
flags.pop("kalos_power_plant_cleared", None)
st = town("LUMIOSE_CITY", (63, 75))
check(not talk(st, "Gogoat Shuttle") or "Gogoat Shuttle" not in heard(), "before the blackout is over, no Gogoat waits")
flags["kalos_power_plant_cleared"] = True
st = town("LUMIOSE_CITY", (63, 75))
story.money = 1000
ok = talk(st, "Gogoat Shuttle")
cur = until(("PickListState",), 200)
check(ok and type(cur).__name__ == "PickListState", f"a Gogoat asks where to ({type(cur).__name__}; {said[-1:]})")
if type(cur).__name__ == "PickListState":
    want = cur.choices[-1]
    cur.pick(want[1])
    settle(200)
    check(story.money == 800, f"the ride costs $200 ({story.money})")
    check(story.current_area_key in ("LUMIOSE_CITY", "LUMIOSE_SOUTH_WEST") and "Gogoat trotted" in heard(),
          f"the Gogoat carries you to {want[0]} ({story.current_area_key}; {said[-1:]})")

# ------------------------------------------------------------------------------------------------ 5) Route 5's rails
print("5) Route 5's grind rails")
story.inventory.pop("ROLLER_SKATES", None)
r5 = _tm["KALOS_ROUTE_5"]
rails = [s for s in r5["scenes"] if s.get("every") and isinstance(s.get("trigger"), dict) and "world:kalos_story:item:ROLLER_SKATES" in (s.get("condition") or [])]
check(len(rails) == 8, f"X's five rails: eight ways on (three ride both ways) ({len(rails)})")
st = walked("KALOS_ROUTE_5", (13, 12))
go(1, 0)
check(here() == (14, 12), f"without Roller Skates, the rail's end is just ground ({here()})")
story.inventory["ROLLER_SKATES"] = 1
st = walked("KALOS_ROUTE_5", (13, 12))
go(1, 0)
for _ in range(30):
    settle(30)
    if not getattr(g.current_state, "_scene_lock", False):
        break
check(here() == (29, 12), f"with Roller Skates, you grind along the notched rail to its far side ({here()})")
st = walked("KALOS_ROUTE_5", (37, 44))
go(1, 0)
for _ in range(40):
    settle(30)
    if not getattr(g.current_state, "_scene_lock", False):
        break
check(here() == (61, 44), f"the hill's long rail: a shortcut down to the Berry tree ({here()})")

# ------------------------------------------------------------------------------------------------ 6) Lost Hotel
print("6) The Lost Hotel's Punk Guy")
for f in ("xy_trick_backflip", "xy_trick_360"):
    flags.pop(f, None)
st = walked("LOST_HOTEL", (5, 13))
check(not walks(st, (5, 11)) and not walks(st, (6, 11)), "without the tricks, the Punk Guy's way north is shut")
flags["xy_trick_backflip"] = True
check(not walks(st, (5, 11)), "the backflip alone isn't enough")
flags["xy_trick_360"] = True
check(walks(st, (5, 11)) and walks(st, (6, 11)), "the backflip and the 360: he lets you by")
st.run.player = (5, 12)
go(0, -1, 3)
check(here()[1] <= 10, f"north to the boss's hall ({here()})")

# ------------------------------------------------------------------------------------------------ 7) the factory
print("7) The Poke Ball Factory's belts")
flags.pop("xy_factory_belts", None)
fl = _dg.with_rooms(_tm["POKEBALL_FACTORY"])["room_floors"]["floor"]
st = walked("POKEBALL_FACTORY", (15, 21), floor=fl)
check(st.run.index == fl, f"on the factory floor ({st.run.index})")
go(0, -1)
settle(60)
check(here() == (10, 16), f"the first belt carries you north and west ({here()})")
st = g.current_state
st.run.player = (14, 3)
go(-1, 0)
check(here() == (14, 3), f"the second belt runs east: no going west over the stairwell ({here()})")
st.run.player = (8, 3)
go(1, 0)
check(here() == (14, 3), f"from the northwest walkway, the belt carries you east to 14,3 ({here()})")
st.run.player = (9, 16)
go(0, -1)
settle(60)
check(here() == (9, 11), f"G1, X's third belt: up the west passage from 9,15 to 9,11 ({here()})")
ev = (_tm["POKEBALL_FACTORY"]["rooms"]["floor"].get("sign_events") or {}).get("4,22")
check(ev and (ev.get("event") or {}).get("toggle") == "xy_factory_belts", "the computer at 4,22 is the belts' switch")
st = g.current_state
st.run.player, st.facing = (4, 23), (0, -1)
said.clear()
st._read_sign()
settle(80)
check(flags.get("xy_factory_belts") and "other way" in heard(), f"pressing it turns the belts round ({said[-1:]})")
st = g.current_state
st.run.player = (9, 16)
go(1, 0)
settle(60)
check(here() == (15, 20), f"turned round, the first belt carries you back to the hall ({here()})")
st = g.current_state
st.run.player = (15, 3)
go(-1, 0)
check(here() == (9, 3), f"turned round, the second belt carries you west ({here()})")
st = walked("POKEBALL_FACTORY", (15, 21), floor=fl)
check(not flags.get("xy_factory_belts"), "back on the floor, the belts run their own way again")

print(f"##### {len(fails)} failures")
