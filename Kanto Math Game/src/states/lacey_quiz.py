"""Lacey's Elite Trial questions, shown (The Indigo Disk; F10, 12-13): Scarlet points at Pikachu, Venonat and Granbull,
spins Sinistea's cups and shuffles a Minior under shells. Here the Pokemon's picture is on the board and you pick a part;
the cups show their bottoms once and are then shuffled in front of you, and so is the Minior - follow it and pick a place.
LaceyQuizState(game, back, n, question, choices, right, done): done(True / False, or None for BACK) runs after back is put back.
"choices" of the shuffled two are the three places; right is worked out from the shuffle."""
import math
import random

import pygame

from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.utils import Utils

LOOK, SWAP = 1.8, 0.62   # (seconds the one to follow is shown; seconds a swap takes)
SWAPS = {"cups": 4, "shells": 5}
PLACES = ["Left", "Middle", "Right"]


class LaceyQuizState(GameState):
    def __init__(self, game, back, n, question, show, choices, right, done):
        super().__init__(game)
        self.back, self.n, self.question, self.show, self.done = back, n, question, show, done
        self.backdrop = getattr(back, "_menu_backdrop", None) or game.screen.copy()
        w, h = game.width, game.height
        self.panel = pygame.Rect(0, 0, min(w - 24, 760), min(h - 24, 560))
        self.panel.center = (w // 2, h // 2)
        self.shuffle = show.get("shuffle")
        self.choices = list(PLACES if self.shuffle else choices)
        rng = random.Random()
        self.at = 1 if self.shuffle == "cups" else 0       # (where the one to follow starts: Scarlet's middle cup, left shell)
        self.swaps = []
        for _ in range(SWAPS.get(self.shuffle, 0)):
            a, b = rng.sample(range(3), 2)
            self.swaps.append((min(a, b), max(a, b)))
        if self.swaps and not any(self.at in s for s in self.swaps):
            self.swaps[0] = (min(self.at, 2), max(self.at, 2)) if self.at != 2 else (1, 2)
        end = self.at
        for a, b in self.swaps:
            end = b if end == a else a if end == b else end
        self.right = PLACES[end] if self.shuffle else right
        self.clock, self.last = 0.0, pygame.time.get_ticks()
        f = game.assets.fonts
        bw = (self.panel.w - 80) // 3
        self.rows = [_Royal((self.panel.x + 20 + i * (bw + 20), self.panel.bottom - 128, bw, 52), c, f["label"],
                                   lambda c=c: self.pick(c), bg_color=theme.RUN, autosize=False) for i, c in enumerate(self.choices)]
        self.btn_back = _Royal((self.panel.centerx - 70, self.panel.bottom - 58, 140, 42), "BACK", f["label"],
                                      lambda: self.pick(None), bg_color=theme.BACK, autosize=False)
        self.cursor = 0
        self.pics = {}

    def ready(self):
        """The shuffle's over (or there's none): you can answer."""
        return not self.shuffle or self.clock >= LOOK + SWAP * len(self.swaps)

    def pick(self, value):
        if value is not None and not self.ready():
            return
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)
        self.done(None if value is None else value == self.right)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return self.pick(None)
                if e.key in (pygame.K_LEFT, pygame.K_a):
                    self.cursor = (self.cursor - 1) % len(self.choices)
                elif e.key in (pygame.K_RIGHT, pygame.K_d):
                    self.cursor = (self.cursor + 1) % len(self.choices)
                elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_x, pygame.K_z):
                    return self.pick(self.choices[self.cursor])
            elif e.type == pygame.MOUSEMOTION:
                self.cursor = next((i for i, b in enumerate(self.rows) if b.rect.collidepoint(e.pos)), self.cursor)

    def update(self):
        now = pygame.time.get_ticks()
        self.clock += min(0.2, (now - self.last) / 1000)
        self.last = now
        els = self.game.ui_manager.elements
        if self.game.current_state is self:
            want = [self.btn_back] + (self.rows if self.ready() else [])
            for b in want:
                if b not in els:
                    els.append(b)

    def _mon(self, sid, form, size):
        key = (sid, form, size)
        if key not in self.pics:
            import io
            try:
                if form.startswith("altform/"):   # (a look with no form of its own here: the pink Minior's core)
                    img = pygame.image.load("assets/graphics/sprites/pokemon/" + form).convert_alpha()
                else:
                    img = pygame.image.load(io.BytesIO(self.game.loader.fetch_specific(sid, form=form)["img"])).convert_alpha()
                box = img.get_bounding_rect()
                img = img.subsurface(box)
                k = size / max(img.get_size())
                self.pics[key] = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))
            except (pygame.error, OSError, KeyError, TypeError, ValueError):
                self.pics[key] = None
        return self.pics[key]

    def draw(self):
        screen, f, p = self.game.screen, self.game.assets.fonts, self.panel
        screen.blit(self.backdrop, (0, 0))
        from src.ui import rpg
        accent = (120, 90, 200)   # (Lacey's violet - batch 15)
        dim = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        dim.fill((8, 6, 10, 120))
        screen.blit(dim, (0, 0))
        rpg.gilded_frame(screen, p, accent, radius=14)

        def words(text, x, y, col=(255, 255, 255), align="left"):
            Utils.draw_text_outline(screen, text, f["label"], col, x, y, align=align, outline_color=(14, 14, 18), thickness=2)
        rpg.gold_text(screen, "Lacey's Quiz  -  Question {}".format(self.n + 1), f["label"], p.x + 26, p.y + 28, color=rpg.GOLD_LIGHT)
        line, y = "", p.y + 48
        for word in self.question.split() + [None]:
            if word is None or f["label"].size(line + " " + word)[0] > p.w - 44:
                words(line.strip(), p.x + 22, y)
                line, y = "", y + 26
            if word:
                line += " " + word
        stage = pygame.Rect(p.x + 20, y + 10, p.w - 40, p.bottom - 142 - y)
        rpg.stage(screen, stage, accent)
        if self.shuffle:
            self._draw_shuffle(screen, stage, words)
        else:
            img = self._mon(self.show["mon"], self.show.get("form", "normal"), min(stage.h - 24, 230))
            if img is not None:
                screen.blit(img, img.get_rect(midbottom=(stage.centerx, stage.bottom - 14)))
        if self.ready():
            for i, b in enumerate(self.rows):
                b.draw(screen)
                if i == self.cursor:
                    pygame.draw.rect(screen, rpg.GOLD_LIGHT, b.rect.inflate(6, 6), 3, border_radius=10)
        else:
            words("Keep your eyes on it!", p.centerx, p.bottom - 114, (255, 214, 64), "center")
        self.btn_back.draw(screen)

    def _draw_shuffle(self, screen, stage, words):
        xs = [stage.x + stage.w * k // 6 for k in (1, 3, 5)]
        base = stage.bottom - 30
        t = self.clock - LOOK
        spots = [0, 1, 2]     # (which thing is at each place now)
        done = max(0, min(len(self.swaps), int(t / SWAP))) if t > 0 else 0
        for a, b in self.swaps[:done]:
            spots[a], spots[b] = spots[b], spots[a]
        where = {thing: (xs[i], 0) for i, thing in enumerate(spots)}
        if 0 < t and done < len(self.swaps):   # (a swap going on: one passes in front, one behind)
            a, b = self.swaps[done]
            k = t / SWAP - done
            k = 0.5 - 0.5 * math.cos(math.pi * k)
            bow = math.sin(math.pi * k) * 34
            where[spots[a]] = (xs[a] + (xs[b] - xs[a]) * k, bow)
            where[spots[b]] = (xs[b] + (xs[a] - xs[b]) * k, -bow)
        lift = 0
        if t < 0:   # (first the look under it)
            lift = int(70 * math.sin(math.pi * min(1.0, self.clock / LOOK)))
        for thing, (x, dy) in sorted(where.items(), key=lambda kv: kv[1][1]):
            follow = thing == self.at
            y = base + dy * 0.5
            if self.shuffle == "cups":
                img = self._mon(854, "normal", 112)
                r = img.get_rect(midbottom=(x, y - lift)) if img is not None else pygame.Rect(x - 50, y - 100 - lift, 100, 100)
                if img is not None:
                    screen.blit(img, r)
                if lift > 18:   # (its bottom: the maker's mark, or none)
                    pygame.draw.ellipse(screen, (236, 236, 244), (x - 34, r.bottom + 2, 68, 22))
                    pygame.draw.ellipse(screen, (90, 90, 120), (x - 34, r.bottom + 2, 68, 22), 2)
                    if follow:
                        pygame.draw.lines(screen, (60, 80, 190), True, [(x - 10, r.bottom + 18), (x, r.bottom + 6), (x + 10, r.bottom + 18)], 3)
            else:
                if follow and lift > 4:
                    img = self._mon(774, self.show.get("form", "normal"), 78)
                    if img is not None:
                        screen.blit(img, img.get_rect(midbottom=(x, y)))
                yy = int(y - lift)
                shell = [(x - 56, yy), (x - 50, yy - 46), (x - 24, yy - 78), (x, yy - 86), (x + 24, yy - 78), (x + 50, yy - 46), (x + 56, yy)]
                pygame.draw.polygon(screen, (222, 178, 138), shell)
                pygame.draw.polygon(screen, (120, 82, 60), shell, 3)
                for k in (-0.5, 0, 0.5):
                    pygame.draw.line(screen, (170, 124, 92), (x, yy - 84), (x + 100 * k * 0.9, yy - 2), 3)


def _Royal(rect, text, font, callback, **kw):
    """The quiz's buttons in the Royal look (batch 15)."""
    from src.ui import rpg
    return rpg.RpgButton(rect, text, font, callback, accent=(120, 90, 200))
