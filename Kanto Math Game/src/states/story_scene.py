"""Story scenes on their own screen (Paldea F12, Jordan 12-13 cards: "Own animated screen" for the flashbacks, a "Short
animated roll" for the Way Home's credits). Every scene animated and clicked through (feedback 11-19).

FlashbackState - a memory, in sepia. The map you stand on fades to old-photo brown under a vignette, "Memories..." types
in, then the people slide in from the sides and stand breathing; whoever speaks bobs and comes forward, the others dim;
their words type out (a tap finishes a line, the next moves on); at the end it all fades back to the map. Played by a
story event {"scene": "flashback", "title": "...", "cast": ["sheet:pd_mela.png", ...], "beats": [[i, "line"], ...]}
(i: the speaker's place in "cast", -1 for the narrator) - src/states/overworld/common.py.

CreditsState - the Way Home's roll (about 30 s, taps hurry it): one card per part of the story (its title and the
people met in it sliding by), your team and your friends walking along the bottom the whole time, then "Thank you for
playing" and on (to the Director's office). Event {"scene": "credits", "region": "PALDEA"}; the cards: CREDITS[region]."""
import json
import math
import os

import pygame

from src.core.sprite_paths import char_sheet
from src.states.base import GameState
from src.ui import theme

TYPE_MS = 24
FADE_MS = 650
SLIDE_MS = 520
SEPIA = (112, 66, 20)

# The Way Home's cards (Scarlet / Violet's three stories, then the end): (title, subtitle, cast sheets)
CREDITS = {
    "PALDEA": [
        ("Victory Road", "The Gym Challenge", ["pd_katy.png", "pd_brassius.png", "pd_iono.png", "pd_kofu.png",
                                              "pd_larry.png", "pd_ryme.png", "pd_tulip.png", "pd_grusha.png"]),
        ("The Elite Four", "Paldea's Pokemon League", ["pd_rika.png", "pd_poppy.png", "pd_hassel.png", "pd_geeta.png"]),
        ("Path of Legends", "The Titans and the Herba Mystica", ["pd_arven.png"]),
        ("Starfall Street", "Team Star", ["g5_giacomo.png", "g5_mela.png", "g5_atticus.png", "g5_ortega.png",
                                          "g5_eri.png", "pd_penny.png"]),
        ("The Way Home", "Area Zero", ["pd_nemona.png", "pd_arven.png", "pd_penny.png"]),
    ],
}
FRIENDS = {"PALDEA": ["pd_nemona.png", "pd_arven.png", "pd_penny.png"]}
CARD_MS = 5200
END_MS = 4200


def _front(game, sheet, h, row=0, frame=0):
    """An overworld sheet's frame (4 x 4: rows down, left, right, up), cropped and scaled to height h."""
    try:
        img = pygame.image.load(char_sheet(game, sheet)).convert_alpha()
    except (pygame.error, OSError, TypeError):
        return None
    cw, ch = img.get_width() // 4, img.get_height() // 4
    cell = img.subsurface((frame % 4 * cw, row * ch, cw, ch))
    box = cell.get_bounding_rect()
    if box.w and box.h:
        cell = cell.subsurface(box)
    k = h / max(1, cell.get_height())   # (every figure the same height, whatever its sheet's size: one row of people)
    return pygame.transform.scale(cell, (max(1, round(cell.get_width() * k)), int(h)))


def _sepia(surf):
    """The picture in old-photo brown."""
    grey = pygame.transform.grayscale(surf) if hasattr(pygame.transform, "grayscale") else surf.copy()
    tint = pygame.Surface(surf.get_size())
    tint.fill((255, 214, 160))
    grey.blit(tint, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    return grey


def _wrap(font, text, width):
    out, cur = [], ""
    for wd in str(text).split():
        trial = (cur + " " + wd).strip()
        if font.size(trial)[0] > width and cur:
            out.append(cur)
            cur = wd
        else:
            cur = trial
    out.append(cur)
    return out


def _is_tap(e):
    return (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1) or (
        e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z))


class FlashbackState(GameState):
    def __init__(self, game, back, title, cast, beats, then=None):
        super().__init__(game)
        self.back = back
        self.title = str(title or "Memories...")
        self.cast = [str(c) for c in (cast or [])]
        self.beats = [(int(b[0]), str(b[1])) for b in (beats or [])] or [(-1, "...")]
        self.then = then
        self.t0 = pygame.time.get_ticks()
        self.stage = "in"        # in -> title -> talk -> out -> done
        self.stage_t = 0
        self.i = 0
        self.line_t = 0
        self._under = None
        self._pics = {}

    def _now(self):
        return pygame.time.get_ticks() - self.t0

    def _typed(self):
        return max(0, (self._now() - self.line_t) // TYPE_MS)

    def _line(self):
        return self.beats[min(self.i, len(self.beats) - 1)][1]

    def _go(self, stage):
        self.stage, self.stage_t = stage, self._now()
        if stage == "talk":
            self.line_t = self.stage_t + SLIDE_MS

    def _tap(self):
        if self.stage in ("in", "title"):
            self._go("talk")
        elif self.stage == "talk":
            if self._now() < self.line_t:
                self.line_t = self._now()   # (the people slid in already)
            elif self._typed() < len(self._line()):
                self.line_t = -10 ** 7     # (finish the line)
            elif self.i < len(self.beats) - 1:
                self.i += 1
                self.line_t = self._now()
            else:
                self._go("out")

    def handle_events(self, events):
        for e in events:
            if _is_tap(e):
                self._tap()

    def update(self):
        t = self._now() - self.stage_t
        if self.stage == "in" and t >= FADE_MS:
            self._go("title")
        elif self.stage == "title" and t >= 1500:
            self._go("talk")
        elif self.stage == "out" and t >= FADE_MS:
            self.stage = "done"
            if self.then:
                self.then()

    def _pic(self, k, h):
        if (k, h) not in self._pics:
            c = self.cast[k]
            if c.startswith("mon:"):   # (a Pokemon: its following sheet, facing you - src/states/overworld/soaring3d.py)
                from src.states.overworld.soaring3d import follower
                try:
                    self._pics[(k, h)] = follower(self.game, int(c[4:]), int(h * 0.7))
                except Exception:
                    self._pics[(k, h)] = None
            elif c.startswith("icon:"):   # (a Pokemon by its party icon, where its following sheet is missing or wrong)
                from src.minigames.base import icon
                try:
                    self._pics[(k, h)] = icon(self.game, int(c[5:]), int(h * 0.6))
                except Exception:
                    self._pics[(k, h)] = None
            else:
                self._pics[(k, h)] = _front(self.game, c[6:] if c.startswith("sheet:") else c, h)
        return self._pics[(k, h)]

    def _backdrop(self, screen):
        if self._under is None:
            try:
                if self.back is not None:   # (the map behind with no name tags: a tag over the memory shows through the veil)
                    self.back.no_tags = True
                    try:
                        self.back.draw()
                    finally:
                        self.back.no_tags = False
                self._under = _sepia(screen.copy())
            except Exception:
                self._under = False
        w, h = screen.get_size()
        if self._under:
            screen.blit(self._under, (0, 0))
        else:
            screen.fill((150, 110, 66))
        veil = pygame.Surface((w, h), pygame.SRCALPHA)
        veil.fill(SEPIA + (215,))   # (the map pushed far back: its people, tags and cards only a faint shape - 12-14, the map's own Arven read as part of the memory at 150)
        screen.blit(veil, (0, 0))
        for k in range(6):   # (the vignette: darker toward the edges)
            pygame.draw.rect(screen, (40, 22, 6), (k * 10, k * 10, w - k * 20, h - k * 20), 10)
        t = self._now()
        for n in range(18):   # (old-film specks)
            x = (n * 137 + t // 50 * 31) % w
            y = (n * 71 + t // 70 * 17) % h
            pygame.draw.circle(screen, (236, 210, 170), (x, y), 1)

    def draw(self):
        screen = self.game.screen
        w, h = screen.get_size()
        f = self.game.assets.fonts
        now = self._now()
        t = now - self.stage_t
        self._backdrop(screen)
        if self.stage == "title" or (self.stage == "in" and t > FADE_MS // 2):
            shown = self.title[:max(0, t // 60)] if self.stage == "title" else ""
            theme.shadow_text(screen, shown, f["med"], w // 2, h // 2 - 20,
                              color=(255, 236, 200), shadow=(60, 30, 8), align="center")
        if self.stage in ("talk", "out"):
            n = max(1, len(self.cast))
            who = self.beats[min(self.i, len(self.beats) - 1)][0]
            talking = self._typed() < len(self._line())
            slide = min(1.0, max(0.0, (now - (self.line_t if self.i == 0 else -10 ** 7) + SLIDE_MS) / SLIDE_MS)) \
                if self.i == 0 else 1.0
            for k in range(len(self.cast)):
                big = k == who
                pic = self._pic(k, int(h * (0.42 if big else 0.36)))
                if pic is None:
                    continue
                home = int(w * (k + 1) / (n + 1))
                start = -pic.get_width() if k < n / 2 else w + pic.get_width()
                x = int(start + (home - start) * (1 - (1 - slide) ** 3))
                bob = int(4 * math.sin(now / 90)) if big and talking else int(2 * math.sin(now / 520 + k))
                img = pic
                if who >= 0 and not big:
                    img = pic.copy()
                    img.fill((150, 120, 90), special_flags=pygame.BLEND_RGB_MULT)
                screen.blit(img, img.get_rect(midbottom=(x, h - 170 + bob)))
            box = pygame.Rect(16, h - 150, w - 32, 134)
            theme.draw_textbox(screen, box)
            font = f["button"]
            left = self._typed() if now >= self.line_t else 0
            for r, ln in enumerate(_wrap(font, self._line(), box.w - 56)[:3]):
                part = ln[:max(0, left)]
                left -= len(ln) + 1
                if part:
                    theme.shadow_text(screen, part, font, box.x + 28, box.y + 18 + r * 36)
            if not talking and now >= self.line_t and (now // 400) % 2 == 0:
                pygame.draw.polygon(screen, theme.TEXT_ARROW, [(box.right - 40, box.bottom - 30),
                                                               (box.right - 24, box.bottom - 30), (box.right - 32, box.bottom - 20)])
        fade = 0
        if self.stage == "in":
            fade = 255 - int(255 * min(1.0, t / FADE_MS))
        elif self.stage in ("out", "done"):
            fade = int(255 * min(1.0, t / FADE_MS))
        if fade:
            cover = pygame.Surface((w, h), pygame.SRCALPHA)
            cover.fill((20, 10, 2, fade))
            screen.blit(cover, (0, 0))


def _team_ids(game):
    team = getattr(game.story_manager, "player_team", None) or []
    return [int(p.id) for p in team if p is not None and not getattr(p, "is_egg", False) and getattr(p, "id", None)][:6]


class CreditsState(GameState):
    def __init__(self, game, region, then=None):
        super().__init__(game)
        self.region = str(region or "PALDEA").upper()
        self.cards = CREDITS.get(self.region) or []
        self.friends = FRIENDS.get(self.region) or []
        self.then = then
        self.t0 = pygame.time.get_ticks()
        self.skip = 0
        self.done = False
        self.team = _team_ids(game)
        self._pics = {}
        self.player = self._player_sheet()

    def _player_sheet(self):
        who = str(getattr(self.game, "player_character", "") or "").lower()
        try:
            d = json.load(open(os.path.join(self.game.assets.assets_dir, "data", "dungeon_sprites.json"), encoding="utf-8"))
            return (d.get("players") or {}).get(who) or "b2_nate.png"
        except (OSError, ValueError):
            return "b2_nate.png"

    def _t(self):
        return pygame.time.get_ticks() - self.t0 + self.skip

    def total(self):
        return len(self.cards) * CARD_MS + END_MS

    def handle_events(self, events):
        for e in events:
            if _is_tap(e):
                t = self._t()
                if t >= self.total() - 1200:
                    self._finish()
                else:   # (on to the next card)
                    self.skip += CARD_MS - (t % CARD_MS) if t < len(self.cards) * CARD_MS else self.total() - t - 1100

    def _finish(self):
        if not self.done:
            self.done = True
            if self.then:
                self.then()

    def update(self):
        if self._t() >= self.total():
            self._finish()

    def _sheet(self, sheet, h, row=0, frame=0):
        key = (sheet, h, row, frame)
        if key not in self._pics:
            self._pics[key] = _front(self.game, sheet, h, row, frame)
        return self._pics[key]

    def _walkers(self, screen, t):
        """You, your friends and your team walking right along the bottom, the ground scrolling under them."""
        from src.states.overworld.soaring3d import follower
        w, h = screen.get_size()
        y = h - 60
        pygame.draw.rect(screen, (34, 46, 40), (0, y, w, 60))
        for k in range(0, w + 40, 40):
            x = k - (t // 12) % 40
            pygame.draw.line(screen, (60, 80, 66), (x, y + 6), (x - 14, y + 54), 2)
        frame = (t // 160) % 4
        x = w // 2 + 150
        for sheet in [self.player] + self.friends:
            img = self._sheet(sheet, 64, row=2, frame=frame)   # (row 2: walking right)
            if img is not None:
                screen.blit(img, img.get_rect(midbottom=(x, y + 4 + (frame % 2))))
                x -= img.get_width() + 18
        for pid in self.team:
            try:
                img = follower(self.game, pid, 46, row=2, frame=frame)
            except Exception:
                img = None
            if img is not None:
                screen.blit(img, img.get_rect(midbottom=(x, y + 4)))
                x -= img.get_width() + 12

    def draw(self):
        screen = self.game.screen
        w, h = screen.get_size()
        f = self.game.assets.fonts
        t = self._t()
        top = (20, 24, 52)
        bottom = (230, 140, 90)   # (the sun going down over Paldea)
        for y in range(0, h, 4):
            k = y / h
            pygame.draw.rect(screen, tuple(int(a + (b - a) * k) for a, b in zip(top, bottom)), (0, y, w, 4))
        n = t // CARD_MS
        if n < len(self.cards):
            title, sub, cast = self.cards[n]
            ct = t % CARD_MS
            alpha = min(1.0, ct / 600, (CARD_MS - ct) / 600)
            ty = h // 2 - 150 + int(20 * (1 - alpha))
            col = tuple(int(c * alpha) for c in (255, 240, 210))
            theme.shadow_text(screen, title, f["med"], w // 2, ty, color=col,
                              align="center")
            theme.shadow_text(screen, sub, f["button"], w // 2, ty + 48, color=tuple(int(c * alpha) for c in (220, 210, 190)),
                              align="center")
            row = len(cast)
            for k, sheet in enumerate(cast):   # (the people of that part sliding in, one after another)
                at = ct - 300 - k * 160
                if at < 0:
                    continue
                img = self._sheet(sheet, 72)
                if img is None:
                    continue
                s = min(1.0, at / 500)
                hx = int(w * (k + 1) / (row + 1))
                x = int(w + 60 + (hx - w - 60) * (1 - (1 - s) ** 3))
                bob = int(2 * math.sin(t / 400 + k))
                pic = img
                if alpha < 1:
                    pic = img.copy()
                    pic.set_alpha(int(255 * alpha))
                screen.blit(pic, pic.get_rect(midbottom=(x, h // 2 + 90 + bob)))
        else:
            et = t - len(self.cards) * CARD_MS
            a = min(1.0, et / 800)
            theme.shadow_text(screen, "Thank you for playing!", f["med"], w // 2,
                              h // 2 - 60, color=tuple(int(c * a) for c in (255, 240, 210)), align="center")
            theme.shadow_text(screen, "Paldea, from Pokemon Scarlet and Violet", f["button"], w // 2, h // 2,
                              color=tuple(int(c * a) for c in (220, 210, 190)), align="center")
        self._walkers(screen, t)
        if t > self.total() - 900:
            cover = pygame.Surface((w, h), pygame.SRCALPHA)
            cover.fill((0, 0, 0, min(255, int(255 * (t - self.total() + 900) / 900))))
            screen.blit(cover, (0, 0))
