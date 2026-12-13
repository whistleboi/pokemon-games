"""Paldea's battle backgrounds (F14, 12-12), the way Hisui's were made (Jordan 12-02: "a shot of the place"): Scarlet
battles where you stand, so each walked map's own live 3D scene (assets/3d/paldea, kanto_handoff/paldea_rom_tools) is
rendered once from a low battle camera into assets/graphics/battle_bg/PALDEA/<MAP>.jpg (1280 x 540, drawn at twice the
size and shrunk). A map also gets
    <MAP>_leader.jpg   where its Gym Leader / Elite Four / Champion battles,
    <MAP>_water.jpg    on its water, where it has enough of it (Koraidon / Miraidon swims),
    <MAP>__<room>.jpg  for a room with a battle in it (the Elite Four's hall, the League Club Room, Area Zero's lab...).
index.json names them all, with the terrain fallbacks.

    python -I -X utf8 dev/builders/paldea_battle_bg.py [MAP ...]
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

OUT = os.path.join(GAME, "assets", "graphics", "battle_bg", "PALDEA")
SIZE = (1280, 540)
SS = 2   # (drawn at twice the size, then shrunk: smooth edges)
EXT, QUALITY = ".jpg", 90
PEEK = (192, 81)   # (each try)
TRIES = 30
BIG = (SIZE[0] * SS, SIZE[1] * SS)
SKY = (150, 190, 235)
CAM = dict(pitch=10.0, dist=7.0, fov=55.0)
CAM_IN = dict(pitch=16.0, dist=6.0, fov=60.0)   # (a cave or a room)
OPEN = '.",s'


class _Assets:
    assets_dir = "assets"


class _Game:
    assets = _Assets()


LEAD = ("GYM_LEADER", "ELITE_FOUR", "CHAMPION")
WATER = "o"
SAME = {"DREADED_DEN": "ONIS_MAW"}   # (a nook of a few tiles: the cave next door's picture)
CAVES = ("DREADED_DEN", "ONIS_MAW")
VIEWS = {"CHILLING_WATERHEAD": (10, 59, 90), "PALDEA_ALFORNADA_CAVERN": (107, 164, 0),   # (picked by eye from the best
         "CHARGESTONE_CAVERN": (174, 202, 225)}   #  dozen, 12-12: x, y, yaw - few gaps in the walls)
OUTSIDE = ("schoolyard",)   # (rooms under the sky)


def _battles(o):
    """Every battle (a dict with a team and a class) inside o."""
    if isinstance(o, dict):
        if o.get("team") and o.get("class"):
            yield o
        for v in o.values():
            yield from _battles(v)
    elif isinstance(o, list):
        for v in o:
            yield from _battles(v)


def _dicts(o):
    if isinstance(o, dict):
        yield o
    for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else ()):
        yield from _dicts(v)


def _people(m):
    """[((x, y), who)]: people stand on the map's N tiles, in reading order."""
    return list(zip([(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"], m.get("people") or []))


def _leader_spot(m):
    """The tile of the person whose battle is a Leader's, the Elite Four's or a Champion's, or None."""
    return next((at for at, p in _people(m) if any(b["class"] in LEAD for b in _battles(p))), None)


def _gap(surf):
    arr = pygame.surfarray.array3d(surf)
    g = live3d.GAP
    return (arr[:, :, 0] == g[0]) & (arr[:, :, 1] == g[1]) & (arr[:, :, 2] == g[2])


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


def _save(surf, path):
    """Shrunk to SIZE (smooth) and saved as a JPG."""
    from PIL import Image
    w, h = surf.get_size()
    im = Image.frombytes("RGB", (w, h), pygame.image.tobytes(surf, "RGB"))
    im.resize(SIZE, Image.LANCZOS).save(path, quality=QUALITY)


def _heights(sc, m):
    """The ground you walk on (and the water you swim on), as the game works it out: {(x, y): height}."""
    pre = getattr(sc, "_pre", {}).get("pre_wh")
    if pre is not None:
        h, w = pre.shape
        return {(x, y): float(pre[y, x]) for y in range(h) for x in range(w) if pre[y, x] == pre[y, x]}
    low = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == WATER]
    return sc.walk_heights([(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in OPEN + WATER + "N^v<>/"], None, low=low)


def _flat(H, x, y, r):
    """How much of the ground within r tiles is there and level with (x, y)."""
    h0 = H[(x, y)]
    near = [H.get((x + i, y + j)) for i in range(-r, r + 1) for j in range(-r, r + 1)]
    return sum(1 for v in near if v is not None and abs(v - h0) < 0.8) / len(near)


def _view(surf, cave, fog=None):
    """How good a battle's backdrop a small picture is: ground all along the bottom, the horizon a bit above the middle, and
    something to see along it - not a wall in the face, nor the edge of the world."""
    g = _gap(surf)
    w, h = g.shape
    arr = pygame.surfarray.array3d(surf).astype("f4")
    if fog:   # (a cave's own dark: too much of it is a hole in the wall or a lid)
        g = (abs(arr - [[fog[0]]]).max(axis=2) < 6) | (arr.max(axis=2) < 4)   # (or the rock's black back)
    low = float(g[:, int(h * 0.55):].mean())
    band = arr[:, int(h * 0.15): int(h * 0.55)]
    solid = ~g[:, int(h * 0.15): int(h * 0.55)]
    things = float(band[solid].std(axis=0).mean()) / 60.0 if solid.sum() > 40 else 0.0
    if cave:   # (fine detail, not one wall's plain against the dark)
        grey = arr.mean(axis=2)
        edge = float(abs(grey[1:] - grey[:-1]).mean() + abs(grey[:, 1:] - grey[:, :-1]).mean()) / 12.0
        return min(edge, 1.5) - 3.0 * float(g.mean()) - 0.8 * float((arr.std(axis=2) < 2).mean() > 0.9)
    top = float(g[:, : int(h * 0.4)].mean())
    return min(things, 1.0) - 4.0 * low - 1.5 * max(0.0, 0.25 - top) - 1.2 * max(0.0, top - 0.75)


def shot(sc, m, name, spot=None, chars=OPEN, cave=False, fog=None):
    """One picture of the scene sc, saved as <name>.jpg: at spot (a Leader's), else the best view of many places on the
    tiles in chars, spread over the map, each looked at eight ways."""
    import random
    sc.gap = True
    H = _heights(sc, m)
    rng = random.Random(name)   # (the same picture each time)
    tiles = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in chars and (x, y) in H]
    if spot:
        tiles = [t for t in sorted(tiles or H, key=lambda t: abs(t[0] - spot[0]) + abs(t[1] - spot[1]))[:120:8]]
    else:
        stands = [at for at, p in _people(m) if any(d.get("action") in ("HEAL", "SHOP") for d in _dicts(p))]   # (not a Center's
        clear = [t for t in tiles if all(abs(t[0] - a) + abs(t[1] - b) > 26 for a, b in stands)]                  #  stand up close)
        tiles = clear if len(clear) > 60 else tiles
        tries = rng.sample(tiles, min(len(tiles), 600))
        r = 5 if len(tiles) > 2000 else 2
        tries.sort(key=lambda t: -_flat(H, *t, r))
        tiles = tries[:TRIES]
    cam_of = CAM_IN if cave else CAM
    best = None
    if fog:   # (12-12: a cave fades to its own dark as it does in the game - before, its gaps showed the land outside)
        fog = (tuple(fog["color"]), fog["near"], fog["far"])
    view = VIEWS.get(name)
    for x, y in [view[:2]] if view else tiles:
        for yaw in (view[2],) if view else range(0, 360, 45):
            cam = live3d.follow(x + 0.5, H[(x, y)] + 1.2, y + 0.5, cam_of["pitch"], cam_of["dist"], float(yaw), cam_of["fov"])
            if sc.clip_eye(cam["target"], cam["eye"]) != cam["eye"]:   # (a wall or a hill in the way)
                if not spot and not cave:
                    continue
                cam = dict(cam, eye=sc.clip_eye(cam["target"], cam["eye"]))
            if fog:
                cam["fog"] = fog
            t, e = cam["target"], cam["eye"]
            run = max(0.1, ((t[0] - e[0]) ** 2 + (t[2] - e[2]) ** 2) ** 0.5)
            ahead = (t[0] + (t[0] - e[0]) / run * 7, t[1] + 0.5, t[2] + (t[2] - e[2]) / run * 7)
            blocked = tuple(sc.clip_eye(t, ahead)) != ahead   # (a wall, a bank or leaves right where the foe stands)
            score = _view(sc.render(PEEK, cam, sky=SKY, backdrop=False), cave, fog) - 0.6 * blocked
            if best is None or score > best[0]:
                best = (score, cam)
    if best is None:
        print("no view", name)
        return None
    surf = _sky(sc.render(BIG, best[1], sky=(0, 0, 0) if cave else SKY), cave=cave)
    os.makedirs(OUT, exist_ok=True)
    _save(surf, os.path.join(OUT, name + EXT))
    print("  %-40s %.2f" % (name, best[0]), flush=True)
    return name + EXT


def _scene(m):
    pic = (m.get("roofs") or {}).get("_picture") or {}
    return live3d.scene_of(_Game, pic["f"], pic.get("at")) if str(pic.get("f", "")).startswith("sv_ground/") else None


def render(key, m):
    """{index key: entry} for a map: its own ("wild", "water", "leader") and its rooms' with battles."""
    out = {}
    sc = _scene(m)
    if sc is not None:
        cave = m.get("theme") == "cave" or key in CAVES or getattr(sc, "indoor", False)
        art = "".join(m["art"])
        sea = "_SEA_" in key
        entry = {"wild": shot(sc, m, key, chars=WATER if sea else OPEN, cave=cave or bool(m.get("fog3d")), fog=m.get("fog3d"))}
        if not sea and not cave and not m.get("fog3d") and art.count(WATER) >= 400:
            entry["water"] = shot(sc, m, key + "_water", chars=WATER)
        lead = _leader_spot(m)
        if lead:
            entry["leader"] = shot(sc, m, key + "_leader", spot=lead)
        out[key] = entry if len(entry) > 1 else entry["wild"]
    for rk, r in (m.get("rooms") or {}).items():
        if not any(True for _ in _battles(r)):
            continue
        rs = _scene(r)
        if rs is not None:
            if rk in OUTSIDE:
                rs.indoor = False
            lead = _leader_spot(r) or next((at for at, p in _people(r) if any(True for _ in _battles(p))), None)
            out["%s/%s" % (key, rk)] = shot(rs, r, "%s__%s" % (key, rk), spot=None if rk in OUTSIDE else lead, cave=rk not in OUTSIDE)
    return out


def main(only=()):
    with open(os.path.join("assets", "data", "town_maps.json"), encoding="utf-8") as f:
        tm = json.load(f)
    keys = []
    for name in ("paldea_area_data.json", "dlc_area_data.json"):
        with open(os.path.join("assets", "data", name), encoding="utf-8") as f:
            sp = json.load(f)["STORY_PROGRESSION"]
        keys += [k for k, a in sp.items() if k in tm and k not in keys and (name.startswith("paldea") or str(a.get("region", "")).upper() == "PALDEA")]
    idx_path = os.path.join(OUT, "index.json")
    idx = {}
    if os.path.exists(idx_path) and only:
        with open(idx_path, encoding="utf-8") as f:
            idx = json.load(f)
    idx["_about"] = ("Scarlet battles where you stand: each walked Paldea map's own live 3D scene, rendered once from a battle camera"
                     " (dev/builders/paldea_battle_bg.py; as Hisui's, Jordan 12-02: a shot of the place).")
    for key in keys:
        if only and key not in only:
            continue
        got = {key: SAME[key] + EXT} if key in SAME else render(key, tm[key])
        idx.setdefault("areas", {}).update(got)
        print(key, list(got.values()), flush=True)
    idx["platforms"] = True   # (no platform of their own: the round ones Kalos, Alola and Hisui have)
    idx["terrain"] = {k: v + EXT for k, v in (("grass", "PALDEA_AREA_TWO"), ("cave", "PALDEA_ALFORNADA_CAVERN"),
                      ("water", "PALDEA_SOUTH_SEA_1"), ("sand", "PALDEA_ASADO_DESERT"), ("snow", "PALDEA_GLASEADO"),
                      ("inside", "PALDEA_LEAGUE__elite"))}
    with open(idx_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(idx, f, indent=1)
        f.write("\n")
    print(len(idx["areas"]), "areas")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
