"""The Delta Episode's ending (Hoenn G12 bundle D, 12-14; Jordan via the hub: (A) "each place's own ORAS 3D model is the
stage and our 2D people play on it, the same way as the space ride", Zinnia's letter on Sky Pillar and the meteor shower
included). Bulbapedia's order (ORAS's Delta Episode page): back on the Sky Pillar Aster brings Zinnia's goodbye letter;
then the Space Center sees the meteoroid gone, Wally sets off again, this version's admin finds the leader, Steven and
Wallace talk it over, Zinnia lets her burden go, your parents talk about the two of you; the meteor shower at the Space
Center with your rival; home to Littleroot. The words are ours.

The stages are Omega Ruby's own maps (kanto_handoff/oras_map_tools/oexport3d.py -> assets/3d/hoenn_delta/end_*.npz) and
the apex from the ride's cutscene models (sky.npz). Everyone on them is a 2D walking sheet standing in the 3D place.
A tap moves to the next shot; Escape skips the rest. Without live 3D (the phone) the same shots play over pictures baked
from the same stages and cameras (assets/graphics/delta_ending/<shot>.jpg + spots.json: dev/builders/bake_delta_ending.py)."""
import json
import math
import os
import random

import pygame

from src.config import FPS
from src.states.base import GameState

H = 1.75   # (a person's height in tiles)
NIGHT = (0.36, 0.42, 0.66)

# Each shot: stage (npz in assets/3d/hoenn_delta, or {"OMEGA_RUBY": ..., "ALPHA_SAPPHIRE": ...}), eye from -> to and
# target (tiles; eye moves over the shot), the cast [(sheet or token, (x, z), facing row 0 down 1 left 2 right 3 up)],
# the caption lines (shown one after another), how long, and extras: night tint, meteors, the letter card.
SHOTS = [
    {"key": "apex", "stage": "sky", "eye": ((3.5, 9.6, 12.0), (2.0, 8.9, 9.0)), "target": (0.0, 6.9, 0.5),
     "cast": [("@player", (0.7, 2.2, 6.6), 3), ("mon:293", (-0.9, 0.6, 6.6), 0)], "secs": 13.0, "letter": True,
     "lines": ["You landed back on the top of Sky Pillar. Zinnia was gone - only Aster waited, a letter in its mouth.",
               "Aster dropped the letter at your feet."]},
    {"key": "space_center", "stage": "end_space_center", "eye": ((20.0, 7.0, 27.0), (20.0, 6.0, 24.0)), "target": (20.0, 0.0, 14.5),
     "cast": [("em_46.png", (26.8, 11.5), 1), ("kx_scientist_f.png", (26.8, 15.0), 1), ("em_46.png", (13.2, 13.0), 2),
              ("em_46.png", (20.1, 15.4), 3)],
     "lines": ["Mossdeep Space Center: one by one the screens cleared. The meteoroid was simply... gone.",
               "The scientists cheered, and Cozmo started on his report."]},
    {"key": "wally", "stage": "end_petalburg", "eye": ((12.0, 6.5, 47.0), (10.5, 5.5, 44.0)), "target": (9.0, 0.5, 37.0),
     "cast": [("g5_hoenn_wally.png", (8.5, 39.0), 0), ("g5_hoenn_norman.png", (10.5, 39.5), 1)],
     "lines": ["Petalburg: Wally had his Key Stone back - you'd brought it home from the hideout.",
               "Norman gave him tickets to the Battle Resort, and Wally set off on a new journey."]},
    {"key": "hideout", "stage": {"OMEGA_RUBY": "end_magma_hideout", "ALPHA_SAPPHIRE": "end_aqua_hideout"},
     "eye": ((17.0, 6.0, 61.0), (16.0, 5.0, 59.0)), "target": (15.5, 0.5, 52.0),
     "cast": [("@leader", (15.5, 50.8), 0), ("@admin_b", (15.5, 54.3), 3)],
     "lines": ["In the hideout, {admin_b} came back to {leader} with nothing to steal and nothing to hide.",
               "{leader} didn't scold. The team would start again - and this time, do some good."]},
    {"key": "sootopolis", "stage": "end_sootopolis", "eye": ((47.5, 9.0, 33.0), (47.5, 7.5, 29.0)), "target": (47.5, 3.0, 21.0),
     "cast": [("g5_hoenn_steven.png", (46.3, 22.0), 2), ("g5_hoenn_wallace.png", (48.7, 22.0), 1)],
     "lines": ["Sootopolis: Steven and Wallace looked up at the clear sky.",
               "Steven: I thought I was ready for anything. That kid showed me how much I still have to learn."]},
    {"key": "meteor_falls", "stage": "end_meteor_falls", "eye": ((21.5, 0.5, 63.5), (20.5, -0.3, 61.0)), "target": (19.8, -4.5, 50.0),
     "cast": [("g5_zinnia.png", (19.3, 55.5), 3), ("mon:293", (20.6, 55.7), 3)],
     "lines": ["Meteor Falls: Zinnia stood by the water, Aster at her side.",
               "Zinnia: The Lorekeeper's job is done. Now I get to find out who I am without it."]},
    {"key": "parents", "stage": "end_littleroot", "eye": ((21.2, 3.6, 21.5), (20.8, 3.2, 20.0)), "target": (20.6, 1.0, 15.5),
     "cast": [("b2_mom.png", (19.6, 15.5), 2), ("em_64.png", (21.6, 15.5), 1)],
     "lines": ["Littleroot: Mom and Professor Birch talked about their two kids.",
               "Mom: They grow up so fast. Off saving the world before we've even finished unpacking!"]},
    {"key": "shower", "stage": "end_mossdeep", "eye": ((95.0, 1.8, 17.5), (95.0, 2.0, 16.5)), "target": (95.0, 5.2, -10.0), "fov": 60,
     "cast": [("@player", (94.3, 9.5), 3), ("@rival", (95.7, 9.5), 3)], "night": True, "meteors": True, "secs": 11.0,
     "lines": ["That night you met {rival} at the Space Center to watch the Litleonid meteor shower.",
               "{rival}: Make a wish, quick! ...What did you wish for?"]},
    {"key": "home", "stage": "end_littleroot", "eye": ((22.6, 4.6, 25.0), (22.6, 4.0, 22.5)), "target": (22.6, 1.0, 16.0),
     "cast": [("@player", (21.8, 17.5), 3), ("@rival", (23.4, 17.5), 3), ("b2_mom.png", (21.6, 15.0), 0), ("em_64.png", (23.6, 15.0), 0)],
     "lines": ["Then home to Littleroot, where everyone was waiting for you."]},
]
LETTER = ["Thank you. Rayquaza and you saved this world - and freed me, too.",
          "The Lorekeepers carried this for so long. Now I get to put it down.",
          "I'm going to go see the sky for myself. Maybe we'll meet again.",
          "- Zinnia"]


def _ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def _lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def version(game):
    try:
        from src.world import hoenn
        return hoenn.version(game.story_manager) or "OMEGA_RUBY"
    except Exception:
        return "OMEGA_RUBY"


def stage_of(game, shot):
    st = shot["stage"]
    return st.get(version(game), st["OMEGA_RUBY"]) if isinstance(st, dict) else st


def words(game):
    out = {"player_name": "you", "rival": "your friend", "leader": "Maxie", "admin_b": "Courtney"}
    try:
        from src.world import hoenn
        w = hoenn.words(game.story_manager)
        out.update(leader=w["leader"].split("/")[0], admin_b=w["admin_b"].split("/")[0])
    except Exception:
        pass
    try:
        out["player_name"] = game.story_manager.player_name or out["player_name"]
    except Exception:
        pass
    who = str(getattr(game, "rival_character", "") or "").lower()
    if who:
        out["rival"] = who.title()
    return out


def sheet_for(game, token):
    """A walking sheet file for a cast token: "@player", or a scene token ("@rival", "@leader", "@admin_b"), or a file / "mon:"."""
    if token == "@player":
        who = str(getattr(game, "player_character", "") or "").lower()
        try:
            d = json.load(open(os.path.join(game.assets.assets_dir, "data", "dungeon_sprites.json"), encoding="utf-8"))
            return (d.get("players") or {}).get(who) or "em_0.png"
        except (OSError, ValueError, AttributeError):
            return "em_0.png"
    if token == "@leader":   # (the Gen 5 looks of this version's leader)
        return "g5_hoenn_archie.png" if version(game) == "ALPHA_SAPPHIRE" else "g5_hoenn_maxie.png"
    try:
        from src.states.overworld.dungeon import scene_sheet
        return scene_sheet(game, token)
    except Exception:
        return token


def figure(game, token, row=0, frame=0):
    """A person (or Pokemon) standing: one cell of its walking sheet, cropped."""
    sheet = sheet_for(game, token)
    try:
        if str(sheet).startswith("mon:"):
            from src.states.overworld.soaring3d import follower
            return follower(game, int(str(sheet)[4:].split(":")[0]), 64, row=row, frame=frame)
        from src.core.sprite_paths import char_sheet
        img = pygame.image.load(char_sheet(game, sheet))
        if pygame.display.get_surface() is not None:
            img = img.convert_alpha()
        cw, ch = img.get_width() // 4, img.get_height() // 4
        cell = img.subsurface((frame % 4 * cw, row * ch, cw, ch))
        box = cell.get_bounding_rect()
        return cell.subsurface(box).copy() if box.w and box.h else cell.copy()
    except Exception:
        return None


STAR_TURN = (90.0, 30.0)   # (the flame seen side on, tipped: a streak heading down to the left)
STAR_GO = (-14.0, -8.0, 0.0)   # (tiles it travels in its life)
STAR_K = 0.3   # (its size at its brightest: the 50-tile flame model to a few tiles)


def stars(t, seed=7):
    """The Litleonid meteor shower (Jordan 12-14: "ORAS's own meteoM fire-trail model, small and many"): the flame of the
    meteoroid's own burning trail (assets/3d/hoenn_delta/star.npz - fire.npz's flame part, ORAS model 920) streaking over
    Mossdeep's sky: [((x, y, z), size 0..1)] of those alight at t, each flaring up and dying away over its life."""
    rnd = random.Random(seed)
    out = []
    for _ in range(110):
        start, life = rnd.uniform(0, 11.0), rnd.uniform(0.7, 1.1)
        x0, y0, z0 = rnd.uniform(80.0, 125.0), rnd.uniform(18.0, 34.0), rnd.uniform(-50.0, -36.0)
        u = (t - start) / life
        if 0 <= u <= 1:
            out.append(((x0 + STAR_GO[0] * u, y0 + STAR_GO[1] * u, z0 + STAR_GO[2] * u), math.sin(math.pi * u)))
    return out


def meteors(size, t, cam, star_img, seed=7):
    """The phone's shower: the same stars, as the baked picture of ORAS's flame (assets/graphics/delta_ending/star.png),
    placed where the 3D camera would see them."""
    layer = pygame.Surface(size)
    if star_img is None:
        return layer
    from src.dungeon import live3d
    try:
        mvp = live3d._mvp(size, cam)   # (the camera's sums only: numpy, no card needed)
    except Exception:
        return layer
    for (x, y, z), k in stars(t, seed):
        q = mvp @ live3d.np.array([x, y, z, 1.0])
        if q[3] <= 1e-6:
            continue
        p = ((q[0] / q[3] + 1) * size[0] / 2, (1 - q[1] / q[3]) * size[1] / 2)
        s = max(2, int(size[1] * 0.12 * k))
        img = pygame.transform.smoothscale(star_img, (s, s))
        layer.blit(img, (int(p[0] - s / 2), int(p[1] - s / 2)))
    return layer


class DeltaEnding(GameState):
    def __init__(self, game, done=None):
        super().__init__(game)
        self.done = done
        self.i = 0            # (the shot)
        self.t = 0.0          # (seconds into it)
        self.over = False
        self._scenes = {}
        self._live = None
        self._figs = {}
        self._pics = {}
        self._props = {}
        self._spots = None
        self._font = None
        self.words = words(game)

    # -- time -----------------------------------------------------------------------------------------------------------
    def secs(self, i=None):
        return float(SHOTS[self.i if i is None else i].get("secs", 8.0))

    def handle_events(self, events):
        from src.states.story_scene import _is_tap
        for e in events:
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                self._finish()
            elif _is_tap(e) and self.t > 0.6:
                self._next()

    def _next(self):
        if self.i + 1 >= len(SHOTS):
            self._finish()
            return
        self.i, self.t = self.i + 1, 0.0

    def _finish(self):
        if self.over:
            return
        self.over = True
        self._release()
        if self.done:
            self.done()

    def update(self):
        if self.over:
            return
        self.t += 1.0 / FPS
        if self.t >= self.secs():
            self._next()

    # -- 3D -------------------------------------------------------------------------------------------------------------
    def live(self):
        if self._live is None:
            try:
                from src.dungeon import live3d
                self._live = bool(live3d.available(self.game))
            except Exception:
                self._live = False
        return self._live

    def _scene(self, name):
        if name not in self._scenes:
            for k in [k for k in self._scenes if k != name]:   # (one stage at a time: they're big)
                try:
                    self._scenes.pop(k).release()
                except Exception:
                    pass
            from src.dungeon import live3d
            self._scenes[name] = live3d.Scene(os.path.join(self.game.assets.assets_dir, "3d", "hoenn_delta", name + ".npz"))
        return self._scenes[name]

    def _prop(self, name):
        key = "prop:" + name
        if key not in self._props:
            from src.dungeon import live3d
            self._props[key] = live3d.Scene(os.path.join(self.game.assets.assets_dir, "3d", "hoenn_delta", name + ".npz"))
        return self._props[key]

    def _release(self):
        for sc in self._props.values():
            try:
                sc.release()
            except Exception:
                pass
        self._props = {}
        for sc in self._scenes.values():
            try:
                sc.release()
            except Exception:
                pass
        self._scenes = {}

    def _fig(self, token, row, frame=0):
        key = (token, row, frame)
        if key not in self._figs:
            self._figs[key] = figure(self.game, token, row, frame)
        return self._figs[key]

    def camera(self, i, t):
        s = SHOTS[i]
        u = _ease(t / self.secs(i))
        return {"eye": _lerp(s["eye"][0], s["eye"][1], u), "target": s["target"], "fov": s.get("fov", 50)}

    def placed(self, i, sc=None):
        """[(token, row, (x, y, z), height)]: the shot's cast on the ground of its stage."""
        out = []
        for token, xz, row in SHOTS[i]["cast"]:
            (x, z), y = xz[:2], (xz[2] if len(xz) > 2 else None)   # (a height of its own: the apex, where the cutscene model has no floor to stand on)
            if y is None and sc is not None:
                try:
                    y = sc.ground_under(x, z)
                except Exception:
                    y = None
            if y is None:
                y = self._spot_y(i, len(out))
            out.append((token, row, (x, float(y or 0.0), z), H * (0.55 if str(sheet_for(self.game, token)).startswith("mon:") else 1.0)))
        return out

    def _spot_y(self, i, k):
        sp = self.spots().get(SHOTS[i]["key"]) or {}
        ys = sp.get("y") or []
        return ys[k] if k < len(ys) else 0.0

    def render3d(self, size, i, t):
        s = SHOTS[i]
        sc = self._scene(stage_of(self.game, s))
        cam = dict(self.camera(i, t), clip=(0.3, 3000.0), t=t)
        if s.get("night"):
            cam["night"] = NIGHT
        frame = int(t * 3) % 2 * 2 if s.get("key") == "apex" else 0
        sprites = [(self._fig(tok, row, frame if tok.startswith("mon:") else 0), at, h) for tok, row, at, h in self.placed(i, sc)]
        sky = (10, 14, 40) if s.get("night") else (150, 190, 235)
        sc.props, sc.prop_glows = [], False
        if s.get("meteors"):   # (ORAS's own flame, small and many)
            star = self._prop("star")
            sc.props = [(star, at, False, (STAR_TURN[0], STAR_TURN[1], STAR_K * k)) for at, k in stars(t)]
            sc.prop_glows = True
        return sc.render(size, cam, sprites=sprites, sky=sky, backdrop=s["stage"] == "sky")

    # -- pictures (no live 3D) -----------------------------------------------------------------------------------------
    def spots(self):
        if self._spots is None:
            try:
                self._spots = json.load(open(os.path.join(self.game.assets.assets_dir, "graphics", "delta_ending", "spots.json"), encoding="utf-8"))
            except (OSError, ValueError, AttributeError):
                self._spots = {}
        return self._spots

    def _pic(self, name):
        if name not in self._pics:
            try:
                img = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "delta_ending", name))
                self._pics[name] = img.convert() if pygame.display.get_surface() is not None else img
            except (OSError, pygame.error, AttributeError):
                self._pics[name] = None
        return self._pics[name]

    def render2d(self, size, i, t):
        """The baked stage (a little zoom for the camera's move), the cast where the bake put them."""
        s = SHOTS[i]
        w, h = size
        out = pygame.Surface(size)
        out.fill((10, 14, 40) if s.get("night") else (110, 160, 220))
        name = s["key"] + ("_" + version(self.game).lower() if isinstance(s["stage"], dict) else "")
        bg = self._pic(name + ".jpg")
        k = 1.0 + 0.06 * _ease(t / self.secs(i))
        if bg is not None:
            img = pygame.transform.smoothscale(bg, (int(w * k), int(h * k)))
            out.blit(img, ((w - img.get_width()) // 2, (h - img.get_height()) // 2))
        sp = (self.spots().get(name) or {}).get("at") or []
        frame = int(t * 3) % 2 * 2 if s.get("key") == "apex" else 0
        for n, (tok, _xz, row) in enumerate(s["cast"]):
            if n >= len(sp):
                break
            fx, fy, fh = sp[n]   # (feet x, y and height, as parts of the picture)
            fig = self._fig(tok, row, frame if tok.startswith("mon:") else 0)
            if fig is None:
                continue
            ph = max(4, int(fh * h * k))
            img = pygame.transform.scale(fig, (max(1, int(fig.get_width() * ph / fig.get_height())), ph))
            px, py = w / 2 + (fx * w - w / 2) * k, h / 2 + (fy * h - h / 2) * k
            out.blit(img, (int(px - img.get_width() / 2), int(py - ph)))
        return out

    # -- drawing --------------------------------------------------------------------------------------------------------
    def frame(self, size, i, t):
        if self.live():
            try:
                return self.render3d(size, i, t)
            except Exception:
                self._live = False
        return self.render2d(size, i, t)

    def caption(self, i, t):
        lines = SHOTS[i]["lines"]
        n = min(len(lines) - 1, int(t / (self.secs(i) / len(lines))))
        text = lines[n]
        for k, v in self.words.items():
            text = text.replace("{" + k + "}", str(v))
        return text

    def _fonts(self):
        if self._font is None:
            try:
                self._font = self.game.assets.get_font(max(14, self.game.screen.get_height() // 28))
            except Exception:
                self._font = pygame.font.Font(None, 30)
        return self._font

    def _box(self, screen, text):
        from src.states.story_scene import _wrap
        w, h = screen.get_size()
        f = self._fonts()
        rows = _wrap(f, text, w - 120)
        bh = 24 + len(rows) * (f.get_height() + 4)
        band = pygame.Surface((w, bh), pygame.SRCALPHA)
        band.fill((8, 10, 24, 200))
        screen.blit(band, (0, h - bh))
        for n, r in enumerate(rows):
            screen.blit(f.render(r, True, (240, 240, 250)), (60, h - bh + 12 + n * (f.get_height() + 4)))

    def letter_card(self, size):
        """Zinnia's letter as a sheet out of the Journal (Jordan 12-14: "keep the parchment card, restyled to match the
        Journal's look: its folklore page, paper and type") - the notebook's aged parchment, foxed and grained, ink vines
        in its corners, the version's woodcut faint behind the words (ruby or sapphire), an illuminated heading in the
        Journal's small capitals, the words in its handwriting, signed at the foot. ORAS itself shows the letter only
        as message-window text (no letter model in the game), so the sheet is the Journal's own art, not a new drawing."""
        from src.ui import book
        from src.states.story_scene import _wrap
        w, h = size
        key = ("letter", w, h, version(self.game))
        if key in self._figs:
            return self._figs[key]
        pw = int(w * 0.64)
        f, sig, cap = book.hand(self.game, max(18, h // 26)), book.hand(self.game, max(22, h // 21)), max(16, h // 34)
        body = [_wrap(f, para, pw - 96) for para in LETTER[:-1]]
        ph = 64 + int(cap * 1.45) + 30 + sum(len(r) * (f.get_height() + 2) + 10 for r in body) + sig.get_height() + 40
        card = pygame.Surface((pw, ph), pygame.SRCALPHA)
        pygame.draw.rect(card, book.PARCH, card.get_rect(), border_radius=6)
        grain = pygame.Surface((pw, ph), pygame.SRCALPHA)
        rnd = random.Random(19)
        for i in range(14):   # (as the Journal's pages: browned edges, foxing, the grain)
            pygame.draw.rect(grain, (140, 100, 50, 7), card.get_rect().inflate(-i * 3, -i * 3), 3, border_radius=6)
        for _ in range(18):
            r = rnd.choice((2, 2, 3, 4, 6, 12))
            pygame.draw.circle(grain, (150, 104, 52, 14 if r > 6 else 26), (rnd.randrange(pw), rnd.randrange(ph)), r)
        for _ in range(700):
            grain.set_at((rnd.randrange(pw), rnd.randrange(ph)), (120, 90, 50, rnd.randrange(10, 26)))
        name, colour = book.MOTIFS["HOENN"][0 if version(self.game) == "OMEGA_RUBY" else 1]
        book._motif(grain, name, colour, pw // 2, ph // 2 + 10, min(pw, ph) // 3)
        ink = (96, 70, 44, 150)
        for x, y, sx, sy in ((14, 14, 1, 1), (pw - 15, 14, -1, 1), (14, ph - 15, 1, -1), (pw - 15, ph - 15, -1, -1)):
            book._vine(grain, x, y, sx, sy, ink)
        card.blit(grain, (0, 0))
        y = 40
        wide = book.initial(pygame.Surface((pw, ph), pygame.SRCALPHA), "A Letter", 0, y, book.COVERS["HOENN"], self.game, size=cap)
        head = book.initial(card, "A Letter", (pw - wide.w) // 2, y, book.COVERS["HOENN"], self.game, size=cap)   # (centred)
        y = head.bottom + 12
        book.orn_rule(card, 70, pw - 70, y, book.MUTED)
        y += 18
        for para in body:
            for r in para:
                book.text(card, r, f, 48, y, book.INK)
                y += f.get_height() + 2
            y += 10
        book.text(card, LETTER[-1], sig, pw - 52, y + 4, book.INK, align="right")   # (signed at the foot, on the right)
        self._figs[key] = card
        return card

    def _letter(self, screen, u):
        """Zinnia's letter, unfolding over the apex."""
        w, h = screen.get_size()
        card = self.letter_card((w, h)).copy()
        shadow = pygame.Surface(card.get_size(), pygame.SRCALPHA)
        shadow.fill((0, 0, 0, 90))
        card.set_alpha(int(255 * u))
        shadow.set_alpha(int(255 * u * 0.6))
        x, y = (w - card.get_width()) // 2, int(h * 0.06 + (1 - u) * 30)
        screen.blit(shadow, (x + 6, y + 8))
        screen.blit(card, (x, y))

    def draw(self):
        screen = self.game.screen
        size = screen.get_size()
        i, t = self.i, min(self.t, self.secs() - 0.01)
        screen.blit(self.frame(size, i, t), (0, 0))
        s = SHOTS[i]
        if s.get("meteors") and not self.live():   # (the phone: the baked flame over the picture; live, they're in the 3D sky)
            cam = dict(self.camera(i, t), clip=(0.3, 3000.0))
            screen.blit(meteors(size, t, cam, self._pic("star.png")), (0, 0), special_flags=pygame.BLEND_ADD)
        if s.get("letter") and t > 6.0:
            self._letter(screen, _ease((t - 6.0) / 0.8))
        else:
            self._box(screen, self.caption(i, t))
        fade = min(1.0, t / 0.5, (self.secs() - t) / 0.5)   # (each shot fades in from black and out to it)
        if fade < 1.0:
            veil = pygame.Surface(size, pygame.SRCALPHA)
            veil.fill((0, 0, 0, int(255 * (1.0 - max(0.0, fade)))))
            screen.blit(veil, (0, 0))
