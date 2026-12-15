"""Hoenn's story scenes on Omega Ruby's own 3D places (12-14, Jordan via the hub: "everything always 3d with 2d sprites";
"use the in-game assets").

A scene with "stage3d" ({"stage": "z6", "fit": [ax, bx, ay, by]}) is drawn, while it plays, on Omega Ruby's own map of
that place (assets/3d/hoenn_scenes/<stage>.npz: kanto_handoff/oras_map_tools/scene_stages.py) instead of the flat map:
the scene itself runs as ever (src/dungeon/npc.py - who walks where, the lines, the fades, the battles after), only the
drawing changes. Everyone in it - you, the cast, the map's own people - is their 2D walking sheet standing in the 3D
place, at stage x = ax * our x + bx, z = ay * our y + by (our tile onto Omega Ruby's: the scene's own fit, as
dev/builders/town_maps/oras_cast.py fits ORAS's steps onto our tiles). The camera looks down on the scene's focus (its
"look", else you) as Omega Ruby's field camera does, gliding when the focus moves.

Hosts: DungeonState and WalkTownState call draw(self, screen, view, fonts) first in _draw_world; it draws and hands back
the tile-to-screen function (None when the scene has no stage, there is no live 3D, or the stage won't load - then the
flat map as before)."""
import math
import os

import pygame

H = 1.75          # (a person's height in Omega Ruby's tiles; anything else by its picture, as the live 3D places size it)
CAM_UP, CAM_BACK, CAM_FOV = 10.5, 10.4, 44.0   # (Omega Ruby's own scene camera: 10.5 up, 10.4 back - zone 274's, 45 degrees)


def _tall(img):
    """Its height on the stage: a person H, anything else in proportion (dungeon.live_height, the live places' sizes)."""
    from src.states.overworld import dungeon as dn
    return dn.live_height(img, 1.5) * H / dn.LIVE_PERSON
GLIDE = 0.12      # (each frame the camera goes this part of the way to its focus)

_SCENES = {}


def _stage(game, name):
    """The stage's live3d.Scene (kept while it is used), or None."""
    from src.dungeon import live3d
    if name in _SCENES:
        return _SCENES[name]
    for old in list(_SCENES):   # (one stage at a time: a scene's place)
        try:
            _SCENES.pop(old).release()
        except Exception:
            pass
    path = os.path.join("assets", "3d", "hoenn_scenes", name + ".npz")
    sc = None
    if os.path.exists(path) and live3d.available(game):
        try:
            sc = live3d.Scene(path)
        except Exception:
            sc = None
    _SCENES[name] = sc
    return sc


def _scenes_of(host):
    try:
        return host._scenes() if hasattr(host, "_scenes") and hasattr(host, "run") else getattr(host, "scenes", None)
    except Exception:
        return None


def spec(host):
    """The playing scene's "stage3d", or None."""
    s = _scenes_of(host)
    p = getattr(s, "playing", None) if s is not None else None
    st = p[0].get("stage3d") if p and isinstance(p[0], dict) else None
    if not isinstance(st, dict) or getattr(host.game, "live3d", True) is False:
        return None
    return st


def _you(host):
    """Where you stand now (mid-step too): (x, y) in our tiles."""
    me = tuple(host.run.player) if hasattr(host, "run") else tuple(host.player)
    anim = getattr(host, "anim", 0) or 0
    if anim > 0 and getattr(host, "anim_from", None) is not None:
        steps = getattr(host, "STEP_FRAMES", None) or 8
        from src.states.overworld import dungeon as _d
        steps = getattr(_d, "STEP_FRAMES", steps)
        k = max(0.0, min(1.0, 1 - anim / steps))
        fx, fy = host.anim_from
        return fx + (me[0] - fx) * k, fy + (me[1] - fy) * k
    return float(me[0]), float(me[1])


def _people(host, hide=()):
    """The map's own people and things standing there: [(img, (x, y))] (hide: looks left off - the stage has its own)."""
    out = []
    try:
        if hasattr(host, "run"):   # (a route / cave floor: its people and Trainers)
            for m in list(getattr(host.run.floor, "movers", []) or []):
                if getattr(m, "gone", False) or getattr(m, "kind", "") not in ("figure", "trainer", "person"):
                    continue
                mo = getattr(m, "motion", None)
                fx, fy = mo.at() if mo is not None and hasattr(mo, "at") else (m.x, m.y)
                img = None
                if m.kind == "trainer":
                    img = host._trainer_img(m.payload[1], m.facing, 0)
                elif hasattr(host, "_figure_img"):
                    img = host._figure_img(m.payload, m.facing, 0)
                if img is not None:
                    out.append((img, (fx, fy)))
            bars = getattr(host, "_bars", {}) or {}
        elif hasattr(host, "_people"):   # (a town: its people)
            mos = getattr(host, "motions", {}) or {}
            by_pos = {mo.pos: mo for mo in mos.values() if not getattr(mo, "gone", False)}
            for spot, opt in host._people().items():
                mo = by_pos.get(spot)
                img = host._figure_img(opt, mo.facing if mo else (0, 1), mo.frame() if mo else 0)
                if img is not None:
                    out.append((img, mo.at() if mo else spot))
            bars = getattr(host, "barred", {}) or {}
        for t, bar in bars.items():   # (things and people standing in the way: the moving truck, Birch's bag)
            look = str((bar or {}).get("look") or "")
            if look.startswith(("sheet:", "ow:", "mon:")) and look not in hide:
                img = host._stand_in_img(look, bar)
                if img is not None:
                    nx, ny = bar.get("nudge") or (0, 0)
                    out.append((img, (t[0] + nx, t[1] + ny)))
    except Exception:
        pass
    return out


def draw(host, screen, view, fonts):
    st = spec(host)
    if st is None:
        host.__dict__.pop("_stage_cam", None)
        return None
    sc = _stage(host.game, str(st.get("stage") or ""))
    if sc is None:
        return None
    ax, bx, ay, by = (float(v) for v in st["fit"])

    def to3(x, y, lift=0.0):
        sx, sz = ax * (x + 0.5) + bx, ay * (y + 0.5) + by
        g = sc.ground_under(sx, sz)
        return sx, (g if g is not None else float(st.get("ground", 0.0))) + lift, sz

    # who's there: the map's people, the scene's cast, you
    sprites, emotes = [], []
    for img, (x, y) in _people(host, tuple(st.get("hide") or ())):
        sprites.append((img, to3(x, y), _tall(img)))
    s = _scenes_of(host)
    for a in (getattr(s, "actors", None) or []):
        x, y = a["m"].at()
        img = host._actor_img(a["sheet"], a["m"].facing, a["m"].frame(), native=bool(a.get("native")))
        if img is not None:
            sprites.append((img, to3(x, y), _tall(img)))
        if getattr(a["m"], "emote", 0) > 0:
            emotes.append(to3(x, y, H + 0.3))
    yx, yy = _you(host)
    me = host._player_img()
    if me is not None:
        sprites.append((me, to3(yx, yy), _tall(me)))
    if getattr(s, "you_emote", 0) > 0:
        emotes.append(to3(yx, yy, H + 0.3))

    # the camera: on the scene's focus (its "look"), else on you; gliding
    focus = getattr(host, "_cam_focus", None)
    fx, fy = (float(focus[0]), float(focus[1])) if focus else (yx, yy)
    tx, ty, tz = to3(fx, fy)
    old = host.__dict__.get("_stage_cam")
    if old is None or old[0] != st.get("stage"):
        cur = [tx, ty, tz]
    else:
        cur = [c + (t - c) * GLIDE for c, t in zip(old[1], (tx, ty, tz))]
    host._stage_cam = (st.get("stage"), cur)
    c = st.get("cam") or {}
    up, back = float(c.get("up", CAM_UP)), float(c.get("back", CAM_BACK))
    cam = {"eye": (cur[0], cur[1] + up, cur[2] + back), "target": (cur[0], cur[1] + 0.8, cur[2]),
           "fov": float(c.get("fov", CAM_FOV)), "clip": (0.3, 600.0)}
    if c.get("night"):
        cam["night"] = tuple(c["night"])
    img = sc.render(view.size, cam, sprites=sprites, sky=tuple(st.get("sky") or (150, 190, 235)),
                    backdrop=not st.get("indoor"))
    if img is None:
        return None
    screen.blit(img, view.topleft)
    for p in emotes:   # (a "!" over whoever noticed something)
        q = sc.project(view.size, cam, p)
        if q is not None:
            from src.ui import theme
            theme.shadow_text(screen, "!", fonts["label"], view.x + int(q[0]) - 4, view.y + int(q[1]) - 24, color=(230, 60, 50))

    def at(x, y=None):   # (a tile's spot on the screen: for what's drawn over the map after)
        if y is None:
            x, y = x
        q = sc.project(view.size, cam, to3(x, y))
        r = pygame.Rect(0, 0, 32, 32)
        if q is not None:
            r.midbottom = (view.x + int(q[0]), view.y + int(q[1]))
        return r
    return at
