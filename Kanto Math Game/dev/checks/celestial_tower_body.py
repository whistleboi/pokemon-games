# Celestial Tower's four inside floors opened up for the live camera (12-01, ROADMAP_UNOVA 8a "the Tower's spiral floor"):
# the camera's side of the round wall cut away, so you look down on the graves and the tan stair climbing round the far side
# (kanto_handoff/unova_map_tools/celestial_tower.py -> assets/3d/unova/338-341.npz). Black 2's walk grid is flat: you stand on
# the floor (or the stair's foot), never up on the stair.
#   bash dev/checks/run.sh celestial_tower
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
import numpy as _np
from src.states.overworld import CityState as _CS
from src.dungeon import live3d as _l3

FLOORS = (("CELESTIAL_TOWER", 338, (11, 12)), ("CELESTIAL_TOWER_2F", 339, (10, 12)),
          ("CELESTIAL_TOWER_3F", 340, (9, 9)), ("CELESTIAL_TOWER_4F", 341, (8, 8)))
TAN = _np.array((179, 164, 151))


def _parts(zone):
    z = _np.load("assets/3d/unova/%d.npz" % zone)
    out = []
    for k in z.files:
        if k[0] == "v" and k[1:].isdigit():
            t = z["t" + k[1:]]
            tan = float(_np.abs(t.reshape(-1, t.shape[-1])[:, :3].mean(0) - TAN).max()) < 12
            out.append((z[k].reshape(-1, 3, z[k].shape[1])[:, :, :3], tan))
    return out


print("1) the camera's side of the wall is open, the stair still climbs")
for key, zone, _at in FLOORS:
    P = _parts(zone)
    allv = _np.concatenate([T.reshape(-1, 3) for T, _ in P])
    tall = allv[allv[:, 1] > 5]
    rw = (tall[:, 0].max() - tall[:, 0].min()) / 2   # (from the east and west walls, which stay: the south one is cut)
    cx, cz = tall[:, 0].min() + rw, tall[:, 2].min() + rw
    south_wall = sum(int(((T.mean(1)[:, 2] > cz + 1.0) & (T[:, :, 1].max(1) > 3.0)
                          & (_np.hypot(T.mean(1)[:, 0] - cx, T.mean(1)[:, 2] - cz) > rw - 1.0)).sum()) for T, tan in P if not tan)
    north_wall = sum(int(((T.mean(1)[:, 2] < cz - 1.0) & (T[:, :, 1].max(1) > 10.0)).sum()) for T, tan in P if not tan)
    stair = max((float(T[:, :, 1].max()) for T, tan in P if tan), default=0.0)   # (2F's and 4F's climb round the camera's side,
    # over and behind it: kept, cut only where they'd hide you)
    check(south_wall == 0 and north_wall > 20, f"{key}: no wall left south of you ({south_wall}), the far wall stands ({north_wall})")
    check(stair > 12, f"{key}: the spiral stair still climbs to the floor above ({stair:.0f} tiles up)")

g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
if not _l3.available(g):
    print("   (no OpenGL 3.3 here: the rest skipped)")
else:
    story.story_flags["unova_version"] = "BLACK_2"
    story.enter_region("UNOVA")
    print("2) you stand on the floor everywhere, and the camera sees you")
    for key, zone, at in FLOORS:
        story.current_area_key = key; story.story_flags["visited_" + key] = True
        g.walk_town_room = None; g.walk_town_pos = (key, at, (0, 1))
        g.change_state(_CS(g)); t = g.current_state
        t.update(); t.draw()
        check(bool(t._live()), f"{key}: live 3D")
        open_ = [(x, y) for y, r in enumerate(t.town_map["art"]) for x, c in enumerate(r) if c != "c"]
        hs = {p: t._live_height(*p) for p in open_}
        bad = {p: round(h, 1) for p, h in hs.items() if not -1.5 < h < 3.5}
        check(not bad, f"{key}: every walkable tile at the floor or the stair's foot ({len(open_)} tiles; off: {dict(list(bad.items())[:4])})")
        T = _np.concatenate([T for T, _ in _parts(zone)])
        T = T[T[:, :, 1].max(1) > 2.5]   # (taller than the graves: walls, the stair, the pillars)
        c = list(_l3.PLAY_CAM)   # (the camera you play with: Hisui's, every 3D place since 12-01)
        p_, d_ = _np.radians(c[0]), c[1]
        eye = _np.array((0.0, _np.sin(p_) * d_ + 0.25, _np.cos(p_) * d_))
        P0, E1, E2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
        hidden = []
        for (x, y), h in hs.items():
            o = _np.array((x + 0.5, h + 0.9, y + 0.5)); dv = eye - _np.array((0, 0.9, 0))
            pv = _np.cross(dv, E2); det = (E1 * pv).sum(1); ok = _np.abs(det) > 1e-9
            inv = _np.where(ok, 1.0 / _np.where(ok, det, 1.0), 0.0); s = o - P0
            u = (s * pv).sum(1) * inv; q = _np.cross(s, E1); v = (q * dv).sum(1) * inv; tt = (q * E2).sum(1) * inv
            if (ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (tt > 0.02) & (tt < 1.0)).any():
                hidden.append((x, y))
        check(not hidden, f"{key}: nothing taller than a grave between you and the camera, anywhere ({hidden[:5]})")
print(f"##### {fails} failures")
