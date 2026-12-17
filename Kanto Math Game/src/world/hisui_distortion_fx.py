"""Hisui's space-time distortion, drawn from Legends: Arceus's own effect art (12-09, Jordan: "we should use it"; first
drawn 12-03 from his reference shots). The game's warp_area particle packs' textures are baked to
assets/graphics/hisui_fx/warp_<part>.png by dev/builders/hisui_warp_fx.py (which says which emitter each part is):

  outside - the dome: its surface two flowing noises (shell_a x shell_b) faded clear toward the crown (fade), its sheen
            two more (sheen_a, sheen_b) read through the game's rainbow ramp, all slowly drifting; the line round its
            foot in the ramp's colours, broken by a crawling flow (line); a soft glow up the middle (glow);
  inside  - the game's iridescent shell (inside) over the whole view, darker toward the edges, drifting;
  both    - motes in the ramp's colours (mote, grain), and the game's little lightning bits (spark) popping up mid-air,
            flickering a moment and fading.

Drawn over the map in both views (the live 3D scene and the flat map) from the map's own tile-to-screen function, so it
sits on the ground and scales with the view; everything is drawn at the view's own size (nothing stretched).
    draw(ds, screen, at)   the dungeon state, the screen, at(x, y) -> the tile's screen rect
"""
import math
import os
import random

import pygame

try:
    import numpy as np
except ImportError:   # (no numpy: the distortion isn't drawn)
    np = None

RADIUS = 7.0         # (tiles: the dome's reach on the ground)
RIFT_RADIUS = 2.6    # (a story's rift: a doorway)
MOTES = 26
FORCE_SPARK = False   # (checks / screenshots: always one spark showing)
_FX = {}             # spot -> its motes and sparks
_VIG = {}            # view size -> the inside tint
_TEX = {}            # part -> its texture (numpy, 0..1; the ramps RGB)
_SPR = {}            # (part, size, colour) -> a tinted sprite
N, K = 64, 28        # (the dome: steps round, bands foot to crown)


def _spots(ds):
    """The open distortions standing on this floor: (x, y, reach). A story's own rift too, in any region (an event's
    "rift": true - the mist between Paldea's two timelines, 12-17), smaller."""
    out = []
    for m in getattr(ds.run.floor, "movers", ()):
        p = m.payload if m.kind == "figure" and isinstance(m.payload, dict) else None
        ev = (p or {}).get("event")
        if isinstance(ev, dict) and (ev.get("world") == "hisui_distortions" or ev.get("rift")) and not getattr(m, "gone", False):
            out.append((m.x, m.y, RIFT_RADIUS if ev.get("rift") else RADIUS))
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


def _tex(ds, part):
    """A baked part as numpy: greys (h, w) 0..1, colours (h, w, 3) 0..255. None if it isn't there."""
    if part not in _TEX:
        try:
            img = pygame.image.load(os.path.join(ds.game.assets.assets_dir, "graphics", "hisui_fx", "warp_%s.png" % part))
            a = pygame.surfarray.array3d(img.convert_alpha() if pygame.display.get_surface() else img).swapaxes(0, 1).astype(np.float32)
            a = a if part.startswith(("ramp", "inside")) else a[..., 0] / 255.0
            if part.startswith(("shell", "sheen")) and a.shape[0] % 32 == 0 and a.shape[1] % 32 == 0:   # (on the dome's few
                h, w = a.shape                                                    #  dozen pieces: their broad shapes only, averaged
                a = a.reshape(32, h // 32, 32, w // 32).mean(axis=(1, 3))      #  to 32 x 32, so neighbours blend - no patchwork)
            _TEX[part] = a
        except (pygame.error, FileNotFoundError, ValueError):
            _TEX[part] = None
    return _TEX[part]


def _at(a, u, v):
    """Texture a at (u, v), wrapped, blended between its four nearest texels."""
    h, w = a.shape[:2]
    x, y = np.asarray(u, np.float64) * w - 0.5, np.asarray(v, np.float64) * h - 0.5
    x0, y0 = np.floor(x), np.floor(y)
    fx, fy = x - x0, y - y0
    x0, y0 = x0.astype(np.int64) % w, y0.astype(np.int64) % h
    x1, y1 = (x0 + 1) % w, (y0 + 1) % h
    if a.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    top = a[y0, x0] * (1 - fx) + a[y0, x1] * fx
    bot = a[y1, x0] * (1 - fx) + a[y1, x1] * fx
    return top * (1 - fy) + bot * fy


def _ramp(ds, x):
    """The game's rainbow (color0202) at x (wraps), as RGB."""
    r = _tex(ds, "ramp")
    return _at(r, x, 0.5)


def _sprite(ds, part, size, col, alpha):
    """A grey part as a sprite: its grey the alpha (x alpha), coloured col."""
    key = (part, size, col, alpha)
    s = _SPR.get(key)
    if s is None:
        g = _tex(ds, part)
        if g is None:
            return None
        img = pygame.Surface((g.shape[1], g.shape[0]), pygame.SRCALPHA)
        img.fill(col + (255,))
        pygame.surfarray.pixels_alpha(img)[:] = (g.T * alpha).astype(np.uint8)
        s = _SPR[key] = pygame.transform.smoothscale(img, (size, size)) if size != g.shape[0] else img
        if len(_SPR) > 600:
            _SPR.clear()
    return s


def _fx(key, RADIUS=RADIUS):
    st = _FX.get(key)
    if st is None:
        rng = random.Random(repr(key))
        st = _FX[key] = {"motes": [(rng.uniform(0, 2 * math.pi), math.sqrt(rng.random()) * RADIUS * 0.9,
                                    rng.uniform(0.4, RADIUS * 0.7), rng.uniform(0, 6.3), rng.random(), rng.random() < 0.3)
                                   for _ in range(MOTES)],
                         "sparks": [], "rng": random.Random()}
    return st


def _vignette(ds, size, t):
    """Inside: the game's iridescent shell (warp_inside) over the view, drifting, darker and stronger at the rim."""
    w, h = size
    v = _VIG.get(size)
    if v is None:
        mask = pygame.Surface(size, pygame.SRCALPHA)
        mask.fill((70, 60, 90, 200))   # (the rim: dark, strong)
        steps = 40
        for i in range(steps):   # (toward the middle: brighter, fainter)
            k = (i + 1) / steps
            r = pygame.Rect(0, 0, int(w * 1.5 * (1 - 0.72 * k)), int(h * 1.5 * (1 - 0.72 * k)))
            r.center = (w // 2, h // 2)
            e = k ** 1.4
            pygame.draw.ellipse(mask, (int(70 + 185 * e), int(60 + 195 * e), int(90 + 165 * e), int(200 - 150 * e)), r)
        tile = None
        a = _tex(ds, "inside")
        if a is not None:
            src = pygame.surfarray.make_surface(a.swapaxes(0, 1).astype(np.uint8))
            tile = pygame.transform.smoothscale(src, (max(w, h), max(w, h)))
        v = _VIG[size] = (mask, tile, pygame.Surface(size, pygame.SRCALPHA))
    mask, tile, out = v
    if tile is None:
        return mask
    tw = tile.get_width()
    ox, oy = int(t * 9) % tw, int(t * 5) % tw   # (it drifts)
    out.fill((0, 0, 0, 255))
    for dx in (0, tw):
        for dy in (0, tw):
            out.blit(tile, (dx - ox, dy - oy))
    out.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return out


def draw(ds, screen, at):
    try:   # (the walked map's per-frame Hisui hook: outbreaks on the map, the distortions' clock - src/world/hisui_field.py)
        from src.world import hisui_field
        hisui_field.tick(ds)
    except Exception:
        pass
    try:
        _draw(ds, screen, at)
    except Exception:   # (a look only: never stops the game)
        pass
    try:
        if str(ds.game.story_manager.get_current_region() or "").upper() == "HISUI":
            from src.world import hisui_temper
            hisui_temper.draw(ds, screen, at)   # (your HP while it's down: G10b)
            from src.world import hisui_field_acts
            hisui_field_acts.draw(ds, screen, at)   # (the sleeping ones' "z z": G11b)
    except Exception:
        pass


def _draw(ds, screen, at):
    if np is None:
        return
    try:
        spots = _spots(ds)
    except Exception:
        return
    if not spots or _tex(ds, "ramp") is None:
        return
    view = screen.get_clip() or screen.get_rect()
    _seen, _at0 = {}, at

    def at(x, y):   # (each tile's place on the screen worked out once a frame: the live view's is a camera sum each time)
        k = (x, y)
        r = _seen.get(k)
        if r is None:
            r = _seen[k] = _at0(x, y)
        return r
    now = pygame.time.get_ticks()
    t = now / 1000.0
    px, py = ds.run.player
    layer = pygame.Surface(view.size, pygame.SRCALPHA)
    SOFT = 4   # (the dome drawn at a quarter of the view's size, then smoothed up: soft, no hard steps between its pieces)
    dl = pygame.Surface((max(1, view.w // SOFT), max(1, view.h // SOFT)), pygame.SRCALPHA)
    ox, oy = view.x, view.y
    inside = False
    U = (np.arange(N) + 0.5) / N
    V = (np.arange(K) + 0.5) / K
    UU, VV = np.meshgrid(U, V)
    phi = (math.pi / 2) * VV
    # (the surface: shell_a x shell_b, clear toward the crown by the game's fade mask; the sheen: sheen_a, sheen_b through
    #  the rainbow ramp - dome_omote_mult / dome_omote_mult_04_re)
    shell = np.clip(_at(_tex(ds, "shell_a"), UU + t * 0.01, VV * 0.7 - t * 0.03)
                    * _at(_tex(ds, "shell_b"), UU * 1.5 - t * 0.015, VV * 0.9 + t * 0.02) * 2.2, 0, 1)
    fade = _at(_tex(ds, "fade"), 0.5 + 0.49 * np.cos(phi), 0.5) ** 0.8
    # (the ramp is the whole rainbow: its pink-violet-blue third, as the game's dome shows, shifting with the sheen)
    hue = 0.93 + 0.42 * (_at(_tex(ds, "sheen_a"), UU - t * 0.02, VV * 0.8 + t * 0.02) * 0.6
                         + _at(_tex(ds, "sheen_b"), UU * 2 + t * 0.01, VV - t * 0.03) * 0.4) + VV * 0.12
    cols = _ramp(ds, hue)
    cols = cols + (255 - cols) * (0.1 + 0.25 * shell)[..., None]   # (a little pale: a soap bubble's colours)
    line = _at(_tex(ds, "line"), U * 6 - t * 0.25, np.full_like(U, 0.5))
    lcol = _ramp(ds, 0.93 + 0.42 * ((U * 2 + t * 0.05) % 1.0))
    for cx, cy, RADIUS in spots:
        st = _fx((ds.area_key, cx, cy), RADIUS)
        ppt = _ppt(at, cx, cy)
        here = math.hypot(px - cx, py - cy) <= RADIUS
        inside = inside or here
        rings = []
        for k in range(K + 1):   # (latitudes: foot to crown)
            ph = (math.pi / 2) * k / K
            r, up = RADIUS * math.cos(ph), RADIUS * 0.75 * math.sin(ph)
            rings.append([(x - ox, y - oy) for x, y in (_point(at, cx, cy, max(r, 0.05), 2 * math.pi * i / N, up, ppt) for i in range(N + 1))])
        if any(x < -500 or y < -500 for ring in rings for x, y in ring):   # (part of it behind the live camera: skip the
            continue                                                          #  dome this frame rather than draw it wrong)
        top = 22 if here else 165   # (faint from inside: you look through it, the shell over the view does the rest)
        alpha = (top * fade * (0.3 + 0.7 * shell)).astype(np.int64)
        for k in range(K):
            r0, r1 = rings[k], rings[k + 1]
            for i in range(N):
                a = int(alpha[k, i])
                if a > 3:
                    c = cols[k, i]
                    pygame.draw.polygon(dl, (int(c[0]), int(c[1]), int(c[2]), a),
                                        [(q[0] / SOFT, q[1] / SOFT) for q in (r0[i], r0[i + 1], r1[i + 1], r1[i])])
        # (the glow up its middle: ue_base01_ybill)
        gx, gy = _ground(at, cx + 0.5, cy + 0.5)
        gh, gw = int(RADIUS * 0.75 * ppt), int(ppt * 2.6)
        if 8 < gh < 4000 and gw > 4:
            g = _sprite(ds, "glow", 64, (255, 160, 235), 40 if here else 75)
            if g is not None:
                layer.blit(pygame.transform.smoothscale(g, (gw, gh)), (int(gx - gw / 2 - ox), int(gy - gh - oy)))
        # (the line round its foot: the ramp's colours, broken by a crawling flow - "line")
        foot, lw = rings[0], max(2, int(ppt / 9))
        for i in range(N):
            lv = float(line[i])
            if lv > 0.35:
                c = lcol[i]
                a = int(min(255, 330 * (lv - 0.35) / 0.65)) if not here else int(min(160, 220 * (lv - 0.35) / 0.65))
                pygame.draw.line(layer, (int(c[0]), int(c[1]), int(c[2]), a), foot[i], foot[i + 1], lw)
                pygame.draw.line(layer, (255, 255, 255, a), foot[i], foot[i + 1], max(1, lw // 3))
        # (motes: the game's soft dots and little rings, each in the ramp's colours - grain / tri_color_grain_ring)
        for ang, rad, h, ph, hue0, ring in st["motes"]:
            aa = ang + 0.12 * t
            x, y = _point(at, cx, cy, rad, aa, h + 0.35 * math.sin(t * 0.9 + ph), ppt)
            c = _ramp(ds, 0.93 + 0.42 * ((hue0 + t * 0.05) % 1.0))
            c = tuple(min(255, int(v + (255 - v) * 0.4)) // 16 * 16 for v in c[:3])
            sz = max(4, int(ppt * (0.16 if ring else 0.4)) // 2 * 2)
            m = _sprite(ds, "grain" if ring else "mote", sz, c, 200 if ring else 255)
            if m is not None:
                layer.blit(m, (int(x - ox - sz / 2), int(y - oy - sz / 2)))
        # (the little lightning bits: the game's own (tubu03_kami / thunder0201), popping up mid-air, flickering, fading)
        rng, sparks = st["rng"], st["sparks"]
        if (rng.random() < (0.2 if here else 0.12) and len(sparks) < 6) or (FORCE_SPARK and not sparks):
            sparks.append({"ang": rng.uniform(0, 6.3), "rad": math.sqrt(rng.random()) * RADIUS * 0.8,
                           "h": rng.uniform(0.6, RADIUS * 0.6), "born": now, "life": rng.randint(350, 700), "cell": None, "turn": 0})
        spk = _tex(ds, "spark")
        for s in list(sparks):
            age = now - s["born"]
            if age > s["life"]:
                sparks.remove(s)
                continue
            if spk is None:
                continue
            if s["cell"] is None:   # (one of the sheet's bolts: its row, played across its four frames)
                s["cell"], s["turn"] = rng.randrange(4), rng.choice((0, 90, 180, 270))
            col = min(3, age * 4 // s["life"])
            fade_s = 1.0 - age / s["life"]
            fade_s = max(fade_s, 0.85) if FORCE_SPARK else fade_s
            x, y = _point(at, cx, cy, s["rad"], s["ang"], s["h"], ppt)
            sz = max(16, int(ppt * 2.2))
            for tint, a0, grow in (((170, 90, 255), 150, 1.25), ((245, 225, 255), 255, 1.0)):   # (a violet glow, the bolt)
                sh = _sprite(ds, "spark", 256, tint, a0)
                if sh is None:
                    continue
                q = sh.get_width() // 4
                piece = sh.subsurface((col * q, s["cell"] * q, q, q))
                n_ = int(sz * grow)
                piece = pygame.transform.rotate(pygame.transform.smoothscale(piece, (n_, n_)), s["turn"])
                if grow > 1:
                    piece = pygame.transform.smoothscale(pygame.transform.smoothscale(piece, (max(1, n_ // 6), max(1, n_ // 6))), (n_, n_))
                piece.set_alpha(int(255 * fade_s))
                for _ in range(2):   # (twice: bright)
                    layer.blit(piece, (int(x - ox - n_ / 2), int(y - oy - n_ / 2)))
    if inside:   # (in the distortion: the game's shell over the whole view)
        screen.blit(_vignette(ds, view.size, t), view.topleft)
    screen.blit(pygame.transform.smoothscale(dl, view.size), view.topleft)
    screen.blit(layer, view.topleft)
