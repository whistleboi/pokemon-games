# Your Pokemon behind you in live 3D walks your own path, off the grid, on the ground you stood on (12-17, Jordan: "my
# follower jumps up high when going around the top of stairs. it seems to be near ledges" - Kalos's Route 11, pictures in
# kanto_handoff/jordan_1217/2_, 3_ - and "can followers have the same free movement outside of the tiles like the
# character?"). src/world/follow_trail.py. A real walk up Route 11's stairs and over a ledge, frame by frame: where the old
# way (a tile further back from its trail tile, at the ground's height there) stood it, and where it stands now.
#   bash dev/checks/run.sh follower_ground
import math
from collections import deque
exec(open("dev/checks/dungeon_lib.py", encoding="utf-8").read())
from src.states.overworld import CityState, PlayState
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
from src.world import follow_trail
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def path(st, a, b, avoid=()):
    f = st.run.floor
    prev, todo = {a: None}, deque([a])
    while todo:
        p = todo.popleft()
        if p == b:
            break
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (p[0] + d[0], p[1] + d[1])
            if q not in prev and f.walkable(*q) and q not in avoid:
                prev[q] = p; todo.append(q)
    if b not in prev:
        return None
    out = [b]
    while prev[out[-1]] is not None:
        out.append(prev[out[-1]])
    return out[::-1]


SEEN = []   # (every spot you stood at, frame by frame, with its height)


def walk(st, route, label):
    """Walk route a step at a time, drawing each frame: (frames, the old spot's worst rise over you, the new spot's worst
    gap from your own path, the follower's biggest jump between two frames)."""
    h = st._dl_height
    old_up = new_off = jump = 0.0
    frames, last, seen_z = 0, None, []
    for nx, ny in route[1:]:
        px, py = st.run.player
        st.step(max(-1, min(1, nx - px)), max(-1, min(1, ny - py)))   # (two ahead: a ledge, hopped over)
        for _ in range(400):
            st.run.floor.movers[:] = [m for m in st.run.floor.movers if m.kind != "wild"]   # (no wild Pokemon meeting you: the walk alone)
            if st.mode == "CHOICE":
                st.mode = "MAP"
            if g.current_state is not st:   # (a trainer saw you: won, back on the route)
                win(g.current_state)
                if g.current_state is not st:
                    break
            if st.dialogue_box.visible:   # (their words, or a scene's)
                st.dialogue_box.advance()
            elif getattr(st, "npc_active", False):
                st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
            if st._ready() and tuple(st.run.player) != (nx, ny) and st.anim <= 0:
                px, py = st.run.player
                st.step(max(-1, min(1, nx - px)), max(-1, min(1, ny - py)))
            st.update(); st.draw(); frames += 1
            fx, fy = st._dl_feet()
            seen_z.append(h(fx, fy))
            SEEN.append((fx, fy, seen_z[-1]))
            (ax, ay), (bx, by) = st.partner_from, st.partner
            if st.partner != st.run.player:   # (the old way: a tile further back from its trail spot, at the ground there)
                k = 1 - st.anim / max(1, getattr(st, "STEP", 8)) if st.anim > 0 else 1
                ox, oy = ax + (bx - ax) * k, ay + (by - ay) * k
                dx, dy = ox - fx, oy - fy
                dn = math.hypot(dx, dy)
                if dn > 0.1:
                    ox, oy = ox + dx / dn, oy + dy / dn
                old_up = max(old_up, h(ox, oy) - max(seen_z[-60:]))
            sp = follow_trail.spot(st)
            if sp:
                x, y, z, _w = sp
                near = [s[2] for s in SEEN[-3000:] if abs(s[0] - x) + abs(s[1] - y) < 0.5]   # (the heights you stood at, there:
                new_off = max(new_off, max(z - max(near), min(near) - z, 0.0) if near else 9.0)   #  a ledge's top and foot both)
                if last:
                    jump = max(jump, math.hypot(x - last[0], y - last[1]), abs(z - last[2]))
                last = (x, y, z)
            if st.anim <= 0 and tuple(st.run.player) == (nx, ny) and st._ready():
                break
        if tuple(st.run.player) != (nx, ny):
            print("   (stopped at", st.run.player, "on the way to", (nx, ny), type(g.current_state).__name__, st._ready(), said[-2:],
                  st.mode, st.anim, st.dialogue_box.visible, getattr(st, "_scene_lock", 0), getattr(st, "_pose_then", 0), getattr(st, "_stun", 0), getattr(st, "_ride", 0), ")")
            break
    walk.climb = max(seen_z) - min(seen_z) if seen_z else 0.0
    print("  ", label, "frames", frames, "old rise %.2f" % old_up, "new off its path %.2f" % new_off, "biggest jump %.2f" % jump,
          "climbed %.1f" % walk.climb)
    return frames, old_up, new_off, jump


story.current_region = "KALOS"
st = walked("KALOS_ROUTE_11", (1, 11))
f = st.run.floor
H = {(x, y): st._dl_height(x, y) for y in range(f.h) for x in range(f.w) if f.walkable(x, y)}
stairs = sorted(t for t in H if (t[0], t[1] + 1) in H and 0.3 < H[t] - H[(t[0], t[1] + 1)] < 1.8)   # (rising a step a tile, north)
foot = max(stairs, key=lambda t: t[1]) if stairs else None   # (the stairs' foot: walk up from 3 below it to 3 past the top)
sx = foot[0] if foot else 0
col = sorted(y for (x, y) in H if x == sx)
start = (sx, min([y for y in col if y > foot[1]][:3][-1:] or [foot[1]])) if foot else (1, 11)
top = (sx, max([y for y in col if y < min(t[1] for t in stairs if t[0] == sx)][-3:][:1] or [start[1]])) if foot else start
st = walked("KALOS_ROUTE_11", (1, 11))   # (from the route's west end along its canyon floor - the cliff tops beside it
route = path(st, tuple(st.run.player), top)  #  are where the old way stood it, 2_/3_ - then up the stairs)
start = (1, 11)
check(route is not None and H[top] - H[start] > 0.9, f"Route 11: its stairs at {foot}, {H[top] - H[start]:.1f} up ({len(route or [])} steps from {start} to {top})")
fr = old_up = new_off = jump = 0
avoid, climbed = set(), 0.0
for _try in range(8):   # (someone in the way: round them)
    a_, o_, n_, j_ = walk(st, route or [tuple(st.run.player)], "Route 11 up the stairs")
    fr, old_up, new_off, jump = fr + a_, max(old_up, o_), max(new_off, n_), max(jump, j_)
    climbed = max(climbed, H.get(tuple(st.run.player), 0) - H[start])
    if tuple(st.run.player) == top:
        break
    nxt = route[route.index(tuple(st.run.player)) + 1] if tuple(st.run.player) in route else None
    if nxt:
        avoid.add(nxt)
    route = path(st, tuple(st.run.player), top, avoid)
    if not route:
        break
check(climbed > 0.9, f"walked up Route 11's stairs, {climbed:.1f} up")
check(fr > 20, f"walked it, drawn frame by frame ({fr})")
check(old_up > 1.0, f"the old way stood it up on the cliff by the stairs ({old_up:.1f} over you) - the case Jordan saw")
check(new_off <= 0.05, f"now it stays on the ground you stood on ({new_off:.2f} off it)")
check(jump < 0.5, f"and moves as smoothly as you: never more than half a tile, or half a metre, between frames ({jump:.2f})")
sp = follow_trail.spot(st)
_d = math.hypot(sp[0] - st._dl_feet()[0], sp[1] - st._dl_feet()[1]) if sp else 0
check(sp is not None and 0.8 < _d <= follow_trail.BACK + 1e-6, f"at rest it stands behind you along your way ({_d:.2f} tiles off, {follow_trail.BACK} along the path)")

# a ledge: hopped down, it comes down after you, never floating or up where you weren't
ok = False
for area in ("JOHTO_ROUTE_30", "JOHTO_ROUTE_31", "JOHTO_ROUTE_46", "JOHTO_ROUTE_29"):
    story.current_region = "JOHTO"
    SEEN.clear()
    st = walked(area, (8, 40))
    f = st.run.floor
    led = sorted(t for t, d in f.decor.items() if str(d) == "ledge:0,1")
    for lx, ly in led:
        a, b = (lx, ly - 1), (lx, ly + 1)
        if not (f.walkable(*a) and f.walkable(*b) and f.walkable(lx, ly - 2)):
            continue
        st2 = walked(area, (lx, ly - 2))
        if tuple(st2.run.player) != (lx, ly - 2):
            continue
        fr, old_up, new_off, jump = walk(st2, [(lx, ly - 2), a, b] + ([(lx, ly + 2)] if f.walkable(lx, ly + 2) else []), area + " down a ledge")
        ok = True
        check(tuple(st2.run.player)[1] > ly, f"{area}: hopped the ledge at {(lx, ly)}")
        check(new_off <= 0.05, f"it comes down after you on your own path ({new_off:.2f} off it)")
        break
    if ok:
        break
check(ok, "a ledge to hop down in Johto")
print("##### %d failures" % len(fails))
