# Kalos in live 3D (11-29, the pilot): every walked Kalos map and room opens in the live view from Pokemon X's own
# scene (assets/3d/kalos, kanto_handoff/kalos_map_tools/xexport3d.py) - which needs the scene's ground under every open
# tile (live3d.Scene.covers) - in the walker the game really uses (towns and rooms: the town walker; routes: the route
# walker's RouteLive), with X's shading and Jordan's camera, under 40 ms a frame. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_live3d
import json
import time
from src.states.overworld import CityState, PlayState

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
story.starting_region = "KALOS"; story.badges["KALOS"] = []
story.story_flags.update({"xy_labs_hello": True, "xy_labs_lysandre": True, "xy_labs_key_told": True, "xy_hq_lobby": True, "xy_hq_lysandre": True, "xy_hq_shauna": True, "xy_hq_lure": True, "kalos_version": "X", "xy_woke": True, "xy_mom_morning": True, "xy_met_neighbors": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
from src.dungeon import live3d as _l3
check(_l3.available(g), "the live view can draw here (OpenGL)")

KALOS = [k for k, m in _tm.items() if "xy_ground/" in json.dumps((m.get("roofs") or {}).get("_picture") or {})]
check(set(KALOS) >= {"VANIVILLE_TOWN", "KALOS_ROUTE_1", "AQUACORDE_TOWN", "KALOS_ROUTE_2"}, f"the walked Kalos maps ({sorted(KALOS)})")


def _start(m):
    for y, row in enumerate(m["art"]):
        for x, ch in enumerate(row):
            if ch == ".":
                return x, y
    return 1, 1


def _timed(st):
    """ms a frame: 3 frames to warm up (the first frames build the scene's caches), then the better of two runs of 10
    (Checks 12-01, Systems: Route 6 read 266.8 ms once, 5.8 ms over 20 frames alone; a place that stays slow still fails)."""
    for _ in range(3):
        st.draw()
    best = None
    for _ in range(2):
        t0 = time.perf_counter()
        for _ in range(10):
            st.draw()
        ms = (time.perf_counter() - t0) * 100
        best = ms if best is None else min(best, ms)
    return best


for key in sorted(KALOS):
    m = _tm[key]
    if m.get("rooms") is not None or "trainer_spots" not in m and key.endswith("_TOWN"):
        st = town(key, _start(m))
        live = st._live() if hasattr(st, "_live") else None
        # (12-17, Jordan: "use the real game cameras" - Pokemon X's own, read from its file: assets/data/game_cameras.json,
        #  game_cameras checks its areas; the boulevards' ring camera and the 11-29 pick are gone)
        want = [round(float(v), 3) for v in __import__("src.dungeon.live3d", fromlist=["game_cams"]).game_cams()["kalos"]["cam"][:3]]
        check(live is not None and [round(float(v), 3) for v in live[0].cam[:3]] == want,
              f"{key}: live from X's own scene, X's own camera ({[round(float(v), 2) for v in live[0].cam[:3]] if live else None})")
        ms = _timed(st)
        check(ms < 40, f"{key}: {ms:.1f} ms a frame")
        for rname, rm in (m.get("rooms") or {}).items():
            st = town(key, _start(rm), room=rname)
            live = st._live() if hasattr(st, "_live") else None
            check(live is not None, f"{key} / {rname}: live from X's own scene (ground under every open tile)")
    else:
        st = walked(key, _start(m))
        live = st._dl_live() if hasattr(st, "_dl_live") else None
        check(type(st).__name__ in ("DungeonState", "HyperspaceState") and live is not None, f"{key}: walked on the route maps, live from X's own scene")   # (12-01: the rifts are Lumiose maps too)
        ms = _timed(st)
        check(ms < 40, f"{key}: {ms:.1f} ms a frame")

print(f"##### {len(fails)} failures")
