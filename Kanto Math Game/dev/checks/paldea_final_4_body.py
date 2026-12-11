# Paldea's final pass, batch 4 (F4, 12-10): the Journal marker on Paldea's whole-area maps (triage A21). The way there is
# searched over 100,000+ tiles (a third of a second); walk_town._guide_walk keeps the last path found, and on it the
# answer comes without a new search. Here: one search, then steps along the path are near-free and say what a fresh
# search says. From part 8's save (no save written). Part 4 (F4b): the eight Gym lobbies are Cortondo's room.
#   bash dev/checks/run.sh paldea_final_4
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(8)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import time
from collections import deque

print("1) a big map: one search to a far goal")
AREA = "PALDEA_AREA_TWO"
st = town(AREA, open_tile(AREA))
_reach = walk_from(st, st.player)
_p0 = tuple(st.player)
GOAL = max(_reach, key=lambda t: abs(t[0] - _p0[0]) + abs(t[1] - _p0[1]))
goals = {(None, GOAL)}
check(max(st.w, st.h) > st.BIG_MAP, f"{AREA} is {st.w}x{st.h}; the goal {GOAL}, from {_p0}")
st._guide_memo = None
t0 = time.perf_counter(); first = st._guide_walk(goals); t_first = time.perf_counter() - t0
_memo = getattr(st, "_guide_memo", None)
check(first is not None and _memo is not None and len(_memo[2]) > 50,
      f"one search finds the way ({t_first * 1000:.0f} ms, a path of {len(_memo[2]) if _memo else 0} tiles)")

print("2) along the path: no new search, the same answer as a fresh one")
_steps = [n for n, _v in (_memo[2] if _memo else [])[1:200:8] if n[0] is None]
_slow, _diff, _fresh_ms = [], [], []
for _room, _t in _steps:
    st.player = list(_t) if isinstance(st.player, list) else _t
    t0 = time.perf_counter(); got = st._guide_walk(goals); dt = time.perf_counter() - t0
    if dt > 0.03:
        _slow.append((_t, round(dt * 1000)))
    _keep = st._guide_memo
    st._guide_memo = None
    t0 = time.perf_counter(); want = st._guide_walk(goals); _fresh_ms.append(round((time.perf_counter() - t0) * 1000))
    if got != want:
        _diff.append((_t, got, want))
    st._guide_memo = _keep
check(len(_steps) >= 10 and not _slow, f"{len(_steps)} steps along it, each under 30 ms (slow: {_slow[:4]}; a fresh search: {max(_fresh_ms or [0])} ms)")
check(not _diff, f"each answer is what a fresh search gives ({_diff[:2]})")

print("3) someone in the way, or off the path: a new search")
_keep = st._guide_memo
_ahead = _keep[2][len(_keep[2]) // 2][0][1]
st._people = (lambda _orig: (lambda: {**_orig(), _ahead: {"text": "x"}}))(st._people)
st.player = list(_steps[0][1]) if isinstance(st.player, list) else _steps[0][1]
st._guide_walk(goals)
check(st._guide_memo is not _keep, f"a person on the path ahead ({_ahead}): searched afresh")
del st._people
_keep = st._guide_memo
_off = next((t for t in _reach if (None, t) not in _keep[1] and abs(t[0] - _p0[0]) + abs(t[1] - _p0[1]) > 40), None)
st.player = list(_off) if isinstance(st.player, list) else _off
st._guide_walk(goals)
check(_off is not None and st._guide_memo is not _keep, f"off the path ({_off}): searched afresh")
print("4) every Gym lobby is Cortondo's finished room (F4b: Scarlet's lobbies all load a_t03_g01's objects)")
import json, numpy as _np
_TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_LOBBY = {"PALDEA_AREA_TWO": "Cortondo", "PALDEA_ARTAZON": "Artazon", "PALDEA_LEVINCIA": "Levincia",
          "PALDEA_CASCARRAFA": "Cascarrafa", "PALDEA_MEDALI": "Medali", "PALDEA_MONTENEVERA": "Montenevera",
          "PALDEA_ALFORNADA": "Alfornada", "PALDEA_GLASEADO": "Glaseado"}
_sc = _np.load("assets/3d/paldea/P_CORTONDO_GYM.npz")
_tex = [k for k in _sc.files if k.startswith("q") and k[1:].isdigit()]   # (one per drawn part, compact format)
check(len(_tex) >= 20, f"Cortondo's lobby scene is the finished room: {len(_tex)} drawn parts (the block-out was one untextured part)")
_bad = []
for _t, _nm in _LOBBY.items():
    _m = _TM[_t]["rooms"]["gym"]
    _art = ["".join(r) for r in _m["art"]]
    _pic = (_m.get("roofs") or {}).get("_picture", {}).get("f")
    _door = next(((x, y) for y, r in enumerate(_art) for x, c in enumerate(r) if c == "v"), None)
    _desk = _art[8][8] == "N" and any(o.get("text") == "Receptionist" for p in _m["people"] for o in (p if isinstance(p, list) else [p]))
    _seen, _q = {_door}, deque([_door]) if _door else deque()
    while _q:   # (from the door: the desk's side tiles reached, so the receptionist is talked to)
        _x, _y = _q.popleft()
        for _nx, _ny in ((_x + 1, _y), (_x - 1, _y), (_x, _y + 1), (_x, _y - 1)):
            if 0 <= _ny < len(_art) and 0 <= _nx < len(_art[0]) and (_nx, _ny) not in _seen and _art[_ny][_nx] in ".v":
                _seen.add((_nx, _ny)); _q.append((_nx, _ny))
    _talk = any(t in _seen for t in ((8, 9), (7, 8), (9, 8), (8, 7)))
    if not (_pic == "sv_ground/P_CORTONDO_GYM.png" and len(_art) == 18 and len(_art[0]) == 18 and _door == (9, 17) and _desk and _talk
            and _m["exits"].get("v", "").startswith("OUT:")):
        _bad.append((_nm, _pic, len(_art), _door, _desk, _talk))
check(not _bad, f"all 8 lobbies: Cortondo's scene, 18 x 18, the door at (9, 17) back out, the receptionist at the desk reached from it {_bad}")
print(f"##### {len(fails)} failures")
