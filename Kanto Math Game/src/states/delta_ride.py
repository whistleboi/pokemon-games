"""The Delta Episode's ride into space (Hoenn G12 bundle D, 12-14; Jordan via the hub: "a 3D flight from the sky into space,
with Mega Rayquaza and the player as 2D sprites, then the meteoroid"). About 20 seconds, a tap skips it; then the Deoxys
battle (the Sky Pillar's "RIDE RAYQUAZA INTO SPACE": its boss's "cutscene": "delta_ride", route_encounters).

The stages are Omega Ruby's own cutscene models (kanto_handoff/oras_rom_tools/delta_ride_export.py -> assets/3d/hoenn_delta):
the Sky Pillar's apex over the sea of clouds, space with the planet below, the meteoroid in its 17 pieces (each a prop, so
they fly apart) and what comes out of it. You and Mega Rayquaza are 2D: the ride picture seen from behind (src/world/rides.py
"rayquaza_mega": its following sheet with you on its neck), as on the map.

  0 - 6 s    on the apex; Rayquaza rises with you through the sky, which darkens as you climb; a white flash
  6 - 13 s   space: the planet below, the meteoroid ahead, nearer and nearer; Rayquaza dives into it
  13 - 16 s  it shatters, the pieces tumbling out
  16 - 20 s  the thing at its heart darts about, then bursts - and the battle

Live 3D needs moderngl (a PC); without it (the phone) the same timeline plays over pictures baked from the same scenes
(assets/graphics/delta_ride/: dev/builders/bake_delta_ride.py)."""
import math
import os

import pygame

from src.config import FPS
from src.states.base import GameState

END = 20.0
RISE, SPACE, HIT, BURST = 6.0, 6.5, 13.0, 18.6
METEO_AT = (0.0, 120.0, -150.0)   # (where the meteoroid ends up, tiles: it drifts in to here)
METEO_K = 0.45                    # (its size: the model is 56 tiles across)
PIECES = 17
DART = ((0.0, 122.0, -150.0), (-9.0, 128.0, -146.0), (8.0, 116.0, -152.0), (-5.0, 113.0, -144.0), (6.0, 126.0, -148.0), (0.0, 121.0, -150.0))
NIGHT = (0.34, 0.40, 0.62)
AURA_K = 0.3     # (ORAS's aura model is 36 tiles long: about Rayquaza's length on the ride picture)
FIRE_YAW = 0.0


def _ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def _dir(game):
    return os.path.join(getattr(game.assets, "assets_dir", None) or "assets", "3d", "hoenn_delta")


def rider(game, col=0):
    """You on Mega Rayquaza from behind (the ride picture), or its following sheet's back alone."""
    try:
        from src.world import rides
        img = rides.picture(game, "rayquaza_mega", (0, -1), col)
        if img is not None:
            return img
    except Exception:
        pass
    try:
        sheet = pygame.image.load(os.path.join(game.assets.assets_dir, "graphics", "dungeon", "followers", "384_mega.png"))
        w, h = sheet.get_width() // 4, sheet.get_height() // 4
        cell = sheet.subsurface((col % 4 * w, 3 * h, w, h))
        return cell.subsurface(cell.get_bounding_rect()).copy()
    except (OSError, pygame.error):
        return None


class DeltaRide(GameState):
    def __init__(self, game, done=None):
        super().__init__(game)
        self.done = done
        self.t = 0.0
        self.over = False
        self._scenes = None
        self._pieces = []
        self._rider = {}
        self._live = None
        self._pics = {}

    # -- time -----------------------------------------------------------------------------------------------------------
    def handle_events(self, events):
        from src.states.story_scene import _is_tap
        for e in events:
            if _is_tap(e) or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                if self.t > 1.0:
                    self.t = max(self.t, END)

    def update(self):
        self.t += 1.0 / FPS
        if self.t >= END and not self.over:
            self.over = True
            self._release()
            if self.done:
                self.done()

    # -- what's where at time t ----------------------------------------------------------------------------------------
    def rider_at(self, t):
        if t < SPACE:
            u = max(0.0, (t - 1.2) / (RISE - 1.2))
            return (0.0, 6.6 + 125.0 * u * u, 1.0)
        s = t - SPACE
        z = 160.0 - 21.0 * s
        if t > HIT - 1.3:   # (the dive: into the meteoroid)
            u = _ease((t - (HIT - 1.3)) / 1.3)
            return _lerp((0.0, 120.0, z), (0.0, 120.0, METEO_AT[2] + 16.0), u)
        return (0.0, 120.0 - 2.0 * math.sin(s * 1.3), z)

    def meteo_at(self, t):
        u = _ease((t - SPACE) / (HIT - SPACE))
        return _lerp((0.0, 150.0, -340.0), METEO_AT, u)

    def camera(self, t):
        r = self.rider_at(t)
        if t < 1.2:
            return {"eye": (0.0, 10.5, 17.0), "target": (0.0, 7.5, 0.0), "fov": 55}
        if t < SPACE:
            u = _ease((t - 1.2) / 2.0)
            eye = _lerp((0.0, 10.5, 17.0), (r[0], r[1] - 14.0, r[2] + 22.0), u)
            return {"eye": eye, "target": (r[0], r[1] + 3.0, r[2]), "fov": 55}
        if t < HIT:
            return {"eye": (r[0] - 4.0, r[1] - 5.0, r[2] + 24.0), "target": self.meteo_at(t), "fov": 55}   # (over your shoulder at it)
        m = METEO_AT   # (after: pulled back, the shattered rock and what's in it)
        u = _ease((t - HIT) / 1.5)
        return {"eye": _lerp((0.0, 128.0, -90.0), (0.0, 130.0, -62.0), u), "target": (m[0], m[1] + 2.0, m[2]), "fov": 55}

    def pieces_at(self, t):
        """[(i, (x, y, z), (yaw, tilt, scale))]: the meteoroid's pieces - whole until the hit, then flying apart."""
        m = self.meteo_at(t) if t < HIT else METEO_AT
        spin = t * 9.0
        s = max(0.0, t - HIT)
        out = []
        for i in range(PIECES):
            c = self._centres[i] if self._centres else (0.0, 0.0, 0.0)
            a = 1.0 + 0.85 * s
            # (each piece about the meteoroid's own middle: pushed out along its own direction, turning)
            off = (c[0] * METEO_K * (a - 1), c[1] * METEO_K * (a - 1), c[2] * METEO_K * (a - 1))
            out.append((i, (m[0] + off[0], m[1] + off[1], m[2] + off[2]), (spin + (i * 37 * s), (i * 23 * s) % 360, METEO_K)))
        return out

    def delta_at(self, t):
        """The thing from the meteoroid: (x, y, z), scale - or None."""
        if t < HIT + 1.6 or t > BURST + 0.4:
            return None
        k = _ease((t - HIT - 1.6) / 0.8) * 3.4
        u = (t - HIT - 2.4) / 0.45
        if u < 0:
            return DART[0], k
        i = int(u)
        if i >= len(DART) - 1:
            return DART[-1], k
        return _lerp(DART[i], DART[i + 1], _ease(u - i)), k

    def flash(self, t):
        """White over everything: leaving the sky, the hit, the burst."""
        for at, up, down in ((SPACE - 0.5, 0.5, 0.6), (HIT, 0.15, 0.9), (BURST, 0.25, END - BURST)):
            if at - up <= t <= at:
                return (t - (at - up)) / up
            if at < t <= at + down:
                return 1.0 - (t - at) / down if at != BURST else 1.0
        return 0.0

    # -- 3D -------------------------------------------------------------------------------------------------------------
    @property
    def _centres(self):
        return [tuple(float(v) for v in ((p.lo + p.hi) / 2)) for p in self._pieces] if self._pieces else None

    def _load(self):
        if self._scenes is not None:
            return self._scenes
        self._scenes = {}
        from src.dungeon import live3d
        if not live3d.available(self.game):
            return self._scenes
        d = _dir(self.game)
        try:
            for k in ("sky", "space", "delta", "aura", "fire"):
                self._scenes[k] = live3d.Scene(os.path.join(d, k + ".npz"))
            self._pieces = [live3d.Scene(os.path.join(d, "meteo_%d.npz" % i)) for i in range(PIECES)]
        except Exception:
            self._release()
            self._scenes = {}
        return self._scenes

    def _release(self):
        for sc in list((self._scenes or {}).values()) + list(self._pieces):
            try:
                sc.release()
            except Exception:
                pass
        self._scenes, self._pieces = ({} if self._scenes is not None else None), []

    def live(self):
        """True when this plays in live 3D here."""
        if self._live is None:
            self._live = bool(self._load())
        return self._live

    def _you(self, t):
        col = int(t * 6) % 4
        if col not in self._rider:
            self._rider[col] = rider(self.game, col)
        return self._rider[col]

    def render3d(self, size, t):
        sc = self._scenes
        cam = dict(self.camera(t), clip=(0.5, 4000.0), t=t)
        sprites = []
        you = self._you(t)
        r = self.rider_at(t)
        if you is not None and t < HIT + 0.1:
            sprites.append((you, r, 6.0))
        if t < SPACE:
            u = max(0.0, (t - 1.2) / (RISE - 1.2))
            if u > 0:
                cam["night"] = _lerp((1.0, 1.0, 1.0), NIGHT, u)
            sc["sky"].props = []
            return sc["sky"].render(size, cam, sprites=sprites, sky=(150, 190, 235), backdrop=False)
        props = []
        if t < HIT + 0.1:   # (ORAS's own glow round Mega Rayquaza in space - spacebodyM, along its body, behind you)
            props.append((sc["aura"], (r[0], r[1] + 0.5, r[2] + 1.0), False, (90.0, 0.0, AURA_K)))
        if t < HIT:   # (and the meteoroid's burning trail - meteoM)
            m = self.meteo_at(t)
            props.append((sc["fire"], m, False, (FIRE_YAW, 0.0, METEO_K)))
        for i, at, turn in self.pieces_at(t):
            if i < len(self._pieces):
                props.append((self._pieces[i], at, False, turn))
        dl = self.delta_at(t)
        if dl is not None:
            props.append((sc["delta"], dl[0], False, (t * 140.0 % 360, 0.0, dl[1])))
        sc["space"].props = props
        sc["space"].prop_glows = True
        return sc["space"].render(size, cam, sprites=sprites, sky=(4, 4, 16), backdrop=False)

    # -- pictures (no live 3D: the phone) -------------------------------------------------------------------------------
    def _pic(self, name):
        if name not in self._pics:
            try:
                p = os.path.join(self.game.assets.assets_dir, "graphics", "delta_ride", name)
                img = pygame.image.load(p)
                self._pics[name] = img.convert_alpha() if pygame.display.get_surface() is not None else img
            except (OSError, pygame.error, AttributeError):
                self._pics[name] = None
        return self._pics[name]

    def render2d(self, size, t):
        w, h = size
        out = pygame.Surface(size)
        you = self._you(t)
        if t < SPACE:
            u = max(0.0, (t - 1.2) / (RISE - 1.2))
            bg = self._pic("apex.jpg")
            out.fill(tuple(int(c) for c in _lerp((70, 140, 215), (14, 22, 60), u)))   # (the sky above the picture as it drops)
            if bg is not None:   # (the apex drops away below as you rise)
                k = 1.0 + 0.6 * u
                img = pygame.transform.smoothscale(bg, (int(w * k), int(h * k)))
                out.blit(img, ((w - img.get_width()) // 2, int(h * 1.4 * u * u) - (img.get_height() - h) // 2))
            shade = pygame.Surface(size, pygame.SRCALPHA)
            shade.fill((10, 16, 50, int(170 * u)))
            out.blit(shade, (0, 0))
            if you is not None:
                k = h * 0.34 / you.get_height()
                img = pygame.transform.scale(you, (int(you.get_width() * k), int(you.get_height() * k)))
                out.blit(img, ((w - img.get_width()) // 2, int(h * (0.52 - 0.18 * u)) - img.get_height() // 2))
            return out
        bg = self._pic("space.jpg")
        if bg is not None:
            out.blit(pygame.transform.smoothscale(bg, size), (0, 0))
        else:
            out.fill((6, 6, 20))
        cx, cy = w // 2, int(h * 0.42)
        meteo = self._pic("meteo.png")
        if meteo is not None:
            if t < HIT:
                k = 0.06 + 0.5 * _ease((t - SPACE) / (HIT - SPACE))
                img = pygame.transform.rotozoom(meteo, t * 9.0, k * h / meteo.get_height())
                out.blit(img, img.get_rect(center=(cx, cy)))
            else:   # (four quarters flying apart, turning)
                s = t - HIT
                mw, mh = meteo.get_size()
                for qi, (qx, qy) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))):
                    q = meteo.subsurface((qx * mw // 2, qy * mh // 2, mw // 2, mh // 2))
                    img = pygame.transform.rotozoom(q, s * (40 + 25 * qi) * (1 if qi % 2 else -1), 0.56 * h / mh)
                    d = (s * w * 0.22 * (qx * 2 - 1), s * h * 0.2 * (qy * 2 - 1))
                    out.blit(img, img.get_rect(center=(cx + d[0] + (qx - 0.5) * 0.28 * h, cy + d[1] + (qy - 0.5) * 0.28 * h)))
        dl = self.delta_at(t)
        delta = self._pic("delta.png")
        if dl is not None and delta is not None:
            x, y, _z = dl[0]
            img = pygame.transform.rotozoom(delta, 0, dl[1] * 0.08 * h / delta.get_height())
            out.blit(img, img.get_rect(center=(cx + int(x * w / 40), cy - int((y - 120) * h / 30))))
        if you is not None and t < HIT + 0.1:
            u = _ease((t - (HIT - 1.3)) / 1.3) if t > HIT - 1.3 else 0.0
            k = h * (0.4 - 0.3 * u) / you.get_height()
            img = pygame.transform.scale(you, (int(you.get_width() * k), int(you.get_height() * k)))
            out.blit(img, img.get_rect(center=(cx, int(h * (0.78 - 0.34 * u)))))
            aura = self._pic("aura.png")   # (ORAS's own glow, baked: added over the picture)
            if aura is not None:
                k2 = img.get_height() * 1.8 / aura.get_height()
                g = pygame.transform.smoothscale(aura, (int(aura.get_width() * k2), int(aura.get_height() * k2)))
                out.blit(g, g.get_rect(center=(cx, int(h * (0.78 - 0.34 * u)))), special_flags=pygame.BLEND_ADD)
        return out

    # -- drawing --------------------------------------------------------------------------------------------------------
    def frame(self, size, t):
        """The picture at time t (seconds), without the white flash."""
        if self.live():
            try:
                return self.render3d(size, t)
            except Exception:
                self._live = False
        return self.render2d(size, t)

    def draw(self):
        screen = self.game.screen
        size = screen.get_size()
        t = min(self.t, END - 0.01)
        screen.blit(self.frame(size, t), (0, 0))
        f = self.flash(t)
        if f > 0:
            veil = pygame.Surface(size, pygame.SRCALPHA)
            veil.fill((255, 255, 255, int(255 * min(1.0, f))))
            screen.blit(veil, (0, 0))
        if self.t < 1.0:   # (fading in from black)
            veil = pygame.Surface(size, pygame.SRCALPHA)
            veil.fill((0, 0, 0, int(255 * (1.0 - self.t))))
            screen.blit(veil, (0, 0))
