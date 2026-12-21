# The live 3D view, quick (region-checks 12-07: unova_live3d is tagged long - 273 s over all 957 places - so region:unova
# runs this instead): one town per story batch, in story order, plus the past and the sky. Each place gets the long
# suite's per-place checks: it opens in the live view, ground under every walked tile, nobody up on an awning, blocking
# the drops cuts nobody off, a frame under 40 ms, and from its corners the land, not the sky. The full walk stays in
# unova_live3d (run it by name after a change to the export or live3d).
#   bash dev/checks/run.sh unova_live3d_quick
import json
import os
import time
import numpy as np
from src.states.overworld import CityState
from src.dungeon import live3d

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
story.story_flags["unova_version"] = "BLACK_2"
story.starting_region = "UNOVA"

if not live3d.available(g):
    print("   (no moderngl / OpenGL 3.3 card here: the live camera is off, the baked pictures stay)")
    print(f"##### {len(fails)} failures")
    raise SystemExit


def settle(n=6):
    for _ in range(n):
        st = g.current_state
        if getattr(st, "dialogue_box", None) is not None and getattr(st.dialogue_box, "visible", False):
            st.dialogue_box.advance()
        st.update(); st.draw()


def place(area, room=None):
    story.current_area_key = area
    story.story_flags["visited_" + area] = True
    g.walk_town_pos = None
    g.walk_town_room = (area, room) if room else None
    g.change_state(CityState(g)); settle(4)
    t = g.current_state
    if room and getattr(t, "room", None) != room:
        t._go(room, None); settle(3)
    return g.current_state


def _inward(c, tiles):
    mx = sum(p[0] for p in tiles) / len(tiles); my = sum(p[1] for p in tiles) / len(tiles)
    dx, dy = mx - c[0], my - c[1]
    return ((1 if dx > 0 else -1), 0) if abs(dx) >= abs(dy) else (0, (1 if dy > 0 else -1))


def _frame_s(t):
    t.draw()
    t0 = time.perf_counter()
    for _ in range(3):
        t.draw()
    return (time.perf_counter() - t0) / 3


_N = ((0, 1), (0, -1), (1, 0), (-1, 0))


def _reach(t, block):
    seen, todo = set(), []
    for e in list(t.exits) + list(t.doors):
        for dx, dy in _N:
            q = (e[0] + dx, e[1] + dy)
            if t._open(q) and q not in t.exits:
                seen.add(q); todo.append(q)
    while todo:
        x, y = todo.pop()
        for dx, dy in _N:
            q = (x + dx, y + dy)
            if q in seen or not t._open(q) or q in t.exits or q in t.doors or (block and t._level_edge((x, y), q)):
                continue
            seen.add(q); todo.append(q)
    return seen


# one town per batch, story order (b1 Aspertia .. the League), a room, and the bridge
PLACES = [("ASPERTIA_CITY", None), ("ASPERTIA_CITY", "center"), ("VIRBANK_CITY", None), ("CASTELIA_CITY", None),
          ("NIMBASA_CITY", None), ("DRIFTVEIL_CITY", None), ("MISTRALTON_CITY", None), ("LENTIMAS_TOWN", None),
          ("UNDELLA_TOWN", None), ("LACUNOSA_TOWN", None), ("OPELUCID_CITY", None), ("HUMILAU_CITY", None),
          ("UNOVA_POKEMON_LEAGUE", None), ("MARVELOUS_BRIDGE", None), ("ICIRRUS_CITY", None), ("NUVEMA_TOWN", None)]
_TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_render0 = live3d.Scene.render
_flat, _holed, _high, _lost, _slow, _skyp = [], [], [], [], [], []
for _area, _rn in PLACES:
    t = place(_area, _rn)
    _name = _area + ("/" + _rn if _rn else "")
    if not t._live():
        _flat.append(_name)
        continue
    _sc = t._live()[0]
    _op = [(x, y) for y in range(t.h) for x in range(t.w) if t._open((x, y))]
    _e = _TM[_area] if _rn is None else _TM[_area]['rooms'][_rn]
    _stem = os.path.splitext(os.path.basename(str(((_e.get('roofs') or {}).get('_picture') or {}).get('f') or '')))[0]
    _early = _stem.isdigit() and int(_stem) >= 427   # (as unova_live3d: the ground and corner tests cover the places built
    #  before Castelia (zones 427 up); the cities from Black / White's zones (Castelia 28, the League 136) keep their own)
    if _early and not _sc.covers(_op):
        _holed.append(_name)
    for _p in t.people:
        _nb = [t._live_height(*q) for q in ((_p[0] + 1, _p[1]), (_p[0] - 1, _p[1]), (_p[0], _p[1] + 1), (_p[0], _p[1] - 1)) if t._open(q)]
        if _nb and t._live_height(*_p) - max(_nb) > 1.5:
            _high.append((_name, _p))
    _b, _a = _reach(t, False), _reach(t, True)
    _near = lambda T, S: any((T[0] + dx, T[1] + dy) in S for dx, dy in _N)
    _lost += [(_name, k, e) for k, es in (("exit", t.exits), ("door", t.doors), ("person", t.people)) for e in es if _near(e, _b) and not _near(e, _a)]
    _ms = _frame_s(t)
    if _ms > 0.04:   # (over 40 ms: timed twice more, best of three - a load spike doesn't fail a fast place)
        _ms = min(_ms, _frame_s(t), _frame_s(t))
    if _ms > 0.04:
        _slow.append((_name, round(_ms * 1000)))
    if _early and not _sc.indoor and _rn is None:   # (from each corner, the land round it, not the flat sky colour: drawn without the sky picture)
        live3d.Scene.render = lambda self, *a, **k: _render0(self, *a, **dict(k, backdrop=False))
        try:
            for _c in (min(_op, key=lambda p: p[0] + p[1]), max(_op, key=lambda p: p[0] + p[1]),
                       min(_op, key=lambda p: p[0] - p[1]), max(_op, key=lambda p: p[0] - p[1])):
                t.player = t.anim_from = t.partner = t.partner_from = _c; t._remember(); t._live_yaw = None
                t.facing = _inward(_c, _op); t._tp_yaw = None; settle(6)
                t.draw()
                _px = pygame.surfarray.array3d(pygame.display.get_surface().subsurface((298, 86, 826, 624))).astype(int)[:, 280:]
                _sky = float((np.abs(_px - np.array([150, 190, 235])).sum(2) < 12).mean())
                if _sky > 0.2:
                    _skyp.append((_name, _c, round(_sky, 2)))
        finally:
            live3d.Scene.render = _render0
check(not _flat, f"one town per batch ({len(PLACES)} places) opens in the live 3D view ({_flat})")
check(not _holed, f"...with ground under every tile you walk on (the places built before Castelia) ({_holed})")
check(not _high, f"...nobody up on an awning, a roof or a counter ({_high[:4]})")
check(not _lost, f"...blocking the drops cuts nobody and no way out off ({_lost[:4]})")
check(not _slow, f"...each draws a frame in under 40 ms ({_slow})")
check(not _skyp, f"...and from an outdoor place's corners, the land round it, not the sky ({_skyp[:4]})")

# every walked place, today's and the past's, has its zone's scene file (cheap: no place opened)
import re
_all = set(json.load(open("assets/data/unova_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"])
_need = []
for _area, _m in json.load(open("assets/data/town_maps.json", encoding="utf-8")).items():
    if not isinstance(_m, dict) or not (_area.startswith("PAST_") or _area in _all):
        continue
    for _rn, _r in [(None, _m)] + list((_m.get("rooms") or {}).items()):
        _f = str(((_r.get("roofs") or {}).get("_picture") or {}).get("f") or "") if isinstance(_r, dict) else ""
        _mm = re.match(r"(b2|w1)_ground/(\d+)\.png$", _f)
        if _mm and not os.path.isfile(os.path.join(live3d.scene_dir("assets", _mm.group(1)), _mm.group(2) + ".npz")):
            _need.append(_area + ("/" + _rn if _rn else "") + ":" + _mm.group(2))
check(not _need, f"every walked Unova place has its zone's live 3D scene, today's and the past's ({len(_need)}: {_need[:6]})")

# the sky (12-07): Black 2's own behind today, Pokemon White's behind the past (b2sky.py)
for _kind, _z in (("b2", 427), ("w1", 389)):
    _s = live3d.scene(g, _z, kind=_kind)
    _cam = live3d.play_cam(20.0, float(_s.ground_under(20.0, 20.0) or 0.0), 20.0, _s)
    _img = _s.render((96, 64), _cam)
    _px = [tuple(_img.get_at((x, y)))[:3] for x in range(0, 96, 2) for y in range(0, 16, 2)]
    _fl = _s.render((96, 64), _cam, backdrop=False)
    _fp = [tuple(_fl.get_at((x, y)))[:3] for x in range(0, 96, 2) for y in range(0, 16, 2)]
    check(_s.sky_pic and os.path.basename(os.path.dirname(_s.sky_pic)) == live3d.REGION_3D[_kind]
          and sum(1 for q in _px if q[2] > 180 and q[2] > q[0] + 50) > 10 and   # (10, as unova_live3d since 12-17: Aspertia's skyline stands 2 higher, its model's joints counted; 14 of 384 here)
          (150, 190, 235) not in _px and (150, 190, 235) in _fp,
          f"{_kind}: the game's own sky picture behind the live view, the flat colour with backdrop=False")

# people aren't squashed (12-12, Johto's find): Unova's scenes carry no heights, so figures stood upright under the rooms'
# camera, 50 degrees down, about half their height. A square figure's height over its width on screen, where you stand.
_sq = pygame.Surface((32, 32), pygame.SRCALPHA); _sq.fill((255, 0, 255, 255))
_shape = {}
for _area, _rn in (("ASPERTIA_CITY", "center"), ("ASPERTIA_CITY", None)):
    t = place(_area, _rn); settle(30)
    _sc, _p = t._live()[0], t.player
    _cam = live3d.play_cam(_p[0] + 0.5, t._live_height(*_p), _sc.wz(*_p) + 0.5, _sc, indoor=bool(_rn))
    _a = pygame.surfarray.array3d(_sc.render((826, 624), _cam, [(_sq, (_p[0] + 0.5, t._live_height(*_p), _sc.wz(*_p) + 0.5), 1.3)])).astype(int)
    _xs, _ys = np.where((_a[..., 0] > 200) & (_a[..., 1] < 60) & (_a[..., 2] > 200))
    _shape[_rn] = round(float(np.ptp(_ys) + 1) / float(np.ptp(_xs) + 1), 2) if len(_xs) else 0
check(all(v >= 0.7 for v in _shape.values()), f"people keep their height, in a room as outdoors ({_shape})")

print(f"##### {len(fails)} failures")
