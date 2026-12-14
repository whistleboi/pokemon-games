"""Animated scenery on the walked maps (Jordan 12-13: "water and grass as the player walks through").

Tall grass, every region: standing in it, the grass hides your legs (the lower part of your figure left out along a
ragged line of blades, so the map's own grass shows through, flat or in the live 3D scene); each step into it throws up
a burst of leaves on that tile - FireRed's leaves (gen3_grass) in the Gen 3 regions, the DS grass shake (radar_rustle)
everywhere else, the frames the Poke Radar and the ambushes use (src/world/ambush.py).

Water, every region: surfing, each stroke leaves a ring of ripples where you were (the wake); stepping into a puddle
splashes it (the same ripple frames: FireRed's in the Gen 3 regions, Platinum's elsewhere); and on the flat maps, whose
water is one still picture, light glints drift over the surf (the live 3D scenes keep their own water).

Both walkers call it: WalkTownState (towns) and DungeonState (routes, caves) -
  stepped(ws)                 when you have just stepped onto a new tile,
  grass_hide(ws, img)         on your figure before it is drawn,
  draw(ws, screen, at)        before the figures (flat), at(x, y) -> the tile's screen Rect,
  live_sprites(...)           the same bursts in the live 3D scene.
"""
import weakref

import pygame

HIDE = 0.30          # (how much of the figure's height the grass hides: its legs)
BLADE = 3            # (the blades' ragged edge, in pixels up and down)
FRAME_MS = 90        # (each frame of the leaf burst)
MAX_BURSTS = 10
GLINT_MS = 2400      # (one glint's drift across its tile and back out of sight)

_CUT = weakref.WeakKeyDictionary()   # (figure -> its in-grass copy: one texture per pose, not one a frame)


def _town(ws):
    return not hasattr(ws, "run")


def _player(ws):
    return tuple(ws.player) if _town(ws) else tuple(ws.run.player)


def _key(ws):
    return (getattr(ws, "area_key", None), getattr(ws, "room", None) if _town(ws) else getattr(ws.run, "index", None))


def is_grass(ws, t):
    """Tall grass on tile t of the map you're on."""
    x, y = t
    try:
        if _town(ws):
            g = ws.grid
            return 0 <= y < len(g) and 0 <= x < len(g[y]) and g[y][x] == '"'
        from src.dungeon import core
        f = ws.run.floor
        return 0 <= x < f.w and 0 <= y < f.h and f.tile(x, y) == core.GRASS
    except Exception:
        return False


def is_surf(ws, t):
    """Water you surf on, tile t."""
    x, y = t
    try:
        if _town(ws):
            r = ws.rows
            return 0 <= y < len(r) and 0 <= x < len(r[y]) and r[y][x] == "o"
        return bool(ws._on_surf(tuple(t)))
    except Exception:
        return False


def _puddles(ws):
    """The map's puddles you walk through (its "_puddles", Sinnoh's rainy routes): a set, kept per map."""
    st = getattr(ws, "_sc_wet", None)
    if st is not None and st[0] == _key(ws):
        return st[1]
    try:
        if _town(ws):
            m = ws.town_map
            m = (m.get("rooms") or {}).get(ws.room) if getattr(ws, "room", None) else m
            roofs = (m or {}).get("roofs") or {}
        else:
            a = ws.run.recipe.get("art") or {}
            roofs = ((a["floors"][ws.run.index] if a.get("floors") else a) or {}).get("roofs") or a.get("roofs") or {}
        wet = {tuple(t) for t in roofs.get("_puddles", [])}
    except Exception:
        wet = set()
    ws._sc_wet = (_key(ws), wet)
    return wet


def in_grass(ws):
    """Your legs are in the grass now: standing in it, or past halfway through a step into it (or not yet halfway out)."""
    here = _player(ws)
    anim = getattr(ws, "anim", 0) or 0
    if anim <= 0:
        return is_grass(ws, here)
    half = getattr(ws, "_sc_half", 0) or 0
    return is_grass(ws, here) if anim <= half else is_grass(ws, tuple(ws.anim_from))


def _add(ws, t, kind):
    st = getattr(ws, "_sc", None)
    if not st or st.get("key") != _key(ws):
        st = ws._sc = {"key": _key(ws), "bursts": []}
    st["bursts"] = st["bursts"][-(MAX_BURSTS - 1):] + [(tuple(t), pygame.time.get_ticks(), kind)]


def stepped(ws):
    """You've stepped onto a new tile: grass there throws up its leaves, a puddle splashes, the sea keeps your wake."""
    ws._sc_half = (getattr(ws, "anim", 0) or 0) / 2
    t = _player(ws)
    was = tuple(getattr(ws, "anim_from", t) or t)
    if is_grass(ws, t):
        _add(ws, t, "grass")
    if was != t and is_surf(ws, was) and is_surf(ws, t):
        _add(ws, was, "wake")
    if t in _puddles(ws):
        _add(ws, t, "splash")


def cut(img):
    """img with its lower part left out along a ragged line of grass blades (kept the same size: feet where they were)."""
    if img is None:
        return img
    try:
        got = _CUT.get(img)
    except TypeError:
        got = None
    if got is not None:
        return got
    w, h = img.get_size()
    box = img.get_bounding_rect()
    if box.h <= 0:
        return img
    line = box.bottom - int(round(box.h * HIDE))
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    out.blit(img, (0, 0))
    for x in range(w):   # (a blade every few pixels: up, then down again)
        up = (BLADE, 1, -BLADE + 1, 0, 2, -1)[(x // 2) % 6]
        top = max(0, line + up)
        if top < h:
            out.fill((0, 0, 0, 0), pygame.Rect(x, top, 1, h - top))
    from src.states.overworld.dungeon import same_kind   # (still a person: the live 3D view sizes it the same)
    same_kind(out, img)
    try:
        _CUT[img] = out
    except TypeError:
        pass
    return out


def grass_hide(ws, img):
    """Your figure as it shows now: in tall grass, its legs hidden."""
    if img is None or getattr(ws, "_backdrop", None):
        return img
    try:
        return cut(img) if in_grass(ws) else img
    except Exception:
        return img


def _frames(ws, size, kind="grass"):
    from src.world import ambush
    gen = ambush.gen_of(ws)
    if kind != "grass":
        return ambush._frames("ripple", gen, size)   # (a wake's ring, a puddle's splash)
    fr = ambush._frames("grass", gen, size)
    return fr[1:] if gen == 3 and len(fr) > 1 else fr   # (FireRed's first frame is the grass at rest)


def bursts(ws, size):
    """The leaf bursts still flying now: [(frame, (x, y))], the finished ones dropped. size: a tile's size on screen."""
    st = getattr(ws, "_sc", None)
    if not st or not st.get("bursts"):
        return []
    if st.get("key") != _key(ws):
        ws._sc = None
        return []
    now = pygame.time.get_ticks()
    live, out = [], []
    for t, born, kind in st["bursts"]:
        fr = _frames(ws, size, kind)
        i = (now - born) // (FRAME_MS if kind == "grass" else FRAME_MS * 2)   # (water rings spread slower)
        if fr and 0 <= i < len(fr):
            live.append((t, born, kind))
            out.append((fr[int(i)], t))
    st["bursts"] = live
    return out


_GLINT = {}


def _glint(w):
    """A short streak of light on the water: brightest in its middle."""
    if w not in _GLINT:
        s = pygame.Surface((w, 4), pygame.SRCALPHA)
        for x in range(w):
            a = int(235 * min(1.0, 1.6 * (1 - abs(2 * x / max(1, w - 1) - 1))))
            s.fill((255, 255, 255, a), pygame.Rect(x, 0, 1, 2))
            s.fill((200, 232, 255, a // 2), pygame.Rect(x, 2, 1, 2))
        _GLINT[w] = s
    return _GLINT[w]


def waves(ws, screen, at, radius=(13, 9)):
    """Light glints drifting over the surf round you (the flat view; its water is one still picture). Each tile glints
    now and then, at its own moment, so the sea shimmers without moving all at once."""
    px, py = _player(ws)
    now = pygame.time.get_ticks()
    clip = screen.get_clip()
    for y in range(py - radius[1], py + radius[1] + 1):
        for x in range(px - radius[0], px + radius[0] + 1):
            if not is_surf(ws, (x, y)):
                continue
            seed = (x * 73856093) ^ (y * 19349663)
            ph = ((now + (seed & 4095) * 3) % (GLINT_MS * 3)) / GLINT_MS
            if ph >= 1:   # (two cycles in three, this tile is still)
                continue
            r = at(x, y)
            if r is None or not clip.colliderect(r):
                continue
            g = _glint(max(6, r.w // 2))
            gx = r.x + int((r.w - g.get_width()) * ph)
            gy = r.y + r.h // 4 + (seed >> 5) % max(1, r.h // 2)
            img = g if 0.15 < ph < 0.85 else g.copy()
            if img is not g:
                img.set_alpha(int(255 * min(ph, 1 - ph) / 0.15))
            screen.blit(img, (gx, gy))


def draw(ws, screen, at):
    """The water's glints, then the bursts, drawn under the figures (your hidden legs show the leaves). at(x, y): the
    tile's Rect on the screen."""
    from src.states.overworld.dungeon import TILE
    try:
        waves(ws, screen, at)
    except Exception:
        pass
    for img, t in bursts(ws, (TILE, TILE)):
        r = at(*t)
        if r is not None:
            screen.blit(img, img.get_rect(midbottom=r.midbottom))


def live_sprites(ws, sprites, h, sc, cam=None):
    """The leaf bursts in the live 3D scene, on their tiles, a little further from the camera than whoever stands there:
    your hidden legs show them, they never cover you (cam: the view's {"eye", "target"})."""
    from src.states.overworld.dungeon import TILE, live_height
    LIVE_SPRITE = 1.5   # (as both walkers: a figure's height in tiles, per its picture's tiles)
    back = (0.0, 0.0)
    try:
        ex, _ey, ez = cam["eye"]
        tx, _ty, tz = cam["target"]
        n = max(1e-6, ((tx - ex) ** 2 + (tz - ez) ** 2) ** 0.5)
        back = ((tx - ex) / n * 0.15, (tz - ez) / n * 0.15)
    except Exception:
        pass
    here, anim = _player(ws), getattr(ws, "anim", 0) or 0
    total = 2 * (getattr(ws, "_sc_half", 0) or 0)
    for img, (x, y) in bursts(ws, (TILE, TILE)):
        fx, fy = x, y
        if (x, y) == here and anim > 0 and total > 0:   # (you still walking in: it stays with you, never in front of you)
            k = max(0.0, min(1.0, 1 - anim / total))
            ax, ay = ws.anim_from
            fx, fy = ax + (x - ax) * k, ay + (y - ay) * k
        sprites.append((img, (fx + 0.5 + back[0], h(fx, fy), sc.wz(fx, fy) + 0.55 + back[1]), live_height(img, LIVE_SPRITE)))
