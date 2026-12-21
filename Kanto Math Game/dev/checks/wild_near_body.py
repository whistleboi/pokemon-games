# Wild Pokemon kept about you on the big open maps (12-20, Jordan: "at least 2x the wild pokemon"; src/world/wild_near.py),
# and Hisui's spawners doubled (src/world/hisui_spawns.py).
#   bash dev/checks/run.sh wild_near
import json
import time
import pygame
fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
from src.dungeon import core
from src.states.overworld import PlayState
from src.world import hisui_spawns, wild_near as wn
g.live3d_headless = g.dungeon_routes = g.walk_towns = True
story = g.story_manager
flags = story.story_flags
flags.update(paldea_version="SCARLET", received_starter_paldea=True, pd_ceremony=True)


def at(area):
    story.current_area_key = area
    g.walk_town_pos = g.arrive_floor = None
    g.change_state(PlayState(g))
    return g.current_state


def wild(s, r=wn.ACTIVE + 2):
    px, py = s.run.player
    return [m for m in s.run.floor.movers if m.kind == "wild" and max(abs(m.x - px), abs(m.y - py)) <= r]


print("1) about you as you arrive", flush=True)
for area in ("PALDEA_EAST_ONE", "PALDEA_AREA_TWO", "PALDEA_GLASEADO", "KITAKAMI_TIMELESS_WOODS", "SAVANNA_BIOME", "WILD_AREA_NORTH"):
    s = at(area)
    was = len([m for m in s.run.floor.movers if m.kind == "wild"])
    t = time.perf_counter()
    s.update()
    ms = (time.perf_counter() - t) * 1000
    n = len(wild(s))
    check(wn.on(s) and n >= wn.want(s) - 2 and n >= wn.LEAST, f"{area}: {was} on the whole map before, {n} about you now ({wn.want(s)} wanted; first frame {ms:.0f} ms)")
    px, py = s.run.player
    check(all(abs(m.x - px) + abs(m.y - py) >= wn.ARRIVE for m in wild(s)) and all(s.run.floor.walkable(m.x, m.y) for m in wild(s)), "none on top of you, all on open ground")

print("2) as you travel", flush=True)
s = at("PALDEA_EAST_ONE")
s.update()
f, run = s.run.floor, s.run
x, y = run.player
far = next((a, b) for b in range(60, f.h - 60) for a in range(60, f.w - 60) if abs(a - x) + abs(b - y) > 200
           and sum(f.walkable(a + i, b + j) for i in range(-20, 21, 4) for j in range(-20, 21, 4)) > 110)
run.player = far
now, times = time.time() + 5, []
for i in range(60):
    run.player = (far[0] + (i % 8), far[1])
    now += wn.EVERY + 0.01
    t = time.perf_counter()
    wn.tick(s, now)
    times.append((time.perf_counter() - t) * 1000)
n = len(wild(s))
check(n >= wn.want(s) - 2, f"two hundred tiles on: {n} about you ({wn.want(s)} wanted)")
check(len([m for m in f.movers if m.kind == "wild"]) <= wn.MOST + 6, "and those left behind gone")
check(sorted(times)[-2] < 40, f"one a look: {max(times):.1f} ms at most, {sum(times) / len(times):.1f} on average")
s.draw()
s.banner = s.toast_timer = 0
s.sign = None
s.draw()
pygame.image.save(pygame.display.get_surface(), f"{S}/wild_near.png")
f.movers[:] = [m for m in f.movers if m.kind != "wild"]
run.player = f.__dict__["_wn"]["at"]
f.__dict__["_wn"]["fill"] = 0
f.__dict__["_wn"]["slow"] = now + wn.SLOW
for i in range(10):
    now += wn.EVERY + 0.01
    wn.tick(s, now)
check(not wild(s), "standing in a place you've cleared: nobody new for a while")
now += wn.SLOW
wn.tick(s, now)
check(len(wild(s)) == 1, "then one")
t = time.perf_counter()
wn.tick(s, now + 1)
run.others_act()
check(time.perf_counter() - t < 0.05, "a step's moves stay quick")

print("3) elsewhere as it was", flush=True)
ref = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
s = at("KALOS_ROUTE_2" if "KALOS_ROUTE_2" in ref else "ROUTE_1")
s.update()
check(not wn.on(s) and len([m for m in s.run.floor.movers if m.kind == "wild"]) <= 6, "a small route keeps its few")

print("4) Hisui", flush=True)
s = at("HORSESHOE_PLAINS")
hisui_spawns.tick(s, now=1e9)
st = getattr(s.run.floor, "_hi_spawns", None)
sp = hisui_spawns.of("HORSESHOE_PLAINS")
check(not wn.on(s), "the game's own spawners there")
check(st and st["want"] and all(w >= (1 if all(q[4] for q in sp[i]["slots"]) else 2) * sp[i]["n"][0] for i, w in st["want"].items()), f"each near one with twice its number ({st and st['want']})")
print(f"##### {len(fails)} failures")
