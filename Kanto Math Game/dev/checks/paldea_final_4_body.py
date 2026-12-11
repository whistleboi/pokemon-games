# Paldea's final pass, batch 4 (F4, 12-10): the Journal marker on Paldea's whole-area maps (triage A21). The way there is
# searched over 100,000+ tiles (a third of a second); walk_town._guide_walk keeps the last path found, and on it the
# answer comes without a new search. Here: one search, then steps along the path are near-free and say what a fresh
# search says. From part 8's save (no save written).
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
print(f"##### {len(fails)} failures")
