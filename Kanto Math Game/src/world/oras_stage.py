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
    if "versions" in st:   # (a place each version has its own of: Magma's hideout in Omega Ruby, Aqua's in Alpha Sapphire)
        try:
            ver = host.game.story_manager.story_flags.get("hoenn_version") or "OMEGA_RUBY"
        except Exception:
            ver = "OMEGA_RUBY"
        st = st["versions"].get(ver) or next(iter(st["versions"].values()), None)
    return st if isinstance(st, dict) else None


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


# ---------------------------------------------------------------------------------------------------------- the rides
# Briney's boat and the Eon pair's flight (12-14, the hub's 3D pass: "the rides ... as 3D over ORAS's sea routes"): a
# ride in the area data's RIDE_SCENES may carry "legs3d" - legs flown over Omega Ruby's own world maps instead of the flat
# Emerald pictures. A 3D leg: {"stage3d": {"stage": <assets/3d/hoenn_scenes name>, "path": [[x, z], ...] (stage tiles),
# "lift": tiles above the ground/sea (or [from, to] over the leg), "level": the sea's height (else the ground's), "face":
# a fixed heading, "cam": {"up", "back", "fov"}, "sky"}, "sprite": "...ow_boat_%s.png" (u/d/l/r: the way it heads; a
# missing one: none drawn that way, its nearest kept), "frames"}. With "model" (an npz beside the stages: Briney's boat,
# ORAS's com_bm_boat01, lifted off Route 104's dock) the model sails the path instead, turned the way it heads ("model_yaw":
# its own nose), and "riders" [[token, tiles along it from its middle], ...] stand on its "deck", 2D, facing ahead. Without live 3D (a phone) or a stage, the ride plays its flat "legs" as before.
RIDE_CAM = {"up": 7.5, "back": 12.0, "fov": 48.0}   # (further back than a scene's: the sea round the boat)


_PROPS, _RIDERS = {}, {}
ROWS = {"d": 0, "l": 1, "r": 2, "u": 3}   # (a walking sheet's rows)


def _prop(game, name):
    """A model to move about a stage (assets/3d/hoenn_scenes/<name>.npz: Briney's boat), or None."""
    if name not in _PROPS:
        from src.dungeon import live3d
        path = os.path.join("assets", "3d", "hoenn_scenes", name + ".npz")
        try:
            _PROPS[name] = live3d.Scene(path) if os.path.exists(path) else None
        except Exception:
            _PROPS[name] = None
    return _PROPS[name]


def _rider(game, token, way):
    """Someone riding along, standing the way the ride heads: "@player" (you) or a walking sheet."""
    key = (token, way, getattr(game, "player_character", ""))
    if key not in _RIDERS:
        from src.states.delta_ending import figure
        _RIDERS[key] = figure(game, token, ROWS.get(way, 0))
    return _RIDERS[key]


def ride_ready(game, legs):
    """Whether these 3D legs can play here (live 3D, every stage on disk)."""
    if getattr(game, "live3d", True) is False:
        return False
    try:
        from src.dungeon import live3d
        if not live3d.available(game):
            return False
    except Exception:
        return False
    return all(os.path.exists(os.path.join("assets", "3d", "hoenn_scenes", str(lg["stage3d"]["stage"]) + ".npz")) for lg in legs)


def along(path, f):
    """The point f (0..1) of the way along a path of [x, z] points, and its heading (dx, dz) there."""
    segs = [(path[i], path[i + 1]) for i in range(len(path) - 1)]
    total = sum(math.dist(a, b) for a, b in segs) or 1.0
    d = max(0.0, min(1.0, f)) * total
    for a, b in segs:
        n = math.dist(a, b)
        if d <= n or (a, b) == segs[-1]:
            k = d / n if n else 0.0
            return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), (b[0] - a[0], b[1] - a[1])
        d -= n
    return tuple(path[-1]), (0.0, 1.0)


def heading(dx, dz):
    """Which way a sprite faces going (dx, dz): u / d / l / r."""
    if abs(dx) > abs(dz):
        return "r" if dx > 0 else "l"
    return "d" if dz > 0 else "u"


def draw_ride(state, leg, f, size):
    """One frame of a 3D ride leg: the stage, the rider's sprite f of the way along its path, the camera trailing it.
    Gives the picture (size), or None (then the flat leg)."""
    st = leg.get("stage3d") or {}
    sc = _stage(state.game, str(st.get("stage") or ""))
    if sc is None:
        return None
    (x, z), (dx, dz) = along(st["path"], f)
    if "level" in st:   # (on the sea: its surface, whatever the sea floor's tiles say)
        g = float(st["level"])
    else:
        g = sc.ground_under(x, z)
        g = g if g is not None else float(st.get("ground", 0.0))
    lift = st.get("lift", 0.0)
    if isinstance(lift, (list, tuple)):   # (taking off / coming down: from one height to the other over the leg)
        u = max(0.0, min(1.0, f))
        lift = lift[0] + (lift[1] - lift[0]) * (u * u * (3 - 2 * u))
    y = g + float(lift)
    way = st.get("face") or heading(dx, dz)
    sc.props = []
    if st.get("model"):   # (Omega Ruby's own model under the riders - Briney's boat - turned the way it heads)
        pm = _prop(state.game, st["model"])
        n = math.hypot(dx, dz) or 1.0
        ux, uz = dx / n, dz / n
        if pm is not None:
            sc.props = [(pm, (x, y, z), False, (math.degrees(math.atan2(ux, uz)) + float(st.get("model_yaw", 0.0)), 0.0, 1.0))]
        sprites = []
        for token, off in st.get("riders") or ():   # (who stands on its deck, 2D, the way it heads)
            img = _rider(state.game, token, way)
            if img is not None:
                sprites.append((img, (x + ux * off, y + float(st.get("deck", 1.0)), z + uz * off), _tall(img)))
    else:
        imgs = leg.get("imgs") or {}
        img = imgs.get(way) or imgs.get("d" if way in "lr" else way) or next(iter(imgs.values()), None)
        sprites = [(img, (x, y, z), float(st.get("h") or _tall(img)))] if img is not None else []
    c = dict(RIDE_CAM, **(st.get("cam") or {}))
    old = state.__dict__.get("_ride_cam")
    tgt = (x, y, z)
    cur = list(tgt) if old is None or old[0] is not leg else [a + (b - a) * GLIDE for a, b in zip(old[1], tgt)]
    state._ride_cam = (leg, cur)
    cam = {"eye": (cur[0], cur[1] + float(c["up"]), cur[2] + float(c["back"])), "target": (cur[0], cur[1] + 0.8, cur[2]),
           "fov": float(c["fov"]), "clip": (0.3, 900.0)}
    sea = "level" in st   # (on the sea: past the map's last blocks, more sea - not the sky's dome)
    sky = tuple(st.get("sky") or ((40, 92, 158) if sea else (150, 190, 235)))
    return sc.render(size, cam, sprites=sprites, sky=sky, backdrop=not sea)
