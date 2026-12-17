# Free movement (12-07, Jordan: "add free movement to kalos" - src/world/free_move.py; 12-16 "Yes kalos free camera": the camera
# is yours on routes too, as in the other open regions - the smooth turning gone; the angles themselves are free_cam's).
# Holds the arrows down (state._fm_way) in a Kalos town, a room and on a route, and checks you walk off the grid: in between
# tiles, at an even speed, over plain ground through the walker's own steps, up to walls and no further, a route
# the same with the camera left alone; and that another region (Kanto) still steps tile by tile. Glue after harness_head.py:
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
check(type(st).__name__ == "WalkTownState" and free_move.on(st), "Santalune City: walked freely (third_cam.SWING_REGIONS, live 3D)")
check(third_cam.free(st) and st._cam_swing == 0, "a town starts with the camera north, yours to turn")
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
check(free_move.on(st) and st._cam_swing == 0, "inside: free, the camera north")
x0, y0 = spot(st)
held(st, (0, -1), 3)
x1, y1 = spot(st)
check(y1 < y0 and abs(x1 - x0) < 1e-6, f"up walks north ({y1 - y0:.2f})")

print("4) a route (Route 3): by the screen, the camera left alone")
st = walked("KALOS_ROUTE_3", (24, 33))
check(type(st).__name__ == "DungeonState" and free_move.on(st) and third_cam.free(st), "Route 3: walked freely, the camera yours")
for _ in range(40):   # (Route 3's scene as you arrive, played out first)
    if not getattr(st, "_scene_lock", False):
        break
    settle(30)
st._cam_swing = 0.0; st._cam_swing_shown = None; st.draw()
x0, y0 = spot(st)
held(st, (-1, 0), 4); st.draw()
x1, y1 = spot(st)
check(x1 < x0 - 0.5 and abs(y1 - y0) < 1e-6, f"left walks left, at once ({x1 - x0:.2f}, {y1 - y0:.2f})")
check(abs(third_cam.view_yaw(st)) < 0.1 and third_cam.face8(st) == (-1, 0), f"you face that way; the camera stays north ({third_cam.view_yaw(st):.1f})")
held(st, (0, 1), 3)
x2, y2 = spot(st)
check(y2 > y1 + 0.4 and third_cam.face8(st) == (0, 1), f"down turns you round and walks, as fast ({y2 - y1:.2f})")
st._cam_swing = 30.0; st._cam_swing_shown = None; st.draw()
x0, y0 = spot(st)
held(st, (0, -1), 3)
x1, y1 = spot(st)
shot("route_turned")
check(x1 < x0 - 0.05 and y1 < y0 - 0.05, f"the camera 30 degrees left of north: up goes off at that angle ({x1 - x0:.2f}, {y1 - y0:.2f})")

print("5) other regions still step tile by tile")
_reg = story.get_current_region
story.get_current_region = lambda: "KANTO"
check(not free_move.on(st), "Kanto: not free (SWING_REGIONS)")
story.get_current_region = _reg

print(f"##### {len(fails)} failures")
