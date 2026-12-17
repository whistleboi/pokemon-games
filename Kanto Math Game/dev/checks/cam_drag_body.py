# The middle-mouse camera (12-10, Jordan: "could you allow for middle mouse button to freely pivot the camera? the camera
# swapping is janky and feels too much like N64 era"): src/world/third_cam.mouse - held and dragged, left / right turns the
# camera round you any amount, up / down tips it; only where the camera turns at all (Hisui, Paldea).
#   bash dev/checks/run.sh cam_drag
from src.states.overworld import CityState
from src.world import third_cam as TC

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True; g.live3d = True
story.story_flags["paldea_version"] = "SCARLET"; story.story_flags["galar_version"] = "SHIELD"


def settle(n=20):
    for _ in range(n):
        g.current_state.update(); g.current_state.draw()


def town(region, key):
    story.starting_region = region; story.current_region = region
    story.current_area_key = key; story.story_flags["visited_" + key] = True
    g.walk_town_pos = None; g.walk_town_room = None
    g.change_state(CityState(g)); settle()
    st = g.current_state
    print(f"   ({key}: {type(st).__name__} mode={getattr(st, 'mode', None)} npc={getattr(st, 'npc_active', None)} busy={st._busy() if hasattr(st, '_busy') else None})")
    return st


def ev(kind, **kw):
    return pygame.event.Event(kind, **kw)


def drag(st, dx, dy):
    st.handle_events([ev(pygame.MOUSEBUTTONDOWN, button=2, pos=(600, 400))])
    st.handle_events([ev(pygame.MOUSEMOTION, rel=(dx, dy), pos=(600 + dx, 400 + dy), buttons=(0, 1, 0))])
    settle(2)
    st.handle_events([ev(pygame.MOUSEBUTTONUP, button=2, pos=(600 + dx, 400 + dy))])


# --- the pieces ---
class _S:
    pass


s = _S(); s._cam_swing = 37.0
TC.swing(s); check(s._cam_swing == 0, f"CAMERA from a dragged 37: the next quarter clockwise, north ({s._cam_swing})")
TC.swing(s); check(s._cam_swing == 270, f"  - then east ({s._cam_swing})")
s._cam_swing = 100.0
check(TC.quarter(s) == 90 and TC.swing_name(s) == "W", f"a dragged 100: named by its nearest quarter, W ({TC.swing_name(s)})")

# --- Paldea: turns ---
st = town("PALDEA", "MOSSUI_TOWN")
if not st._live():
    print("   (no live 3D here - moderngl / OpenGL 3.3 missing: the 3D checks skipped)")
else:
    check(TC.can_swing(g), "Paldea: the camera can turn")
    y0 = st._live_yaw; c0 = st._live_cam(); p0 = c0["eye"][1] - c0["target"][1]
    st.draw(); before = g.screen.copy()
    drag(st, 100, 0)
    check(abs(((st._cam_swing - (-35.0)) + 540) % 360 - 180) < 0.01, f"a 100-pixel drag right turns the camera 35 degrees ({st._cam_swing})")
    st._live_cam()
    check(abs(((st._live_yaw - y0 + 35) + 540) % 360 - 180) < 1.0, f"  - at once, no easing behind the mouse ({y0} -> {st._live_yaw})")
    check(not getattr(st, "_cam_drag", False), "  - let go: the drag over")
    st.draw(); after = g.screen.copy()
    pygame.image.save(before, f"{S}/cam_drag_before.png"); pygame.image.save(after, f"{S}/cam_drag_turned.png")
    check(pygame.surfarray.array3d(before).tolist() != pygame.surfarray.array3d(after).tolist(), "  - the picture turned")
    drag(st, 0, 80)
    check(abs(st._cam_tilt - 20.0) < 0.01, f"an 80-pixel drag down tips it 20 degrees higher ({st._cam_tilt})")
    settle(40)
    c1 = st._live_cam()
    import math
    def pitch(c):
        (ex, ey, ez), (tx, ty, tz) = c["eye"], c["target"]
        return math.degrees(math.atan2(ey - ty, math.hypot(ex - tx, ez - tz)))
    check(pitch(c1) > pitch(c0) + 8, f"  - the camera higher, looking down more ({pitch(c0):.1f} -> {pitch(c1):.1f})")
    st.draw(); pygame.image.save(g.screen, f"{S}/cam_drag_tipped.png")
    drag(st, 0, 5000)
    check(st._cam_tilt == TC.TILT_RANGE[1], f"  - never past its limit ({st._cam_tilt})")
    st.handle_events([ev(pygame.MOUSEMOTION, rel=(50, 0), pos=(0, 0), buttons=(0, 0, 0))])
    check(abs(((st._cam_swing - (-35.0)) + 540) % 360 - 180) < 0.01, "moving the mouse with no button held turns nothing")

# --- Galar: turns too (12-10, Jordan: "add the same camera function to galar") ---
st = town("GALAR", "POSTWICK")
if st._live():
    check(TC.can_swing(g), "Galar: the camera can turn")
    check(abs(((st._cam_swing + 35.0) + 540) % 360 - 180) < 0.01 and st._cam_tilt == TC.TILT_RANGE[1], "  - and is as it was left in Paldea (12-16)")
    st._cam_swing = st._cam_tilt = 0.0
    drag(st, -100, 40)
    check(abs(((st._cam_swing - 35.0) + 540) % 360 - 180) < 0.01 and abs(st._cam_tilt - 10.0) < 0.01,
          f"Galar: a drag left / down turns and tips it ({st._cam_swing}, {st._cam_tilt})")
    st.draw(); pygame.image.save(g.screen, f"{S}/cam_drag_galar.png")

# --- Kanto: no turning (the DS / GBA regions stay as they are) ---
st = town("KANTO", "PALLET_TOWN")
drag(st, 100, 80)
check(not TC.can_swing(g) and not getattr(st, "_cam_swing", 0) and not getattr(st, "_cam_tilt", 0),
      f"Kanto: the middle mouse turns nothing ({getattr(st, '_cam_swing', 0)}, {getattr(st, '_cam_tilt', 0)})")

print(f"##### {len(fails)} failures")
