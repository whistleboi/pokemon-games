# Free movement (12-07, Jordan: "add free movement to kalos"; routes turn smoothly, every region later - src/world/free_move.py).
# Holds the arrows down (state._fm_way) in a Kalos town, a room and on a route, and checks you walk off the grid: in between
# tiles, at an even speed, over plain ground through the walker's own steps, up to walls and no further, a turn on a route
# swinging the camera; and that another region (Kanto) still steps tile by tile. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_free
import math
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.world import free_move, third_cam

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"; story.badges["KALOS"] = ["BUG"]
flags.update({"xy_woke": True, "xy_mom_morning": True, "xy_met_neighbors": True, "received_starter_kalos": True,
              "xy_pokedex_given": True, "xy_aquacorde_done": True, "xy_route2_lesson": True, "xy_forest_done": True,
              "kalos_version": "X"})
story.repel_routes = 9999   # (no wild meetings mid-walk)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_free_{name}.png")


def held(st, way, frames):
    """Hold a way on screen down for frames frames (no dialogue clicked through: a box up means stop)."""
    st._fm_way = way
    for _ in range(frames):
        g.current_state.update()
    st._fm_way = None
    for _ in range(12):
        g.current_state.update()


def spot(st):
    return st._live_feet() if hasattr(st, "_live_feet") else st._dl_feet()


def tile(st):
    return tuple(st._fm_here())


print("1) a town (Santalune City): the camera north, the arrows by the screen")
st = town("SANTALUNE_CITY", (30, 24))
check(type(st).__name__ == "WalkTownState" and free_move.on(st), "Santalune City: walked freely (KALOS in FREE_REGIONS, live 3D)")
check(st._fm_fixed(), "a town keeps the camera north (third_cam.fixed)")
x0, y0 = spot(st); t0 = tile(st)
held(st, (1, 0), 2)
x1, y1 = spot(st)
check(tile(st) == t0 and 0.25 < x1 - x0 < 0.45 and abs(y1 - y0) < 1e-6, f"2 frames right: off the grid, inside the tile ({x1 - x0:.2f} tiles), no step taken yet")
shot("town_mid_tile")
check(free_move.offset(st)[0] > 0.25, "the offset kept on the tile you stand on")
x0, y0 = spot(st)
held(st, (1, 0), 30)
x1, y1 = spot(st)
check(tile(st)[0] > t0[0], f"held on: walked over into the next tiles through the walker's own step ({t0} -> {tile(st)})")
check(st.steps > 0, "each tile crossed counted as a step (encounters, triggers: _step_tile)")
st = town("SANTALUNE_CITY", (30, 24))
x0, y0 = spot(st)
held(st, (1, 1), 6)
x1, y1 = spot(st)
d = math.hypot(x1 - x0, y1 - y0)
st2 = town("SANTALUNE_CITY", (30, 24))
xa, ya = spot(st2)
held(st2, (0, 1), 6)
xb, yb = spot(st2)
d2 = math.hypot(xb - xa, yb - ya)
check(abs(d - d2) < 0.12 and x1 > x0 and y1 > y0, f"a diagonal walks no faster than straight ({d:.2f} vs {d2:.2f} tiles)")

print("2) up to a wall and no further")
found = None
for yy in range(st.h):
    for xx in range(st.w - 1):
        if st._open((xx, yy)) and not st._open((xx + 1, yy)) and (xx, yy) not in st.exits and (xx, yy) not in st.doors \
                and st._open((xx - 1, yy)) and (xx + 1, yy) not in st._people() and (xx + 1, yy) not in st.signs \
                and (xx + 1, yy) not in st.doors:
            found = (xx, yy)
            break
    if found:
        break
check(found is not None, f"a tile with a wall east of it: {found}")
if found:
    st = town("SANTALUNE_CITY", found)
    held(st, (1, 0), 40)
    ox = free_move.offset(st)[0]
    check(tile(st) == found and abs(ox - free_move.REACH) < 1e-6, f"walked up to the wall: stopped close ({ox:.2f} of a tile), still on {found}")

print("3) a room (Santalune's school): by the screen too")
st = town("SANTALUNE_CITY", (5, 12), room="school")
check(free_move.on(st) and st._fm_fixed(), "inside: free, the camera north")
x0, y0 = spot(st)
held(st, (0, -1), 3)
x1, y1 = spot(st)
check(y1 < y0 and abs(x1 - x0) < 1e-6, f"up walks north ({y1 - y0:.2f})")

print("4) a route (Route 3): smooth turning, the camera behind you")
st = walked("KALOS_ROUTE_3", (24, 33))
check(type(st).__name__ == "DungeonState" and free_move.on(st), "Route 3: walked freely")
check(not st._fm_fixed(), "a route: the camera behind you")
for _ in range(40):   # (Route 3's scene as you arrive, played out first)
    if not getattr(st, "_scene_lock", False):
        break
    settle(30)
st._fm_way = (0, -1); st.update(); st._fm_way = None
st._fm_way = (0, -1); st.update(); st._fm_way = None
h0 = st._fh
check(h0 is not None, f"a heading kept ({h0})")
held(st, (-1, 0), 10)
h1 = st._fh
turned = (h1 - h0 + 540) % 360 - 180
check(abs(turned - 10 * free_move.TURN_RATE) < 1e-6, f"left held 10 frames: turned {turned:.1f} degrees, a little at a time")
yaws = []
for _ in range(30):
    st.draw(); yaws.append(getattr(st, "_tp_yaw", None))
check(yaws[-1] is not None and abs((yaws[-1] - h1 + 540) % 360 - 180) < 2, f"the camera swung round behind you ({yaws[-1]:.1f} vs {h1:.1f})")
st._fh = third_cam.goal((0, -1))
x0, y0 = spot(st); t0 = tile(st)
held(st, (0, -1), 3)
x1, y1 = spot(st)
check(y1 < y0, f"up walks on the way you head ({y1 - y0:.2f})")
held(st, (0, 1), 3)
x2, y2 = spot(st)
check(y2 > y1, "down backs up")
st._fh = third_cam.goal((0, -1)) + 30.0
x0, y0 = spot(st)
held(st, (0, -1), 3)
x1, y1 = spot(st)
shot("route_turned")
check(x1 < x0 - 0.05 and y1 < y0 - 0.05, f"heading 30 degrees left of north: off at that angle ({x1 - x0:.2f}, {y1 - y0:.2f})")

print("5) other regions still step tile by tile")
_reg = story.get_current_region
story.get_current_region = lambda: "KANTO"
check(not free_move.on(st), "Kanto: not free (FREE_REGIONS)")
story.get_current_region = _reg

print(f"##### {len(fails)} failures")
