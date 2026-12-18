# The real game cameras in Johto, Sinnoh, Unova, Kalos and Alola (12-17, Jordan: "could we use the real game cameras for
# Johto, sinnoh, unova, kalos, alola? the only modification is scroll wheel distance and angle control. don't do auto moving
# with the camera. instead do the semi-transparent view that the player can be seen from." and "have unova, sinnoh, routes
# copy the town's camera. ditch that over the shoulder deal."). third_cam.GAME_CAM_REGIONS, live3d.game_view. In a town and
# on a route in each: the scene's own pitch, distance and field of view, looking north; walked about, the camera never turns
# or moves round you by itself; the wheel draws it back and a drag tips it, both kept from place to place; you show through
# what's in the way (YOU_ALPHA). Hisui, Galar and Paldea keep their free camera; Kalos and Alola still walk off the grid.
#   bash dev/checks/run.sh game_cameras
import math
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
from src.states.overworld import CityState, PlayState
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
from src.dungeon import live3d
from src.world import third_cam, free_move
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def cam_of(st):
    if hasattr(st, "run"):
        live = st._dl_live()
        return (live[0] if live else None), (st._dl_cam() if live else None)
    live = st._live() if hasattr(st, "_live") else None
    return (live[0] if live else None), (st._live_cam() if live else None)


def shape(c):
    """(pitch, distance, yaw) of a camera, from its eye and target."""
    ex, ey, ez = c["eye"]; tx, ty, tz = c["target"]
    dx, dy, dz = ex - tx, ey - ty, ez - tz
    flat = math.hypot(dx, dz)
    return math.degrees(math.atan2(dy, flat)), math.sqrt(dx * dx + dy * dy + dz * dz), math.degrees(math.atan2(-dx, dz)) % 360


def frames(st, n=20):
    for _ in range(n):
        st.update(); st.draw()


def walk_some(st):
    """A few steps, turning: right, down, left, up."""
    for d in ((1, 0), (1, 0), (0, 1), (0, 1), (-1, 0), (0, -1)):
        if hasattr(st, "run"):
            st.step(*d)
        else:
            st.handle_events([pygame.event.Event(pygame.KEYDOWN, key={(1, 0): pygame.K_RIGHT, (-1, 0): pygame.K_LEFT, (0, 1): pygame.K_DOWN, (0, -1): pygame.K_UP}[d], mod=0, unicode="")])
            frames(st, 3)
            st.handle_events([pygame.event.Event(pygame.KEYUP, key={(1, 0): pygame.K_RIGHT, (-1, 0): pygame.K_LEFT, (0, 1): pygame.K_DOWN, (0, -1): pygame.K_UP}[d], mod=0, unicode="")])
        frames(st, 14)


PLACES = [("KALOS", "SANTALUNE_CITY", "town", None), ("KALOS", "KALOS_ROUTE_11", "route", (1, 11)),
          ("ALOLA", "HAUOLI_CITY", "town", None), ("ALOLA", "ALOLA_ROUTE_1", "route", None),
          ("UNOVA", "ASPERTIA_CITY", "town", None), ("UNOVA", "UNOVA_ROUTE_19", "route", None),
          ("SINNOH", "JUBILIFE_CITY", "town", None), ("SINNOH", "SINNOH_ROUTE_202", "route", None),
          ("JOHTO", "CHERRYGROVE_CITY", "town", None), ("JOHTO", "JOHTO_ROUTE_30", "route", (8, 40))]


def open_place(region, area, kind, at):
    story.current_region = region
    g.__dict__.pop("_cam_mem", None); g.__dict__["_cam_far"] = 1.0
    if kind == "town":
        story.current_area_key = area; g.walk_town_pos = g.walk_town_room = None; said.clear()
        g.change_state(CityState(g)); settle(30)
        if type(g.current_state).__name__ == "VersionState":   # (X or Y, Sun or Moon, Black 2 or White 2: the first)
            g.current_state.choose(next(iter(g.current_state.versions)))
            settle(200)
        return g.current_state
    return walked(area, at or (0, 0))


for region, area, kind, at in PLACES:
    print("--", region, area)
    st = open_place(region, area, kind, at)
    frames(st)
    sc, c = cam_of(st)
    if sc is None or c is None or getattr(sc, "cam", None) is None:
        check(False, f"{region} {area}: in live 3D with its game camera ({type(st).__name__})")
        continue
    want = [float(v) for v in sc.cam]
    p, d, y = shape(c)
    check(third_cam.game_cam(g), f"{region}: the game's own camera here")
    check(abs(p - want[0]) < 0.6 and abs(d - want[1]) < 0.05 * want[1] + 0.05 and abs(c["fov"] - want[2]) < 0.01,
          f"{area}: the scene's own camera - pitch {p:.1f} (game {want[0]:.1f}), distance {d:.1f} ({want[1]:.1f}), fov {c['fov']:.1f} ({want[2]:.1f})")
    check(min(y, 360 - y) < 0.5, f"{area}: looking north as the game does (yaw {y:.1f})")
    walk_some(st)
    sc, c2 = cam_of(st)
    p2, d2, y2 = shape(c2)
    check(abs(p2 - p) < 0.3 and abs(d2 - d) < 0.05 and min(abs(y2 - y), 360 - abs(y2 - y)) < 0.3,
          f"{area}: walked about, turning - the camera never turned, tipped or moved in by itself ({p2:.1f}, {d2:.1f}, {y2:.1f})")
    third_cam.wheel(st, -3)   # (the wheel: three notches back)
    st._cam_tilt = 8.0         # (dragged: tipped 8 degrees)
    frames(st, 40)
    sc, c3 = cam_of(st)
    p3, d3, _y3 = shape(c3)
    check(d3 > d * 1.3 and abs(p3 - (p + 8)) < 0.6, f"{area}: the wheel draws it back ({d:.1f} -> {d3:.1f}), a drag tips it ({p:.1f} -> {p3:.1f})")
    walk_some(st)
    sc, c4 = cam_of(st)
    p4, d4, _y4 = shape(c4)
    check(abs(d4 - d3) < 0.05 and abs(p4 - p3) < 0.3, f"{area}: and it stays where you put it ({d4:.1f}, {p4:.1f})")
    walks = free_move.on(st) if hasattr(free_move, "on") else None
    check(bool(walks) == (region in ("KALOS", "ALOLA")),
          f"{region}: {'off the grid, as before' if region in ('KALOS', 'ALOLA') else 'on the grid, as the game'} (free_move {walks})")

for region in ("HISUI", "GALAR", "PALDEA"):
    import types
    _g = types.SimpleNamespace(story_manager=types.SimpleNamespace(get_current_region=lambda r=region: r))
    _s = types.SimpleNamespace(game=_g)
    check(not third_cam.game_cam(_g) and third_cam.can_swing(_g) and third_cam.free_walk(_s), f"{region}: keeps its free camera and off-grid walking")
check(0 < live3d.YOU_ALPHA < 255 if isinstance(getattr(live3d, "YOU_ALPHA", None), int) else 0 < getattr(live3d, "YOU_ALPHA", 0) < 1,
      "you show through what's in the way, faint (YOU_ALPHA)")
print("##### %d failures" % len(fails))
