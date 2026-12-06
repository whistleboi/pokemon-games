# A map's distance fog in live 3D (12-06, Galar's ask for the Slumbering Weald: town_maps "fog3d" {"color": [r, g, b],
# "near", "far"} - the scene and sky fade into it, nothing drawn past its far; src/dungeon/live3d.py play_cam / FRAG).
#   bash dev/checks/run.sh fog3d
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import numpy as _np
from src.states.overworld import CityState as _CS
from src.dungeon import live3d as _l3

g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
if not _l3.available(g):
    print("   (no OpenGL 3.3 here: skipped)")
else:
    story.story_flags["kalos_version"] = "X"
    story.enter_region("KALOS")
    FOG = (150, 160, 150)

    def _shot(fog):
        story.current_area_key = "SANTALUNE_CITY"; story.story_flags["visited_SANTALUNE_CITY"] = True
        g.walk_town_room = None; g.walk_town_pos = None
        g.change_state(_CS(g)); t = g.current_state
        if fog:
            t.town_map = dict(t.town_map, fog3d=fog)
        for _ in range(30):
            if getattr(t, "npc_active", False):
                t.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            t.facing = (0, -1); t.update(); t.draw()
        v = t._view()
        return t, _np.asarray(pygame.surfarray.array3d(g.screen.subsurface(v)), dtype=int)

    print("1) no fog: as before")
    t, plain = _shot(None)
    cam = t._live_cam()
    check("fog" not in cam and cam["clip"][1] >= 60, f"no fog on the camera, its far cut where it was ({cam['clip']})")
    print("2) a map's fog")
    t, foggy = _shot({"color": list(FOG), "near": 4, "far": 12})
    cam = t._live_cam()
    check(cam.get("fog") and cam["clip"][1] <= 13.5, f"the camera carries the fog, nothing drawn past its far ({cam.get('fog')}, {cam['clip']})")
    # (Santalune's top fifth is the Gym's front, not sky: compare the same pixels with and without the fog)
    top = foggy[:, : foggy.shape[1] // 5].reshape(-1, 3)
    top0 = plain[:, : plain.shape[1] // 5].reshape(-1, 3)
    d_fog, d_plain = _np.abs(top - _np.array(FOG)).sum(1).mean(), _np.abs(top0 - _np.array(FOG)).sum(1).mean()
    check(d_fog < d_plain * 0.6, f"the far part of the view fades into the fog's colour ({d_plain:.0f} -> {d_fog:.0f} off it)")
    blue = (_np.abs(top - _np.array((150, 190, 235))).sum(1) < 12).mean()
    check(blue < 0.01, f"...and no sky blue shows through it ({blue:.1%})")
    low = foggy[:, foggy.shape[1] * 3 // 4:].reshape(-1, 3)
    check((_np.abs(low - _np.array(FOG)).sum(1) < 12).mean() < 0.5, "near you, the scene still shows through")
print("3) indoors and under trees (12-06, Galar's rooms and the Slumbering Weald)")
import numpy as _np2

class _Stub:
    indoor = False; CELL = 4.0
    def __init__(self, ys):
        self._solid3 = _np2.array([[[-20, y, -20], [20, y, -20], [-20, y, 20]] for y in ys] + [[[20, y, 20], [-20, y, 20], [20, y, -20]] for y in ys], "f8")
        self._solid_box = (self._solid3.min(1), self._solid3.max(1))
    def clip_eye(self, target, eye, margin=0.35):
        return eye
    ground_under = _l3.Scene.ground_under
    _solid_near = _l3.Scene._solid_near

wood = _Stub([0.0, 6.0])   # (a forest path at 0, the canopy over it at 6)
check(wood.ground_under(0.5, 0.5) == 6.0 and wood.ground_under(0.5, 0.5, below=1.3) == 0.0,
      "the ground under a spot: the canopy over everything, the path when kept under your height")
c = _l3.play_cam(0.5, 0.0, 0.5, wood)
check(c["eye"][1] < 6.0, f"under the canopy the camera stays below the leaves (eye at {c['eye'][1]:.1f})")
check(c.get("sky") and not c.get("indoor"), "outdoors: the sky past the scene")
c = _l3.play_cam(0.5, 0.0, 0.5, _Stub([0.0]), indoor=True)
p = _np2.degrees(_np2.arcsin((c["eye"][1] - c["target"][1]) / _np2.linalg.norm(_np2.array(c["eye"]) - _np2.array(c["target"]))))
check(not c.get("sky") and c.get("indoor") and p >= 45, f"a room: no sky, the camera looking down more ({p:.0f} degrees)")
print("4) under a roof: the camera stays low and comes in, not top-down (12-06, Jordan, Seafolk's boats)")
class _Roofed(_Stub):
    clip_eye = _l3.Scene.clip_eye
roof = _Roofed([0.0, 3.5])   # (the deck at 0, a roof over you at 3.5)
c = _l3.play_cam(0.5, 0.0, 0.5, roof)
p = _np2.degrees(_np2.arcsin((c["eye"][1] - c["target"][1]) / _np2.linalg.norm(_np2.array(c["eye"]) - _np2.array(c["target"]))))
check(p <= _l3.CAM_RISE + 0.5 and c["eye"][1] < 3.5, f"the camera low behind you, under the roof ({p:.0f} degrees, eye at {c['eye'][1]:.1f})")
print(f"##### {fails} failures")
