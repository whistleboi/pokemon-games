"""Hisui's battle backgrounds (12-02, Jordan's pick: "a shot of the place"). Legends: Arceus battles where you stand, so
each walked Hisui map's own live 3D scene (assets/3d/hisui, kanto_handoff/hisui_rom_tools/plaexport3d.py) is rendered once
from a battle camera - low, behind where the battle is (the map's boss spot, else its middle), looking north - into
assets/graphics/battle_bg/HISUI/<MAP>.jpg (12-07, Jordan: "do the same HD backgrounds for Alola, Hisui, Kalos and Unova",
after Galar's: 1280 x 540, the game's own battle area - it was 960 x 448 in 256 colours, stretched - drawn at twice the
size and shrunk, JPG). (Dusk / night tints beside them - <MAP>_eve / _night, which the battle
picks by the clock - tripled the set to 40 MB: left out. TINTS / _tint stay for a later try.) index.json names each map's picture, and the terrain fallbacks.

    python dev/builders/hisui_battle_bg.py [MAP ...]
"""
import json
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, GAME)
os.chdir(GAME)

import pygame  # noqa: E402

pygame.init()
pygame.display.set_mode((1, 1))
from src.dungeon import live3d  # noqa: E402

OUT = os.path.join(GAME, "assets", "graphics", "battle_bg", "HISUI")
SIZE = (1280, 540)
SS = 2   # (drawn at twice the size, then shrunk: smooth edges)
EXT, QUALITY = ".jpg", 90
PEEK = (960, 448)   # (the four ways are compared at the old pictures' size and shape, so each map keeps the way it had)
BIG = (SIZE[0] * SS, SIZE[1] * SS)
SKY = (150, 190, 235)
CAM = dict(pitch=10.0, dist=7.0, fov=55.0)
TINTS = {"eve": (1.0, 0.78, 0.62), "night": (0.42, 0.48, 0.72)}
OPEN = '.",s'


class _Assets:
    assets_dir = "assets"


class _Game:
    assets = _Assets()


def _spot(m):
    """Where the battle is: the map's boss spot, else the open tile nearest its middle."""
    if m.get("boss_spot"):
        return tuple(m["boss_spot"][:2])
    a = m["art"]
    h, w = len(a), len(a[0])
    best = min(((abs(x - w // 2) + abs(y - h // 2), x, y) for y, r in enumerate(a) for x, c in enumerate(r) if c in OPEN),
               default=(0, w // 2, h // 2))
    return best[1], best[2]


def _gap(surf):
    arr = pygame.surfarray.array3d(surf)
    g = live3d.GAP
    return (arr[:, :, 0] == g[0]) & (arr[:, :, 1] == g[1]) & (arr[:, :, 2] == g[2])


def _open(surf):
    """How much of the picture's top 40% is sky (the gap the scene leaves where nothing is)."""
    m = _gap(surf)
    return float(m[:, : int(m.shape[1] * 0.4)].mean())


def _sky(surf, cave=False):
    """The gap painted as a day sky (a soft gradient), or dark in a cave."""
    m = _gap(surf)
    arr = pygame.surfarray.pixels3d(surf)
    h = arr.shape[1]
    for y in range(h):
        col = (20, 18, 24) if cave else tuple(int(a + (b - a) * min(1.0, y / (h * 0.6))) for a, b in zip((92, 150, 225), (196, 222, 245)))
        row = m[:, y]
        if row.any():
            arr[row, y] = col
    del arr
    return surf


def _tint(surf, k):
    arr = pygame.surfarray.pixels3d(surf)
    for i in range(3):
        arr[:, :, i] = (arr[:, :, i] * k[i]).clip(0, 255).astype(arr.dtype)
    del arr
    return surf


def _save(surf, path):
    """Shrunk to SIZE (smooth) and saved as a JPG."""
    from PIL import Image
    w, h = surf.get_size()
    im = Image.frombytes("RGB", (w, h), pygame.image.tobytes(surf, "RGB"))
    im.resize(SIZE, Image.LANCZOS).save(path, quality=QUALITY)


def render(key, m):
    pic = (m.get("roofs") or {}).get("_picture") or {}
    if not str(pic.get("f", "")).startswith("la_ground/"):
        return None
    sc = live3d.scene_of(_Game, pic["f"], pic.get("at"))
    if sc is None:
        return None
    cave = m.get("theme") == "cave" or getattr(sc, "indoor", False)
    sc.gap = True   # (12-07: the scene leaves the dark gap colour where nothing is, which _open counts and _sky paints - since
    #  12-06 only SoulSilver's and Platinum's scenes do it by themselves, and every way scored no sky)
    x0, y0 = _spot(dict(m, boss_spot=None) if cave else m)   # (a cave: its middle - a boss waits at its far edge)
    a = m["art"]
    tiles = sorted(((abs(xx - x0) + abs(yy - y0), xx, yy) for yy, r in enumerate(a) for xx, c in enumerate(r) if c in OPEN))
    x, y, gy = x0, y0, None
    for _d, xx, yy in tiles[:400]:   # (the nearest open tile the scene has ground under)
        try:
            gy = sc.ground_at(xx, yy)
        except Exception:
            gy = None
        if gy is not None:
            x, y = xx, yy
            break
    gy = 0.0 if gy is None else float(gy)
    if cave:   # (a cave or room: as you see it walking - the play camera; from inside, its models are open-backed)
        cam = live3d.follow(x + 0.5, gy, y + 0.5, *live3d.PLAY_CAM[:2], 0.0, live3d.PLAY_CAM[2])
        surf = _sky(sc.render(BIG, cam, sky=(0, 0, 0)), cave=True)
    else:   # (the way with the most open view: the most sky in the top of the picture, up to about half)
        best = None
        for yaw in (0.0, 90.0, 180.0, 270.0):
            cam = live3d.follow(x + 0.5, gy + 1.2, y + 0.5, CAM["pitch"], CAM["dist"], yaw, CAM["fov"])
            score = min(_open(sc.render(PEEK, cam, sky=SKY, backdrop=False)), 0.45)   # (12-09: no sky picture here - since the
            #  12-07 sky batch a scene with one paints it over the gap, and every way scored no sky; the gap is what's counted)
            if best is None or score > best[0] + 0.02:
                best = (score, cam)
        surf = _sky(sc.render(BIG, best[1], sky=SKY))   # (the picture itself with the area's own Legends: Arceus sky behind it,
        #  _sky.json / plsky.py; _sky's gradient only where none is drawn)
    os.makedirs(OUT, exist_ok=True)
    _save(surf, os.path.join(OUT, key + EXT))
    return key + EXT


def main(only=()):
    tm = json.load(open(os.path.join("assets", "data", "town_maps.json"), encoding="utf-8"))
    sp = json.load(open(os.path.join("assets", "data", "hisui_area_data.json"), encoding="utf-8"))["STORY_PROGRESSION"]
    keys = [k for k, a in sp.items() if str(a.get("region", "")).upper() == "HISUI" and k in tm]
    areas = {}
    for key in keys:
        if only and key not in only:
            continue
        got = render(key, tm[key])
        if got:
            areas[key] = got
            print(key)
    idx_path = os.path.join(OUT, "index.json")
    idx = json.load(open(idx_path, encoding="utf-8")) if os.path.exists(idx_path) and only else {}
    idx.setdefault("areas", {}).update(areas)
    idx["_about"] = ("Legends: Arceus battles where you stand: each walked Hisui map's own live 3D scene, rendered once from a"
                     " battle camera at its boss spot (else its middle), the way with the most open view; caves and rooms"
                     " as seen walking (the play camera)"
                     " (dev/builders/hisui_battle_bg.py; Jordan 12-02: a shot of the place).")
    idx["terrain"] = {k: v + EXT for k, v in (("grass", "HORSESHOE_PLAINS"), ("cave", "OREBURROW_TUNNEL"),
                      ("water", "GINKGO_LANDING"), ("sand", "SANDS_REACH"), ("snow", "BONECHILL_WASTES"),
                      ("swamp", "GAPEJAW_BOG"), ("inside", "HISUI_JUBILIFE"))}
    json.dump(idx, open(idx_path, "w", encoding="utf-8", newline="\n"), indent=1)
    print(len(idx["areas"]), "areas")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
