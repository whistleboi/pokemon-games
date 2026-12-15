# Other Trainers' camps (G16, 12-15; rules: src/world/galar_camps.py). Run by galar.py (exec, sharing its helpers) after
# galar_camp.py. Shield's file stands a tent (unit_obj_tent01) at each of its eight route camps, z_r0N_Road_Tent_0 (Route 3's
# in a_0201's Motostoke zone), and the camper in front of it (z_r0N_R0N_NPC): the tents' middles and turns below are the
# file's (metres / 2 - the map's origin). The people already built there become the campers; the ground under a tent is
# closed. The daily tents (Shield's online ones) stand on open ground by Shield's landmarks.
import math as _math


def _tent(m, rec, yaw):
    """Close the tiles under a tent (its floor 3.2 x 2.8 tiles, a little in), but never anybody's tile."""
    cx, cy = rec["at"]
    a = _math.radians(yaw)
    shut = []
    for y in range(int(cy) - 3, int(cy) + 4):
        for x in range(int(cx) - 3, int(cx) + 4):
            dx, dy = x - cx, y - cy
            lx, ly = dx * _math.cos(a) - dy * _math.sin(a), dx * _math.sin(a) + dy * _math.cos(a)
            if abs(lx) <= 1.35 and abs(ly) <= 1.15 and 0 <= y < len(m["art"]) and 0 <= x < len(m["art"][0]) and m["art"][y][x] in OPEN:
                m["art"][y][x] = "c"
                shut.append((x, y))
    return shut


def _reach(m, start):
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for t in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if t not in seen and 0 <= t[1] < len(m["art"]) and 0 <= t[0] < len(m["art"][0]) and m["art"][t[1]][t[0]] not in "co":
                seen.add(t)
                todo.append(t)
    return seen


def _unstand(m, x, y):
    """Take whoever stands at (x, y) off the map; their option back."""
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    opt = m["people"].pop(ns.index((y, x)))
    m["art"][y][x] = "."
    return opt


def _camp(m, ev, at, yaw, stand, text, look, old=None, model="tent01", fire=None, **kw):
    """A camp: the tent at `at` (its middle, in tile coordinates), its camper (or the tent's own spot) at `stand`."""
    if old:
        _unstand(m, *old)
    rec = dict(ev, at=[round(at[0] - 0.5, 2), round(at[1] - 0.5, 2)], yaw=yaw, model=model, by=list(stand))
    if fire:   # (where the pot stands from the tent; else the camp works out the openest ground)
        rec["fire"] = list(fire)
    before = _reach(m, tuple(stand))
    assert m["art"][stand[1]][stand[0]] in OPEN, (ev, stand)
    shut = _tent(m, rec, yaw)
    assert m["art"][stand[1]][stand[0]] in OPEN, (ev, stand, "under the tent")
    lost = before - _reach(m, tuple(stand)) - set(shut)
    assert len(lost) <= 2, (ev, "the tent cuts off", sorted(lost)[:20])
    for t in lost:   # (a corner left behind the tent)
        assert m["art"][t[1]][t[0]] in OPEN, (ev, t)
        m["art"][t[1]][t[0]] = "c"
    _add(m, stand[0], stand[1], dict({"text": text, "action": "EVENT", "_look": look, "event": dict(ev, world="galar_camps")}, **kw))
    m.setdefault("camps", []).append(rec)


_W = "who"
_camp(R3, {_W: "becca"}, (30.27, 15.10), 0, (29, 16), "Becca", STAND_INS["tr0148_00_childrenF"], (29, 16))
_camp(R4, {_W: "molly"}, (6.18, 19.94), 30, (6, 21), "Molly", STAND_INS["tr0045_00_backpacker"], (6, 21))
_camp(R5, {_W: "harrison"}, (24.69, 44.00), 0, (24, 45), "Harrison", STAND_INS["tr0042_00_breederM"], (24, 45))
_camp(ST, {_W: "cam"}, (46.39, 70.03), 30, (46, 71), "Cam", STAND_INS["tr0045_00_backpacker"], (46, 71))
_camp(R7, {_W: "renee"}, (46.58, 17.20), 0, (45, 18), "Renee", "sheet:gl_madame.png", (45, 18))
_camp(R8, {_W: "lisa"}, (26.43, 8.70), 30, (26, 10), "Lisa", STAND_INS["tr0029_00_miniskirt"], (26, 9), fire=(0, 2.6))
_camp(BY, {_W: "stephan"}, (43.39, 20.02), 0, (42, 21), "Stephan", STAND_INS["tr0039_00_police"], (42, 21))
_camp(R10, {_W: "tristan"}, (6.20, 66.80), 0, (5, 68), "Tristan", STAND_INS["tr0049_00_wondervogel"], (5, 68))
for _m, _sp, _x, _y in ((WA, "rolling", 151, 218), (WA, "axewell", 139, 89), (WN, "hills", 181, 42), (IS, "honor", 194, 20),
                        (CTN, "tundra", 0, 0)):
    if _sp == "tundra":   # (the snow outside Freezington: the open ground nearest the village's door)
        _t = min(((abs(_c - 137) + abs(_r - 118), _c, _r) for _r in range(4, len(_m["art"]) - 5)
                                for _c in range(4, len(_m["art"][0]) - 4)
                                if all(_m["art"][_r + _j][_c + _i] == "." for _j in range(-3, 5) for _i in range(-3, 4))))
        _x, _y = _t[1], _t[2]
    _camp(_m, {"spot": _sp}, (_x + 0.5, _y + 0.5), 0, (_x, _y + 2), "Pokemon Camp", "sheet:kx_hiker.png", model="tent02",
          draw="none", no_tag=True)
