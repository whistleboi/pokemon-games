"""Hisui's space-time distortion, drawn (12-03; the look from Jordan's reference shots of Legends: Arceus - PLA's own is a
shader effect with no picture to lift):

  outside - a big see-through dome over the spot, a soft rainbow sheen (pink and magenta at the foot, orange, blue at the
            top) and a bright white dashed ring where it meets the ground;
  inside  - the view tinted purple, darker toward the edges;
  both    - small blue and purple motes drifting in the air, and short jagged purple-white sparks that pop up mid-air,
            wriggle about for a moment and fade (not cloud-to-ground strikes).

Drawn over the map in both views (the live 3D scene and the flat map) from the map's own tile-to-screen function, so it
sits on the ground and scales with the view; everything is drawn at the view's own size (nothing stretched).
    draw(ds, screen, at)   the dungeon state, the screen, at(x, y) -> the tile's screen rect
"""
import math
import random

import pygame

RADIUS = 7.0         # (tiles: the dome's reach on the ground)
BANDS = ((255, 60, 170), (255, 80, 140), (255, 140, 90), (240, 120, 200), (140, 130, 255), (90, 180, 255))
MOTES = 26
FORCE_SPARK = False   # (checks / screenshots: always one spark showing)
_FX = {}             # spot -> its motes and sparks
_VIG = {}            # view size -> the inside tint


def _spots(ds):
    """The open distortions standing on this floor: their tiles."""
    out = []
    for m in getattr(ds.run.floor, "movers", ()):
        p = m.payload if m.kind == "figure" and isinstance(m.payload, dict) else None
        ev = (p or {}).get("event")
        if isinstance(ev, dict) and ev.get("world") == "hisui_distortions" and not getattr(m, "gone", False):
            out.append((m.x, m.y))
    return out


def _ppt(at, x, y):
    """Screen px per tile round (x, y): how far one tile across reaches there (perspective in the live view)."""
    a, b = at(int(x), int(y)), at(int(x) + 1, int(y))
    return max(4.0, math.hypot(b.centerx - a.centerx, b.centery - a.centery))


def _ground(at, x, y):
    """A ground point (fractional tiles) on the screen: between the tiles' feet."""
    ix, iy = int(math.floor(x)), int(math.floor(y))
    fx, fy = x - ix, y - iy
    r00, r10, r01 = at(ix, iy), at(ix + 1, iy), at(ix, iy + 1)
    bx = r00.centerx + (r10.centerx - r00.centerx) * fx + (r01.centerx - r00.centerx) * fy
    by = r00.bottom + (r10.bottom - r00.bottom) * fx + (r01.bottom - r00.bottom) * fy
    return bx, by


def _point(at, cx, cy, r, ang, up, ppt):
    gx, gy = _ground(at, cx + 0.5 + r * math.cos(ang), cy + 0.5 + r * math.sin(ang))
    return gx, gy - up * ppt


def _fx(key):
    st = _FX.get(key)
    if st is None:
        rng = random.Random(repr(key))
        st = _FX[key] = {"motes": [(rng.uniform(0, 2 * math.pi), math.sqrt(rng.random()) * RADIUS * 0.9,
                                    rng.uniform(0.4, RADIUS * 0.7), rng.uniform(0, 6.3), rng.choice(((90, 170, 255), (170, 110, 255), (120, 230, 255))))
                                   for _ in range(MOTES)],
                         "sparks": [], "rng": random.Random()}
    return st


def _vignette(size):
    v = _VIG.get(size)
    if v is None:
        w, h = size
        v = pygame.Surface(size, pygame.SRCALPHA)
        v.fill((20, 0, 40, 190))   # (the rim: deep violet, almost dark - Jordan's third shot)
        steps = 40
        for i in range(steps):   # (toward the middle: ellipses of falling darkness and alpha, each replacing the one
            k = (i + 1) / steps  #  outside it - a smooth fall, drawn at the view's own size)
            r = pygame.Rect(0, 0, int(w * 1.5 * (1 - 0.72 * k)), int(h * 1.5 * (1 - 0.72 * k)))
            r.center = (w // 2, h // 2)
            e = k ** 1.4
            col = (int(20 + 60 * e), int(0 + 18 * e), int(40 + 90 * e), int(190 - 140 * e))
            pygame.draw.ellipse(v, col, r)
        _VIG[size] = v
    return v


def _bolt(rng, x, y, ppt):
    """A short jagged spark: 5-7 kinks, about a tile long, any way round."""
    pts, ang = [(x, y)], rng.uniform(0, 2 * math.pi)
    for _ in range(rng.randint(5, 7)):
        ang += rng.uniform(-1.4, 1.4)
        step = rng.uniform(0.4, 0.8) * ppt
        x, y = x + math.cos(ang) * step, y + math.sin(ang) * step
        pts.append((x, y))
    return pts


def draw(ds, screen, at):
    try:
        _draw(ds, screen, at)
    except Exception:   # (a look only: never stops the game)
        pass


def _draw(ds, screen, at):
    try:
        if str(ds.game.story_manager.get_current_region() or "").upper() != "HISUI":
            return
        spots = _spots(ds)
    except Exception:
        return
    if not spots:
        return
    view = screen.get_clip() or screen.get_rect()
    now = pygame.time.get_ticks()
    px, py = ds.run.player
    layer = pygame.Surface(view.size, pygame.SRCALPHA)
    ox, oy = view.x, view.y
    inside = False
    for cx, cy in spots:
        st = _fx((ds.area_key, cx, cy))
        ppt = _ppt(at, cx, cy)
        here = math.hypot(px - cx, py - cy) <= RADIUS
        inside = inside or here
        n = 48
        K = 30   # (many thin latitudes, each its colour blended from BANDS: a soap bubble's sheen, no hard rings)
        rings = []
        for k in range(K + 1):   # (latitudes: foot to crown)
            phi = (math.pi / 2) * k / K
            r, up = RADIUS * math.cos(phi), RADIUS * 0.75 * math.sin(phi)
            rings.append([(x - ox, y - oy) for x, y in (_point(at, cx, cy, max(r, 0.05), 2 * math.pi * i / n, up, ppt) for i in range(n))])
        if any(x < -500 or y < -500 for ring in rings for x, y in ring):   # (part of it behind the live camera: skip the
            continue                                                          #  dome this frame rather than draw it wrong)
        top = 45 if here else 80   # (fainter from inside: you look through it)
        for k in range(K):   # (the sheen: strong colour at the rim, fading to almost clear over the crown)
            f = (k / K) ** 0.55 * (len(BANDS) - 1)   # (the colours turn early: pink at the foot, orange, then blue)
            i0 = int(f)
            c0, c1 = BANDS[i0], BANDS[min(i0 + 1, len(BANDS) - 1)]
            col = tuple(int(c0[j] + (c1[j] - c0[j]) * (f - i0)) for j in range(3))
            a = int(6 + top * (1 - k / K) ** 2.0)
            pygame.draw.polygon(layer, col + (a,), rings[k] + rings[k + 1][::-1])
        pygame.draw.lines(layer, (255, 200, 240, 90 if here else 150), True, rings[0], max(2, int(ppt / 8)))   # (the rim's glow)
        foot = rings[0]   # (the bright dashed ring on the ground, crawling slowly round)
        shift = (now // 90) % 4
        for i in range(n):
            if (i + shift) % 4 < 2:
                p0, p1 = foot[i], foot[(i + 1) % n]
                pygame.draw.line(layer, (200, 240, 255, 200), p0, p1, max(2, int(ppt / 10)))
                pygame.draw.line(layer, (255, 255, 255, 255), p0, p1, max(1, int(ppt / 22)))
        t = now / 1000.0
        for ang, rad, h, ph, col in st["motes"]:   # (motes drifting: a slow circle and a bob)
            aa = ang + 0.12 * t
            x, y = _point(at, cx, cy, rad, aa, h + 0.35 * math.sin(t * 0.9 + ph), ppt)
            rr = max(2, int(ppt / 9))
            pygame.draw.circle(layer, col + (60,), (int(x - ox), int(y - oy)), rr * 3)
            pygame.draw.circle(layer, col + (200,), (int(x - ox), int(y - oy)), rr)
            pygame.draw.circle(layer, (240, 248, 255, 255), (int(x - ox), int(y - oy)), max(1, rr // 2))
        rng, sparks = st["rng"], st["sparks"]
        if (rng.random() < 0.12 and len(sparks) < 5) or (FORCE_SPARK and not sparks):   # (a spark pops up somewhere mid-air in the dome)
            sparks.append({"ang": rng.uniform(0, 6.3), "rad": math.sqrt(rng.random()) * RADIUS * 0.8,
                           "h": rng.uniform(0.6, RADIUS * 0.6), "born": now, "life": rng.randint(350, 700), "pts": None, "at": 0})
        for s in list(sparks):
            age = now - s["born"]
            if age > s["life"]:
                sparks.remove(s)
                continue
            x, y = _point(at, cx, cy, s["rad"], s["ang"], s["h"], ppt)
            if s["pts"] is None or now - s["at"] > 70:   # (it wriggles: a new jag every few frames, drifting a little)
                s["pts"], s["at"] = _bolt(rng, x - ox, y - oy, ppt), now
                s["ang"] += rng.uniform(-0.05, 0.05)
                s["h"] += rng.uniform(-0.15, 0.15)
            fade = 1.0 - age / s["life"]
            fade = max(fade, 0.85) if FORCE_SPARK else fade
            mx, my = s["pts"][len(s["pts"]) // 2]
            for gi in range(4):   # (its glow: soft, rings of falling alpha)
                pygame.draw.circle(layer, (180, 100, 255, int((22 + 14 * gi) * fade)), (int(mx), int(my)), int(ppt * (1.1 - 0.22 * gi)))
            pygame.draw.lines(layer, (160, 70, 255, int(200 * fade)), False, s["pts"], max(9, int(ppt / 2.5)))
            pygame.draw.lines(layer, (225, 170, 255, int(255 * fade)), False, s["pts"], max(5, int(ppt / 5)))
            pygame.draw.lines(layer, (255, 255, 255, int(255 * fade)), False, s["pts"], max(3, int(ppt / 8)))
    if inside:   # (in the distortion: the whole view purple, darker at the edges)
        screen.blit(_vignette(view.size), view.topleft)
    screen.blit(layer, view.topleft)
