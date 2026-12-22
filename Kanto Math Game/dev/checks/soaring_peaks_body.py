# Soaring's standing mountains (12-21, Jordan: "Standing mountains that appear 3D so they don't look flat as the player flies by
# them"): the painted world's mountains are off its ground and stand up as 3D shapes; you fly over them, not through; a frame
# still fits the game's 25 a second.   bash dev/checks/run.sh soaring_peaks
import math
import time
import pygame
from src.states.overworld import AreaTransitionState
from src.states.overworld.soaring3d import Soaring3DState
from src.states.overworld import soaring_peaks as PK
from src.world import soaring3d as S3

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def run_transition(frames=400):
    for _ in range(frames):
        st = g.current_state
        if not isinstance(st, AreaTransitionState):
            return st
        st.dialogue_box.is_finished = True
        st.update()
    return g.current_state


def shot(name):
    g.current_state.draw()
    pygame.image.save(g.screen, os.path.join(S, f"peaks_{name}.png"))


g.dungeon_routes = True
flags = story.story_flags
pw = S3.world_meta(g.assets.assets_dir, "painted")
for k, _r, _x, _y in pw["seeds"]:   # (been everywhere: no clouds)
    flags[f"visited_{k}"] = True

print("1) The mountains are listed, off the ground")
peaks = pw.get("peaks") or []
check(len(peaks) > 300, f"today's world lists its mountains ({len(peaks)})")
check(all(len(p) == 5 and p[4] in PK.LOOKS and 500 < p[3] < 6000 for p in peaks), "each: where, how wide, how high, its look")
check({p[4] for p in peaks} >= {"hill", "snow"}, f"green and snowy ones ({sorted({p[4] for p in peaks})})")

print("2) Up from Jubilife, toward Mt. Coronet")
g.soaring3d_state = None
g.soar_ground = None
story.current_area_key = "JUBILIFE_CITY"
g.change_state(AreaTransitionState(g, S3.AREA))
st = run_transition()
check(isinstance(st, Soaring3DState) and st.ground == "painted" and st.peaks is not None, f"today's world, with its mountains ({type(st).__name__})")
shown = len(st.peaks.all) if st.peaks else 0
check(shown > len(peaks) * .8, f"been everywhere: they all stand ({shown} of {len(peaks)})")
st.skip.clear()
st.wilds = []
st.next_wild = 10 ** 6
st.mode = "FLY"
# the biggest mountain near Jubilife: face it from some way off
jx, jz = S3.TOWNS["JUBILIFE_CITY"]
big = max((m for m in st.peaks.all if math.hypot(m.x - jx, m.z - jz) < 30000), key=lambda m: m.h, default=None)
check(big is not None, "a mountain near Jubilife")
if big:
    for i, (back, side, alt) in enumerate(((14000, 0, 1600), (6000, 2500, 1100), (2600, 3200, 1500))):
        a = math.atan2(big.x - jx, -(big.z - jz))
        st.heading = math.degrees(a) % 360
        f, r = st._vectors()
        st.x, st.z, st.alt = big.x - f[0] * back + r[0] * side, big.z - f[1] * back + r[1] * side, float(alt)
        shot(f"coronet_{i}")
    # 3) over it, not through it
    print("3) Over a mountain, not through it")
    f, r = st._vectors()
    st.x, st.z, st.alt = big.x - f[0] * big.r * 1.6, big.z - f[1] * big.r * 1.6, 800.0
    top = 0
    for _ in range(80):
        st.update()
        top = max(top, st.alt - st.peaks.ground(st.x, st.z))
        low = st.alt - st.peaks.ground(st.x, st.z)
        if low < 0:
            break
    check(low >= 0, f"flying low into it lifts you over ({round(low)} above its slope)")

print("4) A frame still fits")
st.heading, st.alt = 0.0, 1600.0
for _ in range(30):   # (once round first: the ground's pictures read in)
    st.heading = (st.heading + 3) % 360
    st.draw()
st.heading = 0.0
t0 = time.perf_counter()
for _ in range(30):
    st.heading = (st.heading + 3) % 360
    st.draw()
ms = (time.perf_counter() - t0) / 30 * 1000
check(ms < 40, f"a frame fits in the game's 25 a second on this PC ({ms:.1f} ms)")


def timed(n=40):
    st.draw()
    t0 = time.perf_counter()
    for _ in range(n):
        st.heading = (st.heading + 1.5) % 360
        st.draw()
    return (time.perf_counter() - t0) / n * 1000


mx, mz = S3.TOWNS["MOSSDEEP_CITY"]
st.x, st.z, st.alt, st.heading = mx, mz, 1800.0, 0.0
keep = st.peaks
timed()   # (the ground's pictures read in first, so both runs are fair)
with_ = timed()
st.peaks = None
without = timed()
st.peaks = keep
print(f"   over Mossdeep: {with_:.1f} ms with the mountains, {without:.1f} without")
check(with_ - without < 6, f"the mountains cost little over Mossdeep ({with_ - without:.1f} ms)")

print("5) Hisui and Unova two years ago: their mountains stand too")
for ground, home in ((S3.HISUI, "HISUI_JUBILIFE"), (S3.PAST, "PAST_NUVEMA_TOWN")):
    meta = S3.world_meta(g.assets.assets_dir, ground)
    for k, _r, _x, _y in meta["seeds"]:
        flags[f"visited_{k}"] = True
    check(len(meta.get("peaks") or []) >= 5, f"{ground} lists its mountains ({len(meta.get('peaks') or [])})")
    g.soaring3d_state = None
    g.soar_ground = ground
    g.change_state(AreaTransitionState(g, S3.AREA))
    st = run_transition()
    check(isinstance(st, Soaring3DState) and st.ground == ground and st.peaks is not None and st.peaks.all,
          f"over {ground}, they stand ({len(st.peaks.all) if getattr(st, 'peaks', None) else 0})")
    if getattr(st, "peaks", None) and st.peaks.all:
        st.skip.clear()
        st.wilds = []
        st.next_wild = 10 ** 6
        hx, hz = S3.TOWNS[home]
        big = max(st.peaks.all, key=lambda m: m.h / (1 + math.hypot(m.x - hx, m.z - hz) / 20000))
        st.heading = math.degrees(math.atan2(big.x - hx, -(big.z - hz))) % 360
        f, r = st._vectors()
        st.x, st.z, st.alt = big.x - f[0] * 9000 + r[0] * 1500, big.z - f[1] * 9000 + r[1] * 1500, 1500.0
        shot(ground)
g.soar_ground = None
g.soaring3d_state = None

print(f"##### {len(fails)} failures")
