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
SAME = {"DREADED_DEN": "ONIS_MAW",   # (a nook of a few tiles: the cave next door's picture)
        "PALDEA_OTHER_ZERO_LAB": "PALDEA_ZERO_LAB"}   # (the same lab, in the other time: its rooms' pictures too)
CAVES = ("DREADED_DEN", "ONIS_MAW")
VIEWS = {"PALDEA_DALIZAPA": (350, 113, 45), "CHILLING_WATERHEAD": (50, 67, 135), "TORCHLIT_LABYRINTH": (68, 111, 0), "ONIS_MAW": (52, 93, 135), "PALDEA_ALFORNADA_CAVERN": (107, 164, 0),   # (picked by eye from the best
         "CHARGESTONE_CAVERN": (159, 261, 270)}   #  dozen, 12-12, again after F13 rebuilt the caves: x, y, yaw - few gaps)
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


def _fill(surf, m):
    """F13 12-12 (12. Paldea: the caves' pictures showed black holes in their walls): a cave's gaps - where the scene has
    nothing, past a wall's outer side or a ceiling left out - filled with the rock round them, as if the wall went on.
    Each gap pixel takes the nearby rock's colour (an average spread in from the edges, coarse to fine), with the
    rock's own grain laid back over it from a nearby patch of wall, darkened a little like a wall in shadow."""
    import numpy as np
    arr = pygame.surfarray.array3d(surf).astype(np.float32)
    ok = (~m).astype(np.float32)
    if ok.sum() < 100:
        return surf
    # (push-pull: average the rock down a pyramid, then fill each level's gaps from the coarser one)
    levels = [(arr * ok[:, :, None], ok)]
    while min(levels[-1][1].shape) > 4:
        c, w = levels[-1]
        W, H = (c.shape[0] // 2) * 2, (c.shape[1] // 2) * 2
        c2 = c[:W:2, :H:2] + c[1:W:2, :H:2] + c[:W:2, 1:H:2] + c[1:W:2, 1:H:2]
        w2 = w[:W:2, :H:2] + w[1:W:2, :H:2] + w[:W:2, 1:H:2] + w[1:W:2, 1:H:2]
        levels.append((c2, w2))
    col = levels[-1][0] / np.maximum(levels[-1][1], 1e-6)[:, :, None]
    for c, w in reversed(levels[:-1]):
        up = np.repeat(np.repeat(col, 2, 0), 2, 1)
        up = np.pad(up, ((0, c.shape[0] - up.shape[0]), (0, c.shape[1] - up.shape[1]), (0, 0)), mode="edge")
        here = c / np.maximum(w, 1e-6)[:, :, None]
        a = np.clip(w, 0, 1)[:, :, None]
        col = here * a + up * (1 - a)
    # (the grain: the rock's own detail from the nearest wall above or below, kept to its swing round its local average)
    blur = col
    for _ in range(3):
        blur = (np.roll(blur, 3, 0) + np.roll(blur, -3, 0) + np.roll(blur, 3, 1) + np.roll(blur, -3, 1) + blur) / 5
    detail = np.where(m[:, :, None], 0.0, arr - blur)
    grain = np.zeros_like(arr)
    have = np.zeros(m.shape, bool)
    for dy in (24, -24, 48, -48, 96, -96, 192, -192):
        for dx in (0, 37):
            src = np.roll(np.roll(detail, dy, 1), dx, 0)
            sm = ~np.roll(np.roll(m, dy, 1), dx, 0)
            take = m & ~have & sm
            grain[take] = src[take]
            have |= take
    out = np.where(m[:, :, None], np.clip(col * 0.85 + grain, 0, 255), arr)
    pygame.surfarray.blit_array(surf, out.astype(np.uint8))
    return surf


def _sky(surf, cave=False, fog=None):
    """The gap painted as a day sky (a soft gradient), or in a cave filled with the rock round it."""
    m = _gap(surf)
    if cave:   # (and the rock's black back: a wall seen from outside)
        import numpy as np
        arr = pygame.surfarray.array3d(surf).astype(np.int16)
        m = m | (arr.max(axis=2) < 4)
        if fog:   # (and the cave's own dark seen through a hole, far off)
            m = m | (np.abs(arr - np.array(fog[0], np.int16)[None, None]).max(axis=2) < 8)
        return _fill(surf, m)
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


def _airs(key):
    """{side: {"night", "haze", "fog"}} for a map whose light is a version's own (night_tint.json's "when" rules), else {}."""
    with open(os.path.join("assets", "data", "night_tint.json"), encoding="utf-8") as f:
        rules = json.load(f)["rules"]
    out = {}
    for r in rules:
        for side in ("SCARLET", "VIOLET"):
            if key in r["maps"] and r.get("when") == ["world:paldea_story:" + side.lower()]:
                out[side] = r
    return out


def _with_air(sc, cam, air):
    """The picture under a map's own light: its tint, its haze over the land and the sky, or its cave's dark."""
    t, hz, fg = tuple(air["tint"]), air.get("haze"), air.get("fog")
    if fg:
        c2 = dict(cam, night=t, fog=(tuple(fg["color"]), fg["near"], fg["far"]))
        return _sky(sc.render(BIG, c2, sky=(0, 0, 0)), cave=True, fog=(tuple(a * b for a, b in zip(fg["color"], t)), fg["near"], fg["far"]))
    m = _gap(sc.render(BIG, cam, sky=SKY))
    surf = sc.render(BIG, dict(cam, night=t, haze=(tuple(hz["color"]), hz["near"], hz["far"], hz["land"], hz["sky"])), sky=SKY).copy()
    arr = pygame.surfarray.pixels3d(surf)
    for y in range(arr.shape[1]):
        col = [a + (b - a) * min(1.0, y / (arr.shape[1] * 0.6)) for a, b in zip((92, 150, 225), (196, 222, 245))]
        col = [min(255, int((c * (1 - hz["sky"]) + h * hz["sky"]) * k)) for c, h, k in zip(col, hz["color"], t)]
        if m[:, y].any():
            arr[m[:, y], y] = col
    del arr
    return surf


def shot(sc, m, name, spot=None, chars=OPEN, cave=False, fog=None, airs=None):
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
    if airs:
        for side, air in airs.items():
            _save(_with_air(sc, best[1], air), os.path.join(OUT, "%s_%s%s" % (name, side.lower(), EXT)))
        return {"side": {side: "%s_%s%s" % (name, side.lower(), EXT) for side in airs}}
    surf = _sky(sc.render(BIG, best[1], sky=(0, 0, 0) if cave else SKY), cave=cave, fog=fog)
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
        entry = {"wild": shot(sc, m, key, chars=WATER if sea else OPEN, cave=cave or bool(m.get("fog3d")), fog=m.get("fog3d"), airs=_airs(key))}
        if isinstance(entry["wild"], dict):
            out[key] = entry["wild"]
            return out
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
        got = {key: SAME[key] + EXT, **{key + k[len(SAME[key]):]: v for k, v in (idx.get("areas") or {}).items() if k.startswith(SAME[key] + "/")}} \
            if key in SAME else render(key, tm[key])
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
