"""The middle of Fly's trip (Jordan 12-20, UI polish 10): one place picked at random, crossed from the air (or under the sea)
between the pickup and the landing - src/states/systems/fly_scene.py. Every place is a real 3D map out of the games
(assets/3d), flown past sideways, with the games' own Pokemon (their walking sheets) flying or swimming by.

STAGES[key]: "file" under assets/3d; "eye": the camera's way, from -> to (tiles); "look": from the eye to what it looks at -
the way flown is always the camera's right, as Pikachu faces; "fov"; "fog" (colour, near, far), "sky" (a plain colour) or "sky_pic";
"sea": under the water (no light of the hour, bubbles); "mons": [species, right, up, ahead of the eye, tiles a second to the
right, height]. New places: add a line, nothing else."""
import math
import os
import random

import pygame

STAGES = {
    "peaks": {"file": "paldea/P_GLASEADO_NORTH", "eye": ((215, 330, 520), (375, 330, 520)), "look": (0, -92, -160), "fov": 46,
              "mons": [(821, -11, 3, 26, 9, 2.4), (822, 13, 5, 36, 2, 4.6), (821, -15, 5, 30, 9, 2.4)]},
    "canyon": {"file": "alola/A_VAST_PONI_CANYON", "eye": ((42, 33, 112), (92, 33, 112)), "look": (0, -14, -40), "fov": 48,
               "mons": [(731, -10, 3, 18, 8, 1.7), (731, -13, 4.5, 20, 8, 1.7), (628, 11, 4, 24, 1, 3.2)]},
    "volcano": {"file": "hoenn_scenes/z83", "eye": ((22, 17, 52), (54, 17, 52)), "look": (0, -12, -30), "fov": 46, "sky_pic": "hoenn/_sky.png",
                "mons": [(227, -9, 2.5, 17, 7, 2.4), (277, 8, 4, 18, 1, 1.7)]},
    "bay": {"file": "unova/370", "eye": ((24, 24, 112), (96, 24, 112)), "look": (0, -14, -40), "fov": 46,
            "mons": [(580, -9, 3, 17, 8, 1.6), (581, 9, 4, 20, 2, 2.6), (580, -12, 4, 19, 8, 1.6)]},
    "cliffs": {"file": "johto/R45", "eye": ((44, 21, 116), (44, 21, 86)), "look": (-30, -19, 0), "fov": 46,
               "mons": [(207, -9, 3, 15, 7, 1.9), (227, 8, 4, 18, 1, 2.6)]},
    "snow": {"file": "sinnoh/R216", "eye": ((26, 19, 42), (74, 19, 42)), "look": (0, -13, -30), "fov": 46, "sky": (188, 206, 226),
             "fog": ((206, 220, 236), 40, 110), "mons": [(478, -9, 2, 16, 7, 1.8), (215, 8, 3, 17, 1, 1.5)]},
    "isles": {"file": "hoenn_scenes/sea_dewford", "eye": ((22, 26, 196), (56, 26, 196)), "look": (0, -24, -34), "fov": 46,
              "sky": (40, 92, 158),
              "mons": [(278, -9, 3, 16, 8, 1.4), (278, -11, 4, 18, 8, 1.4), (279, 9, 4, 20, 2, 2.4)]},
    "seabed": {"file": "hoenn_scenes/seabed_126", "eye": ((12, 11, 112), (96, 11, 112)), "look": (0, -9, -22), "fov": 50, "sea": True,
               "fog": ((18, 92, 158), 10, 64),
               "mons": [(370, -6, 1.5, 11, 6, 1.1), (370, -8, 2.5, 12, 6, 1.1), (171, 8, 3, 13, 1, 1.5), (369, 9, 0, 14, 1, 1.7),
                        (321, 16, 6, 34, -1, 9.0)]},
    "trench": {"file": "hoenn_scenes/seabed_124", "eye": ((6, 11, 84), (44, 11, 84)), "look": (0, -8, -24), "fov": 50, "sea": True,
               "fog": ((14, 74, 138), 10, 58),
               "mons": [(170, -6, 2, 11, 6, 1.1), (223, 7, 2, 12, 2, 1.1), (366, 9, 1, 13, 1, 1.1), (367, -10, 3, 15, 7, 1.9)]},
}


def path_of(key):
    return os.path.join("assets", "3d", *(STAGES[key]["file"] + ".npz").split("/"))


def usable(game):
    """The places that can be shown here (live 3D, their map on disk)."""
    if getattr(game, "live3d", True) is False:
        return []
    try:
        from src.dungeon import live3d
        if not live3d.available(game):
            return []
    except Exception:
        return []
    return [k for k in STAGES if os.path.exists(path_of(k))]


def pick(game):
    """One at random, never the same twice running (None: no live 3D here, the flat sky instead)."""
    ks = usable(game)
    ks = [k for k in ks if k != getattr(game, "_fly_last", None)] or ks
    if not ks:
        return None
    game._fly_last = random.choice(ks)
    return game._fly_last


def _norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


class Stage:
    def __init__(self, game, key):
        from src.dungeon import live3d
        self.game, self.key, self.spec = game, key, STAGES[key]
        self.sc = live3d.Scene(path_of(key), stream=True)
        if STAGES[key].get("sky_pic"):   # (Omega Ruby's own sky over its scenes' maps)
            self.sky_pic = os.path.join("assets", "3d", *STAGES[key]["sky_pic"].split("/"))
        self.sheets = {}

    def step(self, budget=0.008):
        return self.sc.step(budget)

    @property
    def ready(self):
        return self.sc.ready

    def release(self):
        try:
            self.sc.release()
        except Exception:
            pass

    def _mon(self, pid, right, t):
        """A Pokemon's walking sheet, going right or left, its feet moving."""
        if pid not in self.sheets:
            try:
                sheet = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "dungeon", "followers", f"{pid}.png")).convert_alpha()
                s = sheet.get_width() // 4
                self.sheets[pid] = [[sheet.subsurface((i * s, r * s, s, s)).copy() for i in range(4)] for r in (1, 2)]
            except (pygame.error, OSError, ValueError):
                self.sheets[pid] = None
        rows = self.sheets[pid]
        return rows and rows[1 if right else 0][int(t * 6) % 4]

    def draw(self, size, u, seconds, night=None):
        """The view u (0..1) of the way across, seconds in."""
        st = self.spec
        a, b = st["eye"]
        eye = tuple(p + (q - p) * u for p, q in zip(a, b))
        look = st["look"]
        fx, _fy, fz = _norm((look[0], 0, look[2]))
        rx, rz = -fz, fx   # (the camera's right on the ground)
        cam = {"eye": eye, "target": tuple(e + l for e, l in zip(eye, look)), "fov": st["fov"], "clip": (0.5, 900.0), "cut": None}
        if st.get("fog"):
            cam["fog"] = st["fog"]
        if night and not st.get("sea"):
            cam["night"] = night
        sprites = []
        for i, (pid, side, up, ahead, speed, tall) in enumerate(st.get("mons") or ()):
            img = self._mon(pid, speed >= 0, seconds + i * 0.4)
            if img is None:
                continue
            d = side + speed * seconds
            y = eye[1] + look[1] * ahead / math.hypot(look[0], look[2]) + up + 0.25 * math.sin(seconds * 3 + i * 1.7)
            sprites.append((img, (eye[0] + fx * ahead + rx * d, y, eye[2] + fz * ahead + rz * d), tall))
        if st.get("sky_pic") and os.path.exists(self.sky_pic):
            self.sc.sky_pic = self.sky_pic
        sky = st.get("sky") or (150, 190, 235)
        return self.sc.render(size, cam, sprites=sprites, sky=sky)
