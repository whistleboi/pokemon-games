"""A spot in one of the games' own 3D maps (assets/3d) to hold a scene on (Jordan 12-20, UI polish 12): the evolution, a
hatching Egg, a fossil coming back, and the partners waiting to be picked. The place is drawn by the card; the Pokemon stand on
it as their 2D battle pictures.

A place: "file" under assets/3d; "at": the spot (x, z in its tiles; a third number is its height, else the ground's); "yaw": the
way the camera looks (0 north, 90 east); "pitch": how far down; "dist": tiles away; "fov"; "up": what it looks at, tiles over
the spot; "sky" (a plain colour) or "sky_pic"; "fog"; "indoor". New places: add a line, nothing else."""
import math
import os
import random

import pygame

# Where a Pokemon evolves, by what it is.
EVOLVE = {
    "lab": {"file": "johto/T01R0301", "at": (6.5, 7.6), "yaw": 0, "pitch": 27, "dist": 8, "indoor": True},
    "meadow": {"file": "alola/A_MELEMELE_MEADOW", "at": (23, 18.5), "yaw": 60, "pitch": 12, "dist": 7.5},
    "forest": {"file": "alola/A_LUSH_JUNGLE", "at": (30, 30), "yaw": 0, "pitch": 12},
    "beach": {"file": "alola/A_BIG_WAVE_BEACH", "at": (33, 32), "yaw": -60, "pitch": 12},
    "volcano": {"file": "alola/A_WELA_SUMMIT", "at": (16, 12), "yaw": 0, "pitch": 13},
    "snow": {"file": "hisui/L_ICEPEAK_CAMP", "at": (18, 72), "yaw": 60, "pitch": 10},
    "charge": {"file": "unova/195", "at": (18, 20), "yaw": -30, "pitch": 12, "dist": 7.5, "indoor": True},
    "canyon": {"file": "alola/A_VAST_PONI_CANYON", "at": (72, 62), "yaw": 0, "pitch": 10},
    "altar": {"file": "alola/A_ALTAR_TOP", "at": (22, 43), "yaw": 0, "pitch": 9, "dist": 10},
    "temple": {"file": "hisui/L_TEMPLE_OF_SINNOH", "at": (21.8, 25, 151), "yaw": 0, "pitch": 9},
    "crystal": {"file": "paldea/P_CRYSTAL_CHAMBER", "at": (18, 30, 0), "yaw": 0, "pitch": 10},
    "flowers": {"file": "sinnoh/D13R0101", "at": (30, 26), "yaw": 0, "pitch": 14, "sky_pic": "johto/_sky.png"},
}

# Where a region's partners wait.
START = {
    "KANTO": {"file": "johto/T01R0301", "at": (6.5, 7.6), "yaw": 0, "pitch": 23, "dist": 8, "indoor": True},
    "JOHTO": {"file": "johto/T20R0101", "at": (5.6, 5.6), "yaw": 0, "pitch": 24, "dist": 7, "indoor": True},
    "HOENN": {"file": "hoenn_scenes/z23", "at": (19, 21), "yaw": 0, "pitch": 16},
    "SINNOH": {"file": "sinnoh/D27R0102", "at": (47, 46.6), "yaw": -34, "pitch": 18, "dist": 7, "sky_pic": "johto/_sky.png"},
    "UNOVA": {"file": "unova/427", "at": (3.5, 8.5), "yaw": 0, "pitch": 12},
    "KALOS": {"file": "kalos/K8", "at": (19.5, 70), "yaw": -90, "pitch": 12},
    "ALOLA": {"file": "alola/A_HAUOLI_OUTSKIRTS", "at": (89.5, 5), "yaw": -28, "pitch": 14},
    "GALAR": {"file": "galar/G_POSTWICK", "at": (29, 11), "yaw": 0, "pitch": 10},
    "HISUI": {"file": "hisui/L_JUBILIFE_VILLAGE", "at": (73.5, 28), "yaw": -8, "pitch": 11},
    "PALDEA": {"file": "paldea/P_CABO_POCO", "at": (99, 38), "yaw": 20, "pitch": 10},
}

# A region's Hall of Fame (src/states/hall_of_fame.py): where the winning team stands. Kanto's and Johto's League is the one hall.
HALL = {
    "KANTO": {"file": "johto/T10R0701", "at": (6, 8), "yaw": 0, "pitch": 16, "dist": 9, "indoor": True},
    "JOHTO": {"file": "johto/T10R0701", "at": (6, 8), "yaw": 0, "pitch": 16, "dist": 9, "indoor": True},
    "SINNOH": {"file": "sinnoh/C10R0113", "at": (8, 7), "yaw": 0, "pitch": 28, "dist": 8, "up": 1.0, "indoor": True},
    "UNOVA": {"file": "unova/145", "at": (8.5, 13), "yaw": 0, "pitch": 14, "dist": 9, "indoor": True},
    "KALOS": {"file": "kalos/K257", "at": (19, 22), "yaw": 0, "pitch": 14, "dist": 9, "indoor": True},
    "ALOLA": {"file": "alola/A_ALOLA_LEAGUE_CHAMPION", "at": (10, 12), "yaw": 0, "pitch": 14, "dist": 9, "sky": (44, 64, 120)},
    "GALAR": {"file": "galar/G_WYNDON_PITCH", "at": (100, 100), "yaw": 90, "pitch": 7, "dist": 10},
    "HISUI": {"file": "hisui/L_TEMPLE_OF_SINNOH", "at": (21.8, 25, 151), "yaw": 0, "pitch": 9},
    "PALDEA": {"file": "paldea/P_LEAGUE_ROOF", "at": (30, 30), "yaw": 225, "pitch": 10, "dist": 9},
}

# The story / version choice pages: where each one's legend waits. "tint": the light (1.0: as it is).
NIGHT = (0.42, 0.46, 0.78)
STORY = {
    "OMEGA_RUBY": {"file": "hoenn_scenes/z83", "at": (38, 22), "yaw": 0, "pitch": 12, "dist": 10, "sky_pic": "hoenn/_sky.png"},
    "ALPHA_SAPPHIRE": {"file": "hoenn_scenes/sea_dewford", "at": (38, 160), "yaw": 0, "pitch": 12, "dist": 10, "sky_pic": "hoenn/_sky.png"},
    "SINNOH": {"file": "sinnoh/D05R0119", "at": (30, 24), "yaw": 0, "pitch": 12, "dist": 10},
    "UNOVA": {"file": "unova/213", "at": (18, 14.5), "yaw": 0, "pitch": 14, "dist": 9, "sky": (110, 150, 200)},
    "KALOS": {"file": "kalos/K21", "at": (35, 65), "yaw": 0, "pitch": 12, "dist": 10, "sky_pic": "kalos/_sky.png"},
    "ALOLA": {"file": "alola/A_ALTAR_TOP", "at": (22, 43), "yaw": 0, "pitch": 9, "dist": 10},
    "GALAR": {"file": "galar/G_SLUMBERING_WEALD", "at": (12, 4), "yaw": 0, "pitch": 12, "dist": 9},
    "PALDEA": EVOLVE["crystal"],
}
# A route's grass, for a scene.
FIELD = {
    "HOENN_ROUTE_102": {"file": "hoenn_scenes/z24", "at": (40, 20), "yaw": 0, "pitch": 14},
    "JOHTO_ROUTE_29": {"file": "johto/R29", "at": (23, 9), "yaw": 0, "pitch": 16, "dist": 10},   # (the Pokewalker's screen)
}


def path_of(spec):
    return os.path.join("assets", "3d", *(spec["file"] + ".npz").split("/"))


def usable(game, spec):
    """Whether this place can be shown here (live 3D, its map on disk)."""
    if not spec or getattr(game, "live3d", True) is False:
        return False
    try:
        from src.dungeon import live3d
        return bool(live3d.available(game)) and os.path.exists(path_of(spec))
    except Exception:
        return False


class Spot:
    """One place, its camera, and where things on it land on the screen."""

    def __init__(self, game, spec, sc=None):
        """sc: a map's own scene, already on the card (the place you're standing in): used, never let go here."""
        from src.dungeon import live3d
        self.game, self.spec = game, spec
        self.lent = sc is not None
        self.sc = sc or live3d.Scene(path_of(spec), stream=True)
        if spec.get("sky_pic"):
            self.sky_pic = os.path.join("assets", "3d", *spec["sky_pic"].split("/"))
        self.y = None
        self.open = bool(spec.get("sky") or spec.get("sky_pic"))   # (a DS place drawn on black: under a sky here)
        self.cam, self.size = None, None

    def step(self, budget=0.012):
        return self.sc.step(budget)

    @property
    def ready(self):
        return self.sc.ready

    def release(self):
        if self.lent:
            return
        try:
            self.sc.release()
        except Exception:
            pass

    def ground(self, x, z, near=None):
        y = self.sc.ground_under(x, z, None if near is None else near + 1.2)
        return y if y is not None else near if near is not None else 0.0

    def base(self):
        if self.y is None:
            at = self.spec["at"]
            self.y = float(at[2]) if len(at) > 2 else self.ground(at[0], at[1])
        return self.y

    def point(self, right=0.0, ahead=0.0, up=0.0):
        """A point of the place: tiles to the camera's right, tiles away from it, tiles over the ground there."""
        a = math.radians(self.spec.get("yaw", 0))
        x = self.spec["at"][0] + math.cos(a) * right + math.sin(a) * ahead
        z = self.spec["at"][1] + math.sin(a) * right - math.cos(a) * ahead
        return x, self.ground(x, z, self.base()) + up, z

    def draw(self, size, turn=0.0, near=1.0, tint=None, shadows=(), aim=(0.0, 0.0), sprites=()):
        """The place: turn, degrees round the spot; near, times the usual distance; tint, the light (day_light, or darkened for
        a glow); shadows, points; sprites, people in the place (picture, point, tiles tall); aim, (right, up) tiles the look is moved."""
        st = self.spec
        a = math.radians(st.get("yaw", 0) + turn)
        p = math.radians(st.get("pitch", 12))
        d = st.get("dist", 8.5) * near
        y = self.base()
        tx = st["at"][0] + math.cos(a) * aim[0]
        tz = st["at"][1] + math.sin(a) * aim[0]
        ty = y + st.get("up", 1.7) + aim[1]
        eye = (tx - math.sin(a) * math.cos(p) * d, ty + math.sin(p) * d, tz + math.cos(a) * math.cos(p) * d)
        cam = {"eye": eye, "target": (tx, ty, tz), "fov": st.get("fov", 40), "clip": (0.3, st.get("far", 900.0)), "cut": None}
        if st.get("fog"):
            cam["fog"] = st["fog"]
        if st.get("indoor"):
            cam["indoor"] = True
        if tint:
            cam["night"] = tint
        if st.get("sky_pic") and os.path.exists(self.sky_pic):
            self.sc.sky_pic = self.sky_pic
        if self.open and not self.lent:
            self.sc.indoor = False
        self.cam, self.size = cam, size
        return self.sc.render(size, cam, sky=st.get("sky") or (150, 190, 235), shadows=list(shadows), sprites=list(sprites))

    def clear(self):
        """Nothing stands between the camera and the spot (or just beside it), and the map goes on behind it."""
        size = (160, 90)
        self.draw(size)
        eye, y = self.cam["eye"], self.base()
        a = math.radians(self.spec.get("yaw", 0))
        for side, up in ((0, 0.5), (0, 1.8), (-1.6, 1.0), (1.6, 1.0)):
            p = (self.spec["at"][0] + math.cos(a) * side, y + up, self.spec["at"][1] + math.sin(a) * side)
            q = self.sc.clip_eye(p, eye, margin=0.0)
            if math.dist(p, q) < math.dist(p, eye) - 0.05:
                return False
        low = [1 for _x, dy in self.sc._uncovered(self.cam, size) if dy > -8]   # (past the map's edge, under the horizon)
        return len(low) < 6

    def on_screen(self, point):
        """Where a point landed in the last picture, (x, y), or None."""
        return self.sc.project(self.size, self.cam, point) if self.cam else None

    def scale(self, point):
        """How many pixels a tile is there."""
        a, b = self.on_screen(point), self.on_screen((point[0], point[1] + 1.0, point[2]))
        return abs(a[1] - b[1]) if a and b else 0.0


# What a Pokemon is -> where it changes.
BY_TYPE = {
    "GRASS": ("meadow", "forest"), "BUG": ("forest", "meadow"), "NORMAL": ("meadow", "flowers"), "FAIRY": ("flowers", "crystal"),
    "WATER": ("beach",), "FIRE": ("volcano",), "ICE": ("snow",), "ELECTRIC": ("charge",), "ROCK": ("canyon",), "GROUND": ("canyon",),
    "FIGHTING": ("canyon", "volcano"), "FLYING": ("meadow", "beach"), "PSYCHIC": ("altar",), "GHOST": ("altar", "forest"),
    "DARK": ("forest", "altar"), "POISON": ("forest",), "STEEL": ("crystal", "charge"), "DRAGON": ("temple",),
}


def for_types(game, types):
    """The place for a Pokemon of these types (its first one's, picked at random where there are two), or None."""
    for t in list(types or []) + ["NORMAL"]:
        ks = [k for k in BY_TYPE.get(str(t).upper(), ()) if usable(game, EVOLVE[k])]
        if ks:
            return EVOLVE[random.choice(ks)]
    return None


def _host(game):
    """The walked map under the screen on show, or None."""
    from src.states.systems.fly_scene import map_behind
    return map_behind(getattr(game, "current_state", None))


def where_you_stand(game, host=None):
    """The very spot you're on, where your map is a live 3D one (Jordan 12-20: "take the background from the place they come
    from"): the camera looks past the Pokemon the first way that's clear - north first, as the maps are made to be seen. None:
    a flat map, or walls and the map's edge all round."""
    try:
        host = host or _host(game)
        if host is None or getattr(game, "live3d", True) is False:
            return None
        got = host._live()
        sc = got[0] if got else None
        if sc is None or not sc.ready:
            return None
        x, y = host.player
        h = host._live_height(x, y)
        at = (float(x) + 0.5, float(sc.wz(x, y)) + 0.5, float(h or 0.0))
        for dist in (8.5, 6.0):
            for yaw in (0, 45, -45, 90, -90, 135, -135, 180):
                spot = Spot(game, {"at": at, "yaw": yaw, "pitch": 14, "dist": dist, "here": True}, sc=sc)
                if spot.clear():
                    return spot
    except Exception as e:   # (a map that can't say: the usual places)
        print(f"Where you stand: {e}")
    return None


def light(game):
    """The light of the hour where you are, or None."""
    try:
        from src.world import day_light
        return day_light.light(game, game.story_manager.get_current_region())
    except Exception:
        return None


class Still:
    """One picture of a place, for a page's stage: where a region's story starts (START), or a spec's (tint: its light). Drawn
    once, when it has loaded."""

    def __init__(self, game, region, spec=None, tint=None):
        self.game, self.region, self.spot, self.pic, self.tint = game, region, None, None, tint
        spec = spec or START.get(region)
        if spec is not None and usable(game, spec):
            try:
                self.spot = Spot(game, spec)
            except Exception as e:
                print(f"Place: {e}")

    def picture(self, size):
        """The place at this size, or None (still loading, or no 3D)."""
        if self.spot is not None:
            try:
                if self.spot.ready:
                    self.pic = self.spot.draw(size, tint=self.tint or (None if self.spot.spec.get("indoor") else light(self.game)), aim=(0.0, -0.5 if self.spot.spec.get("indoor") else 0.35)).copy()
                    self.release()
                else:
                    self.spot.step(0.02)
            except Exception as e:
                print(f"Place: {e}")
                self.release()
        return self.pic

    def release(self):
        if self.spot is not None:
            self.spot.release()
            self.spot = None


def flat(name, center, size, top=None, zoom=0):
    """A place with no 3D, from its map's own picture (assets/graphics/tiles/<name>.png, top over it): size cut out round center, at
    a whole number of times its pixels (zoom at least), or None. center: in the picture's pixels, or None for its middle."""
    root = os.path.join("assets", "graphics", "tiles")
    try:
        pic = pygame.image.load(os.path.join(root, *(name + ".png").split("/"))).convert()
        if top and os.path.exists(os.path.join(root, *(top + ".png").split("/"))):
            pic.blit(pygame.image.load(os.path.join(root, *(top + ".png").split("/"))).convert_alpha(), (0, 0))
    except (pygame.error, OSError):
        return None
    k = max(2, zoom, math.ceil(size[0] / pic.get_width()), math.ceil(size[1] / pic.get_height()))
    cut = pygame.Rect(0, 0, math.ceil(size[0] / k), math.ceil(size[1] / k))
    cut.center = center or pic.get_rect().center
    cut.clamp_ip(pic.get_rect())
    big = pygame.transform.scale(pic.subsurface(cut), (cut.w * k, cut.h * k))
    return big.subsurface((0, 0, *size)).copy()
