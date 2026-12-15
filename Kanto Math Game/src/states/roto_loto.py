"""Roto Loto's screen (src/world/roto_loto.py): Rotom spins the reel of Roto Powers - it slows and stops on one - then
says what it does. Tap or any key: stop the reel sooner / close. No spins left today: Rotom says so."""
import pygame

from src.states.base import GameState
from src.world import roto_loto as rl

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
        from src.utils import Utils
        s = self.game.screen
        w, h = s.get_size()
        s.fill((30, 40, 70))
        f = self.game.assets.fonts
        Utils.draw_text_outline(s, "ROTO LOTO", f["big"], (255, 210, 80), w // 2, 50)
        if self.rotom is not None:
            img = pygame.transform.scale(self.rotom, (self.rotom.get_width() * 160 // self.rotom.get_height(), 160))
            s.blit(img, img.get_rect(midbottom=(w // 2, 260)))
        n = len(rl.POWERS)
        box = pygame.Rect(w // 2 - 260, 290, 520, 150)
        pygame.draw.rect(s, (15, 20, 40), box, border_radius=14)
        pygame.draw.rect(s, (255, 210, 80), box, 3, border_radius=14)
        base = int(self.pos)
        frac = self.pos - base
        clip = s.get_clip()
        s.set_clip(box.inflate(-6, -6))
        for d in (-1, 0, 1, 2):
            i = (base + d) % n
            y = box.centery + int((d - frac) * 56)
            col = (255, 255, 255) if d == 0 and self.done_at is not None else (170, 180, 210)
            Utils.draw_text_outline(s, rl.POWERS[i][1], f["label"], col, w // 2, y)
        s.set_clip(clip)
        pygame.draw.line(s, (255, 210, 80), (box.x + 10, box.centery - 28), (box.right - 10, box.centery - 28), 2)
        pygame.draw.line(s, (255, 210, 80), (box.x + 10, box.centery + 28), (box.right - 10, box.centery + 28), 2)
        y = 480
        for line in self.lines:
            Utils.draw_text_outline(s, line, f["label"], (255, 255, 255), w // 2, y)
            y += 36
