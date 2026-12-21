"""Roto Loto's screen (src/world/roto_loto.py): Rotom spins the reel of Roto Powers - it slows and stops on one - then
says what it does. Tap or any key: stop the reel sooner / close. No spins left today: Rotom says so."""
import math

import pygame

from src.states.base import GameState
from src.ui import rpg, theme
from src.world import roto_loto as rl

COLORS = ((214, 84, 70), (226, 150, 50), (92, 168, 92), (70, 136, 206), (140, 104, 196), (206, 96, 150))   # (the reel's rows)
SPIN_TICKS = 150     # (about two and a half seconds of reel)


class RotoLotoState(GameState):
    def __init__(self, game, back):
        super().__init__(game)
        self.back = back
        self.story = game.story_manager
        self.t, self.done_at = 0, None
        self.result = None
        self.lines = []
        self.target = rl.RNG.randrange(len(rl.POWERS))
        self.pos = 0.0
        if rl.spins_left(self.story) <= 0:
            self.lines = ["Rotom Dex: Bzzt... I'm all spun out for today. Come back tomorrow, zzt!"]
            self.done_at = 0
        self.rotom = None
        try:
            from src.pokemon.data import Pokemon
            self.rotom = Pokemon(game.loader.fetch_specific(479), game.assets, size_mult=2.5).image
            box = self.rotom.get_bounding_rect(min_alpha=1)
            if box.w and box.h:
                self.rotom = self.rotom.subsurface(box).copy()
        except Exception:
            pass

    def _land(self):
        if self.result is None:
            kind, label, lines = rl.spin(self.story, self.target)
            self.result = (kind, label)
            self.lines = lines + [f"(Rotom's affection: {rl.affection(self.story)} - spins left today: {rl.spins_left(self.story)})"]
            self.done_at = self.t
            try:
                self.game.data.save()
            except Exception:
                pass

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN or (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1):
                if self.done_at is None:
                    self.t = max(self.t, SPIN_TICKS - 20)
                elif self.t - self.done_at > 15:
                    self.close()
                    return

    def close(self):
        if hasattr(self.back, "is_resuming"):
            self.back.is_resuming = True
        self.game.change_state(self.back)

    def update(self):
        self.t += 1
        if self.done_at is None:
            n = len(rl.POWERS)
            k = min(1.0, self.t / SPIN_TICKS)
            # (fast at first, easing out to land on the target after three whole turns)
            self.pos = (1 - (1 - k) ** 3) * (3 * n + self.target)
            if k >= 1.0:
                self.pos = 3 * n + self.target
                self._land()

    def draw(self):
        s = self.game.screen
        w, h = s.get_size()
        f = self.game.assets.fonts
        accent, tick = (236, 116, 44), pygame.time.get_ticks()
        rpg.page(s, accent, "ROTO LOTO", f["button"])
        done = self.done_at is not None
        stage = pygame.Rect(w // 2 - 480, 92, 320, 388)   # (Rotom, buzzing beside its reel)
        rpg.gilded_frame(s, stage, accent)
        rpg.stage(s, stage.inflate(-24, -24), accent)
        if self.rotom is not None:
            k = min(220 / self.rotom.get_height(), 250 / self.rotom.get_width())
            img = pygame.transform.scale(self.rotom, (int(self.rotom.get_width() * k), int(self.rotom.get_height() * k)))
            buzz = 0 if done else (self.t // 2 % 2) * 4 - 2
            s.blit(img, img.get_rect(center=(stage.centerx + buzz, stage.centery + int(8 * math.sin(tick / 300)))))
        n = len(rl.POWERS)
        frame = pygame.Rect(stage.right + 24, stage.y, 616, stage.h)
        rpg.gilded_frame(s, frame, accent)
        box = frame.inflate(-44, -44)
        rpg.inset(s, box, fill=(18, 12, 14), line=rpg.GOLD_DARK)
        base = int(self.pos)
        frac = self.pos - base
        step = 86
        clip = s.get_clip()
        s.set_clip(box.inflate(-6, -6))
        for d in (-2, -1, 0, 1, 2, 3):
            i = (base + d) % n
            y = box.centery + int((d - frac) * step)
            row = pygame.Rect(box.x + 14, y - step // 2 + 5, box.w - 28, step - 10)
            on = d == 0 and done
            pygame.draw.rect(s, theme.mix(COLORS[i % len(COLORS)], (20, 14, 14), 0.35 if on else 0.68), row, border_radius=10)
            pygame.draw.rect(s, rpg.GOLD if on else rpg.BRONZE, row, 3 if on else 1, border_radius=10)
            rpg.ink_text(s, rl.POWERS[i][1], f["s_med"], row.centerx, row.centery, align="center", color=rpg.INK if on else rpg.INK_DIM)
        shade = pygame.Surface((box.w, box.h), pygame.SRCALPHA)   # (the drum: darker at its top and bottom)
        for y in range(0, box.h, 3):
            away = abs(y - box.h / 2) / (box.h / 2)
            pygame.draw.rect(shade, (8, 5, 6, int(215 * away ** 2)), (0, y, box.w, 3))
        s.blit(shade, box)
        s.set_clip(clip)
        for x, way in ((box.x - 4, 1), (box.right + 4, -1)):   # (the two pointers)
            pygame.draw.polygon(s, rpg.GOLD, [(x, box.centery - 18), (x + 26 * way, box.centery), (x, box.centery + 18)])
            pygame.draw.polygon(s, rpg.GOLD_DARK, [(x, box.centery - 18), (x + 26 * way, box.centery), (x, box.centery + 18)], 2)
        if done and self.result is not None:
            for k in range(8):
                a = tick / 700 + k * math.pi / 4
                rpg.sparkle(s, int(box.centerx + math.cos(a) * 250), int(box.centery + math.sin(a) * 58), 7)
        bar = pygame.Rect(32, h - 206, w - 64, 146)
        rpg.text_box(s, bar, accent)
        if self.lines:
            y = bar.y + 40
            for line in self.lines:
                small = line.startswith("(")
                y = rpg.wrapped(s, line, f["label"], bar.x + 36, y, bar.w - 72, step=32, rows=2, color=rpg.INK_DIM if small else rpg.INK)
        else:
            rpg.ink_text(s, "Rotom Dex: Round and round it goes, zzt!", f["label"], bar.x + 36, bar.y + 40)
        rpg.hint_chips(s, [("A", "Stop the reel" if not done else "Close")], f["caption"], y=h - 24)
