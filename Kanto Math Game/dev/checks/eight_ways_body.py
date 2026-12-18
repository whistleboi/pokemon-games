# The 8 ways on the 3D maps (12-06, Jordan: "an 8-directional move path ... pressing left+up would move diagonally forward
# to the left. right+up would move diagonally forward to the right"; picked: diagonals now, free movement later).
# src/world/third_cam.py key_way / screen_way / side_step; walk_town._diag_ok, dungeon._diag_ok.
#   bash dev/checks/run.sh eight_ways
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
from src.world import third_cam as _tc
from src.states.overworld import CityState as _CS, PlayState as _PS
from src.dungeon import live3d as _l3

print("1) the arrows, by where you face")
check(_tc.key_way((0, -1), (-1, -1)) == (-1, -1) and _tc.key_way((0, -1), (1, -1)) == (1, -1),
      "facing north: up + left is north-west, up + right north-east")
check(_tc.key_way((1, 0), (-1, -1)) == (1, -1) and _tc.key_way((1, 0), (1, -1)) == (1, 1),
      "facing east: up + left is north-east (forward-left), up + right south-east (forward-right)")
check(_tc.key_way((0, 1), (-1, 1)) == (1, -1), "facing south: down + left is back to your left - north-east")
check(_tc.key_way((0, -1), (0, -1)) == (0, -1) and _tc.key_way((1, 0), (-1, 0)) == (0, -1), "one arrow as before")

g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
if not _l3.available(g):
    print("   (no OpenGL 3.3 here: the rest skipped)")
else:
    story.story_flags.update({"kalos_version": "X", "unova_version": "BLACK_2"})

    def _settle(st, n=40):
        for _ in range(n):
            if getattr(st, "npc_active", False):
                st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            box = getattr(st, "dialogue_box", None)
            if box is not None and getattr(box, "visible", False) and hasattr(box, "advance"):
                box.advance()
            st.update(); st.draw()

    def _spot(t, ok, opened):
        """A tile where a step up-left and up-right (facing north) can both be walked."""
        for y in range(2, 200):
            for x in range(2, 200):
                if not opened((x, y)):
                    continue
                t_set(t, (x, y))
                if ok(-1, -1) and ok(1, -1):
                    return (x, y)
        return None

    # (12-16: Kalos's camera is free now, free_cam's checks. These are the rules of the live 3D regions it isn't free in -
    #  Johto, Sinnoh, Unova -, tried on Kalos's maps with the switch off for it)
    _tc.SWING_REGIONS = _tc.SWING_REGIONS - {"KALOS"}
    _tc.WALK_REGIONS = _tc.WALK_REGIONS - {"KALOS"}           # (12-17: and off the game-camera list and the off-grid one too -
    _tc.GAME_CAM_REGIONS = _tc.GAME_CAM_REGIONS - {"KALOS"}   #  Johto, Sinnoh, Unova now have their game's own camera: game_cameras)
    print("2) in a town (Santalune)")
    story.enter_region("KALOS")
    story.current_area_key = "SANTALUNE_CITY"; story.story_flags["visited_SANTALUNE_CITY"] = True
    g.walk_town_room = None; g.walk_town_pos = None
    g.change_state(_CS(g)); t = g.current_state
    _settle(t)

    def t_set(t, p):
        t.player = t.anim_from = t.partner = t.partner_from = p
    at = _spot(t, t._diag_ok, lambda q: 0 <= q[0] < t.w and 0 <= q[1] < t.h and t._open(q))
    check(at is not None, f"an open spot to try it ({at})")
    if at:
        t_set(t, at); t.facing = (0, -1); t.anim = 0; t._tp_hold = None
        t.step(-1, -1, by_key=True)
        check(tuple(t.player) == (at[0] - 1, at[1] - 1) and _tc.face8(t) == (-1, -1),
              f"up + left: one step north-west, turned to face it ({at} -> {tuple(t.player)}, {_tc.face8(t)})")
        check(tuple(t.facing) == (-1, 0) and t._live_me_face() == (-1, 0) and t._facing_tile() == (at[0] - 2, at[1] - 2),
              f"...drawn side on, the tile ahead the diagonal one ({tuple(t.facing)}, {t._live_me_face()}, {t._facing_tile()})")
        # (a wall's corner in the way: find a spot whose up-left is blocked but up is open)
        blocked = None
        for y in range(1, t.h - 1):
            for x in range(1, t.w - 1):
                if t._open((x, y)) and t._open((x, y - 1)) and not t._open((x - 1, y)):
                    blocked = (x, y); break
            if blocked:
                break
        if blocked:
            t_set(t, blocked); t.facing = (0, -1); t.anim = 0; t._tp_hold = None
            t.step(-1, -1, by_key=True)
            check(tuple(t.player) == (blocked[0], blocked[1] - 1),
                  f"a wall beside the way: no cutting its corner - the straight step ahead instead ({blocked} -> {tuple(t.player)})")

        # (12-06, Jordan: "For indoors, interiors, and for towns ... Keep it north south oriented")
        t_set(t, at); t.facing = (1, 0); t.anim = 0; t._tp_hold = None; t._tp_yaw = None
        c = t._live_cam()
        check(c["eye"][2] > c["target"][2] + 2 and abs(c["eye"][0] - c["target"][0]) < 0.5,
              f"in a town facing east, the camera stays south of you looking north (eye {tuple(round(v, 1) for v in c['eye'])})")
        t.step(0, -1, by_key=True)
        check(tuple(t.player) == (at[0], at[1] - 1), f"...and up walks north, up the screen ({at} -> {tuple(t.player)})")

    print("3) on a route (Kalos's Route 2)")
    story.current_area_key = "KALOS_ROUTE_2"; story.story_flags["visited_KALOS_ROUTE_2"] = True
    g.walk_town_pos = g.walk_town_room = None
    g.change_state(_PS(g)); d = g.current_state
    _settle(d)
    if type(d).__name__ == "DungeonState" and d._dl_live():
        d.run.floor.movers = [m for m in d.run.floor.movers if m.kind != "wild"]
        f = d.run.floor

        def t_set(s, p):
            s.run.player = s.anim_from = s.partner = s.partner_from = p
        at = _spot(d, d._diag_ok, lambda q: 0 <= q[0] < f.w and 0 <= q[1] < f.h and f.walkable(*q))
        check(at is not None, f"an open spot to try it ({at})")
        if at:
            t_set(d, at); d.facing = (0, -1); d.anim = 0
            d.step(*d._grav_way((1, -1)))
            check(tuple(d.run.player) == (at[0] + 1, at[1] - 1) and _tc.face8(d) == (1, -1),
                  f"up + right: one step forward-right, turned to face it ({at} -> {tuple(d.run.player)}, {_tc.face8(d)})")
            d._tp_yaw = None
            c = d._dl_cam()
            check(c["eye"][0] < c["target"][0] - 1 and c["eye"][2] > c["target"][2] + 1,
                  f"...the camera swung behind the diagonal, to the south-west (eye {tuple(round(v, 1) for v in c['eye'])})")
            check(_tc.key_way(_tc.face8(d), (0, -1)) == (1, -1), "...and up walks on along it")
            d.facing = (1, 0); d._tp_yaw = None
            c = d._dl_cam()
            check(c["eye"][0] < c["target"][0] - 2, f"on a route facing east, the camera behind you, to the west (eye {tuple(round(v, 1) for v in c['eye'])})")
    else:
        check(False, f"Route 2 walked live ({type(d).__name__})")
print(f"##### {fails} failures")
