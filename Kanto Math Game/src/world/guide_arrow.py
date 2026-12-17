# [REF: Journal - the guide arrow]
"""The way to go, when you ask (Jordan, 12-16: "an animated arrow that travels from the player in the direction of the
marker... fade as it travels away, and activated by a button", with no marker on the tile itself).

Q, ZR on a controller, or the arrow button on the Journal's card: one gold arrow runs along the ground from your feet
the way you'd walk to the tracked mission's next stop, and fades out as it goes. Nothing is drawn till you ask.

Where to go is still _guide_spot's answer (dungeon.py, walk_town.py); the way there is the one its search found (_trail).
In the live 3D views the arrow lies on the ground in the scene: they give at() a "ground" (live_ground below)."""
import math

import pygame

REACH = 9.0          # (tiles it runs before it's gone)
RUN_MS = 1500        # (how long that takes)
TAIL = 2.6           # (tiles of light behind it)
GOLD, PALE, DARK = (255, 206, 48), (255, 246, 196), (58, 38, 8)
HEAD = ((0.78, 0.0), (-0.12, 0.52), (0.08, 0.0), (-0.12, -0.52))   # (tiles: ahead, to the side)
WIDE = (52, 130)     # (px: its smallest and largest on screen)
KEY = pygame.K_q


def _here(state):
    run = getattr(state, "run", None)
    return (state.area_key, run.index if run is not None else getattr(state, "room", None))


def _me(state):
    run = getattr(state, "run", None)
    return tuple(run.player if run is not None else state.player)


def _walkable(state):
    """tile -> can you stand there now."""
    run = getattr(state, "run", None)
    if run is not None:
        f = run.floor
        stood = {(m.x, m.y) for m in f.movers if m.kind not in ("trainer", "wild")}
        return lambda t: f.walkable(*t) and t not in stood and t not in f.exits
    people = state._people()
    return lambda t: t not in people and t not in state.doors and t not in state.exits and state._open(t, people)


def _step_ok(state, ok):
    """(a, b) side by side -> can you step from one onto the other (no wall, no drop between levels)."""
    edges = [f for f in (getattr(state, "_level_edge", None), getattr(state, "_height_edge", None)) if f]
    return lambda a, b: ok(b) and not any(f(a, b) for f in edges)


def _found(state, me, goal):
    """The way _guide_spot's search found, from where you stand to goal: its tiles, or () (another search's, or old)."""
    way = list(getattr(state, "_trail", None) or ())
    if getattr(state, "_trail_at", None) != _here(state) or goal not in way:
        return []
    way = way[:way.index(goal) + 1]
    return way[way.index(me):] if me in way else way


def _walk(step, me, goals, most=12000):
    """The shortest walk from me to the nearest of goals, looked for close by only (a big map isn't searched), or []."""
    from collections import deque
    prev, q = {me: None}, deque([me])
    while q and len(prev) < most:
        cur = q.popleft()
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            n = (cur[0] + dx, cur[1] + dy)
            if n in prev or not (n in goals or step(cur, n)):
                continue
            prev[n] = cur
            if n in goals:
                out = [n]
                while prev[out[-1]] is not None:
                    out.append(prev[out[-1]])
                return out[::-1]
            q.append(n)
    return []


def _clear(step, a, b):
    """Is the straight line from a to b open ground all the way (so the arrow can cut the corner)?"""
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 3) or 1
    last = a
    for i in range(1, n + 1):
        t = (math.floor(a[0] + (b[0] - a[0]) * i / n + 0.5), math.floor(a[1] + (b[1] - a[1]) * i / n + 0.5))
        if t == last:
            continue
        if t[0] != last[0] and t[1] != last[1]:   # (past a corner: both tiles beside it open too)
            if not all(step(last, c) and step(c, t) for c in ((t[0], last[1]), (last[0], t[1]))):
                return False
        elif not step(last, t):
            return False
        last = t
    return True


def _straighten(step, way, far):
    """A walk tile by tile, as a person walks it: straight across open ground, round what's in the way."""
    out, i = [way[0]], 0
    way = way[:int(far * 3) + 2]
    while i < len(way) - 1:
        j = next((j for j in range(len(way) - 1, i + 1, -1) if _clear(step, way[i], way[j])), i + 1)
        out.append(way[j])
        i = j
    return out


def path(state, goal):
    """The points (tiles) the arrow runs through toward goal, from your feet."""
    me, goal = _me(state), tuple(goal)
    if goal == me:
        return [me, (me[0], me[1] + 1)]
    step = _step_ok(state, _walkable(state))
    way = _found(state, me, goal)
    if not way or way[0] != me:
        near = _walk(step, me, set(way) | {goal})
        way = near + (way[way.index(near[-1]) + 1:] if near and near[-1] in way else [])
    if not way:   # (no way found close by: straight toward it, over whatever's there)
        return [me, goal]
    return _straighten(step, way, REACH)


def send(state, *found):
    """Off it goes (or a line saying why not) -> the arrow, or None. (found: where to, if it's been looked up already)"""
    from src.world import guide
    hit = found[0] if found else state._guide_spot()
    if not hit:
        if hasattr(state, "flash"):
            state.flash("There's no way to point from here." if guide.tracked_mission(state.game) else "No Journal page is tracked.")
        return None
    pts = path(state, hit[0])
    state._guide_arrow = {"at": _here(state), "t0": None, "pts": pts, "len": _length(pts), "label": hit[1], "goal": tuple(hit[0])}
    if len(pts) == 2 and not _clear(_step_ok(state, _walkable(state)), *pts) and _length(pts) > 1.5:
        state._guide_arrow["level"] = pts[0]   # (over rock or roofs: at your own feet's height, not up on them)
    return state._guide_arrow


def _length(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def _along(pts, d):
    """(x, y), (the way it points) at d tiles along pts."""
    for a, b in zip(pts, pts[1:]):
        n = math.dist(a, b)
        if d <= n or b is pts[-1]:
            k = d / n if n else 0.0
            return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), ((b[0] - a[0]) / (n or 1), (b[1] - a[1]) / (n or 1))
        d -= n
    return pts[-1], (0, 1)


def _heading(pts, d):
    """The way it points at d, eased round the corners."""
    vx = vy = 0.0
    for o in (-0.5, -0.25, 0.0, 0.25, 0.5):
        _p, w = _along(pts, max(0.0, d + o))
        vx, vy = vx + w[0], vy + w[1]
    n = math.hypot(vx, vy)
    return (vx / n, vy / n) if n > 0.01 else _along(pts, d)[1]


def live_ground(sc, size, cam, h, view):
    """The live 3D view's ground(x, y, a, b, k): where the point (x, y) (tiles, a tile's middle whole) lands on screen, lying
    at the height between tiles a and b (k of the way), or None behind the camera."""
    def ground(x, y, a, b, k):
        up = h(*a) * (1 - k) + h(*b) * k
        dz = (sc.wz(*a) - a[1]) * (1 - k) + (sc.wz(*b) - b[1]) * k
        p = sc.project(size, cam, (x + 0.5, up + 0.06, y + dz + 0.55))
        return None if p is None else (view.x + p[0], view.y + p[1])
    return ground


def _flat_ground(at):
    def ground(x, y, a, b, k):
        (ax, ay), (bx, by), w = at(a).center, at(b).center, at(a).w
        return ((ax + (x - a[0]) * w) * (1 - k) + (bx + (x - b[0]) * w) * k, (ay + (y - a[1]) * w) * (1 - k) + (by + (y - b[1]) * w) * k)
    return ground


def _spot(ground, pts, d, ahead=0.0, side=0.0, way=None):
    """On screen: a point ahead / to the side of d tiles along the way."""
    (x, y), w = _along(pts, d)
    way = way or w
    t = lambda p: (math.floor(p[0] + 0.5), math.floor(p[1] + 0.5))
    lo = math.floor(d)
    a, b = t(_along(pts, lo)[0]), t(_along(pts, lo + 1)[0])   # (the ground's height eased from tile to tile)
    return ground(x + way[0] * ahead - way[1] * side, y + way[1] * ahead + way[0] * side, a, b, min(1.0, d - lo))


def _poly(screen, pts, color, alpha):
    """A see-through shape with smooth edges."""
    if len(pts) < 3 or any(p is None for p in pts) or alpha < 4:
        return
    x0, y0 = math.floor(min(p[0] for p in pts)) - 2, math.floor(min(p[1] for p in pts)) - 2
    w, h = math.ceil(max(p[0] for p in pts)) + 3 - x0, math.ceil(max(p[1] for p in pts)) + 3 - y0
    if w > 900 or h > 900 or not screen.get_clip().colliderect((x0, y0, w, h)):
        return
    s = pygame.Surface((w * 2, h * 2), pygame.SRCALPHA)
    s.fill((*color, 0))
    pygame.draw.polygon(s, (*color, int(min(255, alpha))), [((x - x0) * 2, (y - y0) * 2) for x, y in pts])
    screen.blit(pygame.transform.smoothscale(s, (w, h)), (x0, y0))


def _room(view, ground, pts, far):
    """How far it runs before it would leave the picture (toward the camera, a long road only shows its first tiles)."""
    d, box = 1.0, view.inflate(-50, -50)
    while d < far:
        p = _spot(ground, pts, d + 0.5)
        if p is None or not box.collidepoint(p):
            break
        d += 0.5
    return min(d, far)


def draw(state, screen, at):
    """The arrow, while one is running. at(tile) -> its rect on screen (at.ground: the live view's own)."""
    a = getattr(state, "_guide_arrow", None)
    if not a:
        return
    now = pygame.time.get_ticks()
    if a["at"] != _here(state):   # (through a door, up the stairs)
        state._guide_arrow = None
        return
    ground = getattr(at, "ground", None) or _flat_ground(at)
    if a.get("level"):
        _own, _me_at = ground, a["level"]
        ground = lambda x, y, p, q, k: _own(x, y, _me_at, _me_at, 0.0)
    pts = a["pts"]
    if a["t0"] is None:
        a["t0"], a["far"] = now, _room(state._view(), ground, pts, min(REACH, max(1.0, a["len"] - 0.5)))
    k = (now - a["t0"]) / RUN_MS
    if k >= 1:
        state._guide_arrow = None
        return
    d = 0.4 + (a["far"] - 0.4) * (1 - (1 - k) ** 1.6)
    fade = min(1.0, k / 0.08) * min(1.0, (1 - k) / 0.6)
    way = _heading(pts, d)
    wings = [_spot(ground, pts, d, ahead=f, side=s, way=way) for f, s in (HEAD[0], HEAD[1], HEAD[3])]
    wide = max(math.dist(p, q) for p in wings for q in wings) if None not in wings else 60   # (far off it would be a speck, by the
    big = min(WIDE[1], max(WIDE[0], wide)) / max(wide, 1)                                     #  camera a wall of gold: kept between)
    big = min(3.0, big)
    n = 12   # (the light behind it: along the way it came, thinner and fainter to nothing)
    back = min(TAIL, d)
    edge = [(_spot(ground, pts, d - back * i / n, side=0.2 * big * (1 - i / n)), _spot(ground, pts, d - back * i / n, side=-0.2 * big * (1 - i / n)))
            for i in range(n + 1)]
    for i in range(n):
        _poly(screen, [edge[i][0], edge[i + 1][0], edge[i + 1][1], edge[i][1]], GOLD, 190 * fade * (1 - i / n))
    for grow, color, alpha in ((1.28, DARK, 170), (1.0, GOLD, 255), (0.5, PALE, 235)):
        _poly(screen, [_spot(ground, pts, d, ahead=big * (f * grow + (0.06 if grow < 1 else -0.06 * (grow > 1))), side=big * s * grow, way=way) for f, s in HEAD], color, alpha * fade)
    mid = _spot(ground, pts, d)
    if mid is not None and a["label"] and a["label"] != "Here":   # (where it leads: "Route 3", "Stairs", a name)
        tag = state.game.assets.fonts["caption"].render(str(a["label"]), True, (255, 255, 255))
        pill = tag.get_rect(midbottom=(round(mid[0]), round(mid[1]) - 40)).inflate(14, 6)
        s = pygame.Surface(pill.size, pygame.SRCALPHA)
        pygame.draw.rect(s, (30, 36, 58), s.get_rect(), border_radius=8)
        pygame.draw.rect(s, GOLD, s.get_rect(), 2, border_radius=8)
        s.blit(tag, tag.get_rect(center=s.get_rect().center))
        s.set_alpha(int(255 * fade))
        screen.blit(s, pill)


# ---------------------------------------------------------------- its button, on the Journal's card
def button(state):
    """The button's place on the Journal's card (its top right corner), or None."""
    r = state._journal_rect() if hasattr(state, "_guide_spot") else None
    return pygame.Rect(r.right - 46, r.y - 2, 44, 34) if r else None


def draw_button(state, screen):
    r = button(state)
    if r is None:
        return
    b = r.inflate(-6, -6)
    over = r.collidepoint(pygame.mouse.get_pos())
    pygame.draw.rect(screen, (70, 84, 128) if over else (44, 54, 88), b, border_radius=8)
    pygame.draw.rect(screen, GOLD, b, 2, border_radius=8)
    cx, cy = b.center
    pygame.draw.polygon(screen, GOLD, [(cx, cy - 9), (cx + 9, cy + 8), (cx, cy + 4), (cx - 9, cy + 8)])


def event(state, e):
    """Q, or a tap on the button. True: used."""
    from src.world import guide_look   # (the way worked out as you walk: no wait at the press, 12-17)
    if e.type == pygame.KEYDOWN and e.key == KEY:
        guide_look.ask(state)
        return True
    if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
        r = button(state)
        if r is not None and r.collidepoint(e.pos):
            guide_look.ask(state)
            return True
    return False
