"""The Poke Finder (Sun / Moon / Ultra Sun / Ultra Moon's camera; Alola after closing, ROADMAP_ALOLA A5, 12-02).

At a photo spot (Bulbapedia's Rotom Dex page lists USUM's 21, each with its own Pokemon) you look through the Rotom
Dex: the spot's Pokemon wander about the scene, and you aim the viewfinder and take six photos. Each photo scores
Thumbs-ups: a Pokemon in the frame, bigger the nearer the centre and the closer you've zoomed. The Thumbs-ups add to
your total, and the total upgrades the Poke Finder as in the games: Ver. 2 at 1,500 (zoom), Ver. 3 at 10,000 (more
zoom), Ver. 4 at 100,000 (most zoom). (Ver. 5's calling Pokemon over is left out.) Our math: none - this one is a
camera. Played from a spot's event {"minigame": "poke_finder", "spot": its name, "mons": [species, ...]}
(common._run_story_event); the best photo of each spot is kept (story flag poke_finder_best_<spot>).
"""
import math
import os

import pygame

from src.config import FPS
from src.minigames.base import Minigame
from src.ui import theme

SHOTS = 6
TOTAL_FLAG = "poke_finder_likes"
BEST_FLAG = "poke_finder_best_%s"
VERSIONS = ((1, 0), (2, 1500), (3, 10000), (4, 100000))   # (version, Thumbs-ups needed)
ZOOMS = {1: (1.0,), 2: (1.0, 1.5), 3: (1.0, 1.5, 2.0), 4: (1.0, 1.5, 2.0, 2.5)}


def version(likes):
    return max(v for v, need in VERSIONS if likes >= need)


def photo_score(mons, frame, zoom):
    """Thumbs-ups for one photo: each Pokemon whose middle is in the frame - near the centre counts most, and zooming
    makes it bigger in the shot."""
    cx, cy = frame.center
    half = max(1.0, math.hypot(frame.w / 2, frame.h / 2))
    total = 0
    for m in mons:
        if not frame.collidepoint(m["x"], m["y"]):
            continue
        near = 1.0 - min(1.0, math.hypot(m["x"] - cx, m["y"] - cy) / half)
        total += int(40 + 160 * near * near * zoom)
    if total and sum(1 for m in mons if frame.collidepoint(m["x"], m["y"])) > 1:
        total = int(total * 1.2)   # (two or more in one shot)
    return total


class PokeFinder(Minigame):
    key = "poke_finder"
    title = "Poke Finder"
    how = ("Look through the Rotom Dex! Move the viewfinder onto a Pokemon and take a photo - the nearer the middle "
           "(and the closer you zoom), the more Thumbs-ups. Six photos!")
    controls = (("Drag / tap", "Aim the viewfinder"), ("Tap SNAP", "Take a photo"), ("Tap ZOOM", "Zoom (Ver. 2 up)"),
                ("Arrow keys", "Aim"), ("Space", "Take a photo"), ("Z", "Zoom"))
    accent = (230, 90, 60)
    in_pool = False
    win_line = "Photos saved!"

    def __init__(self, game, on_done, spot="", mons=(25,), **kw):
        self.spot = str(spot or "spot")
        self.mons_ids = [int(m) for m in (mons or [25])]
        super().__init__(game, on_done, **kw)

    def goal_text(self):
        return f"Photos: {self.shots} / {SHOTS}"

    def progress(self):
        return self.shots, SHOTS

    # ---- a session
    def setup(self):
        story = self.game.story_manager
        self.ver = version(int(story.story_flags.get(TOTAL_FLAG, 0) or 0))
        self.zooms = ZOOMS[self.ver]
        self.zi = 0
        self.shots = 0
        self.likes = 0
        self.best = 0
        self.flash = 0
        self.popups = []
        a = self.area
        self.aim = [a.centerx, a.centery]
        n = min(5, max(3, len(self.mons_ids)))
        ids = [self.mons_ids[i % len(self.mons_ids)] for i in range(n)]
        self.rng.shuffle(ids)
        self.mons = [{"id": sid, "x": self.rng.uniform(a.left + 80, a.right - 80),
                      "y": self.rng.uniform(a.top + a.h * 0.45, a.bottom - 60),
                      "vx": self.rng.choice((-1, 1)) * self.rng.uniform(0.6, 1.8), "t": self.rng.uniform(0, 6)} for sid in ids]
        self.final_msg = ""

    def _frame(self):
        w = int(360 / self.zooms[self.zi])
        h = int(240 / self.zooms[self.zi])
        r = pygame.Rect(0, 0, w, h)
        r.center = (int(self.aim[0]), int(self.aim[1]))
        r.clamp_ip(self.area)
        return r

    def _snap_rect(self):
        return pygame.Rect(self.W - 220, self.area.bottom - 130, 190, 100)

    def _zoom_rect(self):
        return pygame.Rect(self.W - 220, self.area.bottom - 250, 190, 90)

    def snap(self):
        if self.shots >= SHOTS or self.flash:
            return
        got = photo_score(self.mons, self._frame(), self.zooms[self.zi])
        self.shots += 1
        self.likes += got
        self.best = max(self.best, got)
        self.flash = int(0.25 * FPS)
        f = self._frame()
        self.popups.append([f.centerx, f.top - 10, (f"{got} Thumbs-ups!" if got else "Nothing in the shot..."), int(1.2 * FPS)])
        if self.shots >= SHOTS:
            self.finish()

    def zoom(self):
        if len(self.zooms) > 1:
            self.zi = (self.zi + 1) % len(self.zooms)

    def finish(self):
        story = self.game.story_manager
        before = int(story.story_flags.get(TOTAL_FLAG, 0) or 0)
        after = before + self.likes
        story.story_flags[TOTAL_FLAG] = after
        bf = BEST_FLAG % self.spot
        best = int(story.story_flags.get(bf, 0) or 0)
        msg = f"{self.likes} Thumbs-ups! (Total {after:,})"
        if self.best > best:
            story.story_flags[bf] = self.best
            msg += " Your best photo here yet!"
        v0, v1 = version(before), version(after)
        if v1 > v0:
            msg += f" The Poke Finder upgraded to Ver. {v1} - it can zoom closer now!"
        self.final_msg = msg
        self.win()

    def win(self):
        super().win()
        self.message = self.final_msg or self.win_line

    # ---- input
    def on_tap(self, pos):
        if self._snap_rect().collidepoint(pos):
            return self.snap()
        if self._zoom_rect().collidepoint(pos):
            return self.zoom()
        self.aim = [pos[0], pos[1]]

    def on_motion(self, pos):
        if pygame.mouse.get_pressed()[0] and not self._snap_rect().collidepoint(pos) and not self._zoom_rect().collidepoint(pos):
            self.aim = [pos[0], pos[1]]

    def on_key(self, key):
        if key == pygame.K_SPACE:
            self.snap()
        elif key == pygame.K_z:
            self.zoom()

    def step(self):
        keys = pygame.key.get_pressed()
        dx = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 8
        dy = (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * 8
        a = self.area
        self.aim = [max(a.left, min(a.right, self.aim[0] + dx)), max(a.top, min(a.bottom, self.aim[1] + dy))]
        for m in self.mons:   # (they wander about: along, now and then turning, a little bob)
            m["t"] += 1.0 / FPS
            m["x"] += m["vx"]
            if m["x"] < a.left + 50 or m["x"] > a.right - 50 or self.rng.random() < 0.004:
                m["vx"] = -m["vx"]
            m["y"] += math.sin(m["t"] * 2.0) * 0.6
        if self.flash:
            self.flash -= 1
        for p in self.popups:
            p[1] -= 1
            p[3] -= 1
        self.popups = [p for p in self.popups if p[3] > 0]

    # ---- drawing
    def _mon(self, sid, size, right):
        cache = PokeFinder.__dict__.get("_imgs")
        if cache is None:
            cache = PokeFinder._imgs = {}
        key = (sid, size, right)
        if key not in cache:
            try:
                sheet = pygame.image.load(os.path.join(self.game.assets.assets_dir, "graphics", "dungeon", "followers", f"{sid}.png")).convert_alpha()
                fw, fh = sheet.get_width() // 4, sheet.get_height() // 4
                frame = sheet.subsurface((0, (2 if right else 1) * fh, fw, fh)).copy()
                cache[key] = pygame.transform.scale(frame, (size, size))
            except (pygame.error, FileNotFoundError, ValueError):
                from src.minigames.base import icon
                cache[key] = icon(self.game, sid, size)
        return cache[key]

    def render(self, screen):
        a = self.area
        horizon = a.top + int(a.h * 0.4)
        pygame.draw.rect(screen, (150, 205, 245), (0, a.top, self.W, horizon - a.top))
        pygame.draw.rect(screen, (110, 180, 100), (0, horizon, self.W, a.bottom - horizon))
        for m in sorted(self.mons, key=lambda m: m["y"]):
            size = int(90 + 60 * (m["y"] - horizon) / max(1, a.bottom - horizon))
            img = self._mon(m["id"], size, m["vx"] > 0)
            screen.blit(img, img.get_rect(midbottom=(int(m["x"]), int(m["y"]) + size // 2)))
        f = self._frame()   # (the viewfinder: the scene outside it dimmed)
        shade = pygame.Surface((self.W, a.h), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 110))
        shade.fill((0, 0, 0, 0), f.move(0, -a.top))
        screen.blit(shade, (0, a.top))
        for (x, y), (sx, sy) in (((f.left, f.top), (1, 1)), ((f.right, f.top), (-1, 1)), ((f.left, f.bottom), (1, -1)),
                                 ((f.right, f.bottom), (-1, -1))):
            pygame.draw.line(screen, (255, 255, 255), (x, y), (x + 30 * sx, y), 4)
            pygame.draw.line(screen, (255, 255, 255), (x, y), (x, y + 30 * sy), 4)
        pygame.draw.circle(screen, (255, 255, 255), f.center, 6, 2)
        if self.flash:
            white = pygame.Surface((self.W, a.h), pygame.SRCALPHA)
            white.fill((255, 255, 255, int(220 * self.flash / max(1, 0.25 * FPS))))
            screen.blit(white, (0, a.top))
        fo = self.fonts
        theme.command_button(screen, self._snap_rect(), "SNAP", fo["button"], theme.POKEMON)
        theme.command_button(screen, self._zoom_rect(), f"ZOOM x{self.zooms[self.zi]:g}", fo["label"],
                             theme.POKEMON if len(self.zooms) > 1 else theme.BACK)
        theme.shadow_text(screen, f"Ver. {self.ver}   Thumbs-ups {self.likes}", fo["button"], 30, a.bottom - 60,
                          color=(255, 255, 255))
        for x, y, text, _t in self.popups:
            theme.shadow_text(screen, text, fo["button"], x, y, align="center", color=(255, 240, 120))
