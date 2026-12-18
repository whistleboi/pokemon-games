"""The rest of the land behind a live 3D map (12-16, Paldea's mainland): the ground, big cliffs, buildings and water past what
the map's own scene draws, at the game's far detail, out to a hazy horizon - so a coast never stops in torn edges over the
sea, whichever way the camera looks and however far back it stands. One file holds the whole land (assets/3d/paldea/far/
_land.npz) and is kept on the card once; each map has a small one saying which tiles its own scene covers. Both are made by
kanto_handoff/paldea_rom_tools/far_land.py. live3d.Scene calls load() and draw(); a folder without the files is left alone."""
import io
import os

try:
    import numpy as np
except ImportError:
    np = None
import pygame

FINE, COARSE = 200, 3      # (tiles round the map with the ground at its finest; each coarse square this many fine ones a side)
SEEN = 10                  # (a model is drawn out to this many tiles for each metre of its size)
SIGHT = 2600.0             # (tiles: the camera's far cut with this land behind)
HAZE = (70.0, 1900.0)      # (tiles: where the air starts to hide things, where it has)
BACK = 0.4                 # (tiles further from the eye than it stands: where both are drawn the scene's own wins)
_LAND = {}


def _picture(raw, name="x.jpg"):
    im = pygame.image.load(io.BytesIO(raw), name)
    return im.get_size(), pygame.image.tobytes(im, "RGB")


def _land(folder, ctx, mgl, prog):
    """The whole land on the card, once."""
    if folder in _LAND:
        return _LAND[folder]
    d = np.load(os.path.join(folder, "_land.npz"))
    L = _LAND[folder] = {"sea": float(d["sea"]) / 2}
    step = float(d["step"]) / 2                                     # (tiles between two heights)
    h = d["h"].astype("f4") / 100.0                                 # (tiles)
    k = h.shape[0]
    L["step"], L["k"], L["h"], L["world"] = step, k, h, (k - 1) * step
    gz, gx = np.gradient(h, step)
    ny = 1 / np.sqrt(gx * gx + gz * gz + 1)
    lit = 0.62 + 0.38 * np.abs(gx * 0.35 + 0.85 - gz * 0.4) * ny / 1.002      # (svexport3d.shade's light)
    z, x = np.mgrid[0:k, 0:k].astype("f4")
    n1 = L["world"]
    v = np.stack([x * step, h - 0.3 * np.clip((h - L["sea"] - 0.1) / 0.6, 0, 1), z * step - n1, x / (k - 1), z / (k - 1), 1 - lit, 1 - lit, 1 - lit], -1).reshape(-1, 8)
    L["ground"] = ctx.buffer(np.ascontiguousarray(v, "f4").tobytes())
    (w, hh), raw = _picture(d["pic"].tobytes())
    L["pic"] = ctx.texture((w, hh), 3, raw, alignment=1)
    lo, hi = (float(a) for a in d["span"])
    p = (d["v"].astype("f4") * ((hi - lo) / 65535.0) + lo) / 2
    p[:, 2] *= -1
    v = np.concatenate([p, d["u"].astype("f4"), 1 - d["s"].astype("f4")[:, None] / 255, d["l"].astype("f4")[:, None], np.zeros((len(p), 1), "f4")], 1)
    L["models"] = ctx.buffer(np.ascontiguousarray(v, "f4").tobytes())
    L["tri"], L["size"] = d["i"], d["b"].astype("f4")
    L["tris"] = p[d["i"]]
    L["mid"] = L["tris"].mean(1)
    (w, hh), raw = _picture(d["pics"].tobytes())
    n, side = int(d["n"]), w // 16
    a = np.frombuffer(raw, np.uint8).reshape(hh // side, side, 16, side, 3).swapaxes(1, 2).reshape(-1, side, side, 3)[:n]
    L["pics"] = ctx.texture_array((side, side, n), 3, np.ascontiguousarray(a).tobytes(), alignment=1)
    for t in (L["pic"], L["pics"]):
        t.build_mipmaps()
        t.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR)
        t.anisotropy = 8.0
    L["pic"].repeat_x = L["pic"].repeat_y = False
    w = d["w"].astype("f4") / 2
    w[..., 2] *= -1
    L["water"] = w
    L["sheet"] = np.stack([d["sheet"][:, 0], -d["sheet"][:, 3], d["sheet"][:, 2], -d["sheet"][:, 1]], 1) / 2     # (x, z, x, z tiles)
    return L


def load(scene, ctx, mgl, prog, ox, oz):
    """This map's part of it: scene.far, or nothing."""
    L = land_for(scene, ctx, mgl, prog)
    if L is not None:
        upload(scene, ctx, mgl, prog, ox, oz, plan(scene, L, ox, oz))


def land_for(scene, ctx, mgl, prog):
    """The whole land on the card (once), when this scene's folder has it and a file for this map; else None."""
    folder = os.path.join(os.path.dirname(os.path.abspath(scene.path)), "far")
    me = os.path.join(folder, os.path.basename(scene.path))
    if not os.path.exists(me) or not os.path.exists(os.path.join(folder, "_land.npz")):
        return None
    return _land(folder, ctx, mgl, prog)


def plan(scene, L, ox, oz):
    """What of the land this map shows, worked out without the card (12-18: on a worker thread, for the seamless trial)."""
    from src.dungeon import live3d
    folder = os.path.join(os.path.dirname(os.path.abspath(scene.path)), "far")
    d = live3d._npz(os.path.join(folder, os.path.basename(scene.path)))   # (read ahead on a worker thread for the seamless trial; else from disk)
    H, W = (int(a) for a in d["shape"])
    own, near = (np.unpackbits(d[q])[:H * W].reshape(H, W).astype(bool) for q in ("own", "near"))
    pad, (x0, n1) = int(d["pad"]), (float(a) / 2 for a in d["origin"])

    def covered(x, z, by=own):   # (land tiles: x east, z = -north)
        c, r = np.floor(x - x0).astype(int) + pad, np.floor(z + n1).astype(int) + pad
        ok = (c >= 0) & (c < W) & (r >= 0) & (r < H)
        ok[ok] = by[r[ok], c[ok]]
        return ok

    def inside(p, by):       # (faces the scene's own tiles hide whole)
        q = np.concatenate([p, p.mean(1)[:, None]], 1)
        return covered(q[..., 0].ravel(), q[..., 2].ravel(), by).reshape(len(p), 4).all(1)

    def away(x, z):      # (tiles from the map's box)
        return np.maximum(np.maximum(x0 - pad - x, x - (x0 + W - pad)), np.maximum(-n1 - pad - z, z - (-n1 + H - pad)))
    k, step, h = L["k"], L["step"], L["h"]
    idx = []
    for m, close in ((1, True), (COARSE, False)):
        a = np.arange(0, k - m, m)
        r, c = (q.ravel() for q in np.meshgrid(a, a, indexing="ij"))
        x, z = (c + m / 2) * step, (r + m / 2) * step - L["world"]
        far = away(x, z)
        top = np.max([h[r, c], h[r + m, c], h[r, c + m], h[r + m, c + m]], 0)
        e = m * step / 2
        hid = np.all([covered(x + a * e, z + b * e) for a, b in ((0, 0), (-1, -1), (-1, 1), (1, -1), (1, 1))], 0)
        ok = (top > L["sea"] - 6) & ~hid & ((far < FINE) if close else (far >= FINE - m * step / 2))
        r, c = r[ok], c[ok]
        q = r * k + c
        idx.append(np.stack([q, q + m * k, q + m, q + m, q + m * k, q + m * k + m], 1).ravel())
    ground = np.concatenate(idx).astype("u4")
    ok = away(L["mid"][:, 0], L["mid"][:, 2]) < L["size"] * SEEN
    ok[ok] = ~inside(L["tris"][ok], near)
    models = L["tri"][ok].ravel().astype("u4")
    w = L["water"]
    w = w[~inside(w, own)].reshape(-1, 3) + np.array((-x0, 0, n1), "f4")
    # (the open sea: one sheet under everything but dry ground that lies lower, a hair below the scene's own so its seams show water)
    R, y, n = SIGHT * 1.2, L["sea"] - 0.1, L["world"]
    q = np.concatenate([L["sheet"], np.array([(-R, -n - R, n + R, -n), (-R, 0, n + R, R), (-R, -n, 0, 0), (n, -n, n + R, 0)], "f4")]) + np.array((-x0 - ox, n1 - oz) * 2, "f4")
    h = np.full(len(q), y, "f4")
    sea = np.stack([np.stack([q[:, i], h, q[:, j]], 1) for i, j in ((0, 1), (0, 3), (2, 1), (2, 1), (0, 3), (2, 3))], 1).reshape(-1, 3)
    wv = np.concatenate([w - np.array((ox, 0, oz), "f4"), sea.astype("f4")])
    i = np.arange(len(wv))
    deep = (i < len(w)) | (i >= len(wv) - 24)      # (rivers, and the sea past the land's edge: no depth picture tells theirs)
    return {"ground": ground, "models": models, "wv": wv, "deep": deep, "own": own, "near": near, "W": W, "H": H, "pad": pad, "x0": x0, "n1": n1}


def upload(scene, ctx, mgl, prog, ox, oz, P):
    """plan()'s land onto the card: scene.far."""
    L = _land(os.path.join(os.path.dirname(os.path.abspath(scene.path)), "far"), ctx, mgl, prog)
    ground, models, wv, deep, own, near = P["ground"], P["models"], P["wv"], P["deep"], P["own"], P["near"]
    W, H, pad, x0, n1 = P["W"], P["H"], P["pad"], P["x0"], P["n1"]
    if getattr(scene, "_sea", None) is None:   # (a map with no water of its own: it may still look out over some)
        _dry(scene, ctx, mgl)
    buf = [ctx.buffer(np.ascontiguousarray(b).tobytes()) for b in (ground, models, np.concatenate([wv, np.repeat(deep[:, None], 2, 1)], 1).astype("f4"))]
    fmt = ("3f 2f 3f", "pos", "uv", "dark")
    vaos = [ctx.vertex_array(prog, [(L["ground"],) + fmt], buf[0]), ctx.vertex_array(prog, [(L["models"],) + fmt], buf[1]),
            ctx.vertex_array(prog, [(buf[2], "3f 2f", "pos", "uv")])]
    masks = []
    for m in (own, near):
        t = ctx.texture((W, H), 1, (m * np.uint8(255)).tobytes(), alignment=1)
        t.filter, t.repeat_x, t.repeat_y = (mgl.NEAREST, mgl.NEAREST), False, False
        masks.append(t)
    scene.__dict__.setdefault("_gl", []).extend(vaos + buf + masks)
    scene.far = {"masks": masks, "box": (-pad - ox, -pad - oz, W, H), "land": L, "vaos": vaos, "at": (-x0 - ox, 0.0, n1 - oz), "tris": (len(ground) + len(models)) // 3}
    scene.far_walls, scene.clip = True, [0.5, SIGHT]


def _dry(scene, ctx, mgl):
    from src.dungeon import live3d
    folder = os.path.join(os.path.dirname(os.path.abspath(scene.path)), "water")
    if folder not in live3d._WATER_PIC:
        pics = []
        for f in ("_ripple.png", "_foam.png"):
            im = pygame.image.load(os.path.join(folder, f))
            t = ctx.texture(im.get_size(), 4, pygame.image.tobytes(im, "RGBA"))
            t.build_mipmaps()
            t.filter = (mgl.LINEAR_MIPMAP_LINEAR, mgl.LINEAR)
            t.repeat_x = t.repeat_y = True
            pics.append(t)
        live3d._WATER_PIC[folder] = tuple(pics)
    dep = ctx.texture((1, 1), 1, b"\xff", alignment=1)
    scene.__dict__.setdefault("_gl", []).append(dep)
    scene._sea = {"dep": dep, "pics": live3d._WATER_PIC[folder], "box": (0.0, 0.0, 0.5, 0.5), "lift": 0.0,
                  "deep": (24 / 255, 92 / 255, 146 / 255), "shal": (78 / 255, 176 / 255, 190 / 255)}


def haze(scene, night):
    """(colour, from, to): the air over a long view - the sky picture's own colour at the horizon."""
    L = scene.far["land"]
    if "air" not in L:
        from src.dungeon import live3d
        im = pygame.image.load(scene.sky_pic) if scene.sky_pic else None
        L["air"] = (0.75, 0.84, 0.92)
        if im is not None:
            row = min(im.get_height() - 1, int(im.get_height() * 90.0 / (90.0 - live3d.SKY_LOW)))
            L["air"] = tuple(c / 255 for c in pygame.transform.average_color(im, pygame.Rect(0, max(0, row - 2), im.get_width(), 3))[:3])
    return tuple(a * float(k) for a, k in zip(L["air"], night or (1, 1, 1))), HAZE


def draw(scene, ctx, prog, cam, uset):
    """Behind everything the scene drew itself: ground, models, water."""
    f = scene.far
    L = f["land"]
    prog["kind"].value = 1
    uset(prog, "jt", f["at"])
    f["masks"][0].use(1)
    uset(prog, "far_box", f["box"])
    uset(prog, "far_eye", tuple(float(v) for v in cam["eye"]) + (BACK,))
    uset(prog, "far_on", 1)
    L["pic"].use(0)
    f["vaos"][0].render()
    uset(prog, "far_on", 2)
    f["masks"][1].use(1)
    L["pics"].use(3)
    f["vaos"][1].render()
    uset(prog, "far_box", (0.0, 0.0, 0.0, 0.0))
    uset(prog, "far_on", 3)
    uset(prog, "jt", (0.0, 0.0, 0.0))
    scene._water_on(prog, cam)
    uset(prog, "water", 1)
    f["vaos"][2].render()
    uset(prog, "water", 0)
    uset(prog, "far_on", 0)
    uset(prog, "far_eye", (0.0, 0.0, 0.0, 0.0))
