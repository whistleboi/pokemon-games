"""python dev/builders/galar_fx/ballonlea_stage.py [out.jpg]   (12-10, Jordan: Opal's Gym mission battles, "use the actual
game effects, lighting, textures, etc. or simulate them")

The battle stage Shield puts Opal's Gym Trainers on (a_btl16_t0601, assets/graphics/battle_bg/GALAR/index.json BALLONLEA "gym"),
drawn the way the game draws it. The stage is mostly light: a gradient dome (fog00_eo), shells of drifting cloud
(fog01_eo: the warm fog01 picture blended into the blue-teal fog02 on its second uv), floating sparkles (effect00_eo,
two scrolling copies) and glow lines (line01_eo). Shield adds each "_eo" layer onto what's behind it, tinted by its
corner colours (their alpha fading it out), at its EmissionIntensity. Only the floor disc (fog00, fog00_tp), the
footprint lines (line00), the wall frieze (pattern00) and Opal's emblem (logo00) are solid. swbattlebg.py draws every
layer solid (and leaves the sparkles and lines out) - the clouds then cover the stage like fire.

Here: the solid parts are drawn first; then each glow layer alone over black, the solid parts drawn black in front of it
(they still hide what's behind them), and the layers added up over the solid picture. Same camera as swbattlebg.
Needs Shield's romfs extracted (kanto_handoff/galar_rom_tools/cache/romfs) and the game's python (pygame, moderngl)."""
import os, sys, tempfile

GAME = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
TOOLS = r"C:/Users/Dad/Games/Python Games/pokemon-games/kanto_handoff/galar_rom_tools"
sys.path.insert(0, os.path.join(TOOLS, "..", "hisui_rom_tools"))
sys.path.insert(0, TOOLS)
sys.path.insert(0, GAME)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import numpy as np   # noqa: E402
import gfbmdl, swfs, swexport3d   # noqa: E402

STAGE = "a_btl16_t0601"
OUT = os.path.join(GAME, "assets", "graphics", "battle_bg", "GALAR", "g_ballonlea_mission.jpg")
C = 200.0   # (the stage's middle, m)
CAM = {"eye": (C - 15.0, 5.5, C + 6.0), "target": (C + 7.0, 0.8, C - 1.5), "fov": 46.0, "clip": (0.3, 600.0), "indoor": True}
SIZE, SS = (1280, 540), 2


def layers():
    """[(name, additive, [(picture name, verts (n,5) x y z u v, corner colours (n,3))])]"""
    tp = [swfs.path("bin/archive/field/area/texture/%s.gfpak" % STAGE)]
    m = gfbmdl.Model(swfs.path("bin/field/model/%s/%s_00.gfbmdl" % (STAGE, STAGE)))
    out = []
    for gi, mat, pos, uv, nrm, col, tri in m.meshes():
        uv1 = m.last_uv1
        short = mat.name[len(STAGE) + 1:]
        add = short.endswith("_eo")
        c = (col[:, :3] / 255.0) if col is not None else np.ones((len(pos), 3))
        a = (col[:, 3] / 255.0) if col is not None else np.ones(len(pos))
        glow = float(mat.values.get("EmissionIntensity", 1.0))
        bits = []

        def part(tex, u, k):   # (a picture on uv u, at strength k per corner)
            u = u + np.array([mat.values.get("TranslateU%d" % (0 if u is uv else 1), 0.0), 0.0], np.float32)
            v = np.concatenate([pos[tri], np.stack([u[tri][..., 0], 1.0 - u[tri][..., 1]], -1)], -1).reshape(-1, 5)
            bits.append((tex, v.astype(np.float32), k[tri].reshape(-1, 3).astype(np.float32)))

        t0, t1 = mat.textures.get("BaseColor0"), mat.textures.get("BaseColor1")
        if add:
            k = c * (a[:, None] if short != "line01_eo" else 1.0) * glow
            if t1 and uv1 is not None:   # (two pictures, half each: LayerMaskScale 0.5)
                part(t0, uv, k * 0.5)
                part(t1, uv1, k * 0.5)
            else:
                part(t0, uv, k)
        else:
            part(t0, uv, c)
        out.append((short, add, [(swexport3d.texture(t, tp), v, k) for t, v, k in bits]))
    return out


def scene_file(parts):
    """A plain live3d scene (v/c/t/k per part) in a temp file."""
    res = {}
    for i, (rgba, v, k) in enumerate(parts):
        res["v%d" % i], res["c%d" % i], res["t%d" % i] = v, np.clip(k, 0, 1).astype(np.float32), rgba
        res["k%d" % i] = np.array(5, np.int8)
    res["cam"] = np.array(swexport3d.CAMERA, np.float32)
    res["indoor"] = np.array(1)
    fd, p = tempfile.mkstemp(suffix=".npz")
    os.close(fd)
    np.savez(p, **res)
    return p


EXPOSURE = 1.3   # (matched by eye to Shield's own picture of the mission battle, 12-10)


def tone(img):
    """The light added up runs past white (half the picture above 1); the game's renderer rolls it off softly - tone
    mapping, 1 - exp(-x * EXPOSURE)."""
    return np.clip(255.0 * (1.0 - np.exp(-img / 255.0 * EXPOSURE)), 0, 255).astype(np.uint8)


def bake(out=OUT):
    import pygame
    from PIL import Image
    from src.dungeon import live3d
    pygame.init()
    pygame.display.set_mode((8, 8))
    big = (SIZE[0] * SS, SIZE[1] * SS)
    L = layers()
    solid = [p for n, add, ps in L if not add for p in ps]
    black = [(np.zeros_like(r), v, np.zeros_like(k)) for r, v, k in solid]

    def shot(parts):
        p = scene_file(parts)
        try:
            surf = live3d.Scene(p).render(big, CAM, sky=(0, 0, 0))
            return pygame.surfarray.array3d(surf).swapaxes(0, 1).astype(np.float32)
        finally:
            os.remove(p)

    img = shot(solid)
    for n, add, ps in L:
        if not add:
            continue
        for rgba, v, k in ps:
            over = k.max() > 1.0   # (a layer brighter than 1 (EmissionIntensity 2): drawn at 1, scaled after)
            img += shot(black + [(rgba, v, k / (k.max() if over else 1.0))]) * (k.max() if over else 1.0)
    img = tone(img)
    Image.fromarray(img).resize(SIZE, Image.LANCZOS).save(out, quality=90)
    print("wrote", out)


if __name__ == "__main__":
    bake(*(sys.argv[1:2] or [OUT]))
