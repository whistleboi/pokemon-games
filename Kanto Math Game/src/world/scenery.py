"""Animated scenery on the walked maps (Jordan 12-13: "water and grass as the player walks through").

Tall grass, every region: standing in it, the grass hides your legs (the lower part of your figure left out along a
ragged line of blades, so the map's own grass shows through, flat or in the live 3D scene); each step into it throws up
a burst of leaves on that tile - FireRed's leaves (gen3_grass) in the Gen 3 regions, the DS grass shake (radar_rustle)
everywhere else, the frames the Poke Radar and the ambushes use (src/world/ambush.py).

Both walkers call it: WalkTownState (towns) and DungeonState (routes, caves) -
  stepped(ws)            when you have just stepped onto a new tile,
  grass_hide(ws, img)    on your figure before it is drawn,
  draw(ws, screen, at)   after the figures, at(x, y) -> the tile's screen Rect.
"""
import weakref

import pygame

HIDE = 0.30          # (how much of the figure's height the grass hides: its legs)
BLADE = 3            # (the blades' ragged edge, in pixels up and down)
FRAME_MS = 90        # (each frame of the leaf burst)
MAX_BURSTS = 8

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


def in_grass(ws):
    """Your legs are in the grass now: standing in it, or past halfway through a step into it (or not yet halfway out)."""
    here = _player(ws)
    anim = getattr(ws, "anim", 0) or 0
    if anim <= 0:
        return is_grass(ws, here)
    half = getattr(ws, "_sc_half", 0) or 0
    return is_grass(ws, here) if anim <= half else is_grass(ws, tuple(ws.anim_from))


def stepped(ws):
    """You've stepped onto a new tile: grass there throws up its leaves."""
    ws._sc_half = (getattr(ws, "anim", 0) or 0) / 2
    t = _player(ws)
    if not is_grass(ws, t):
        return
    st = getattr(ws, "_sc", None)
    if not st or st.get("key") != _key(ws):
        st = ws._sc = {"key": _key(ws), "bursts": []}
    st["bursts"] = st["bursts"][-(MAX_BURSTS - 1):] + [(t, pygame.time.get_ticks())]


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


def _frames(ws, size):
    from src.world import ambush
    gen = ambush.gen_of(ws)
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
    fr = _frames(ws, size)
    live, out = [], []
    for t, born in st["bursts"]:
        i = (now - born) // FRAME_MS
        if fr and 0 <= i < len(fr):
            live.append((t, born))
            out.append((fr[int(i)], t))
    st["bursts"] = live
    return out


def draw(ws, screen, at):
    """The leaf bursts, drawn under the figures (your hidden legs show them). at(x, y): the tile's Rect on the screen."""
    from src.states.overworld.dungeon import TILE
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
