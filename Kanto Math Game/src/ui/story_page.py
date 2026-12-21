"""The story / version choice pages (UI polish 13, Jordan 12-20: "all selection screens should make sense and take the background
from the place they come from"): a card a choice, its legend standing in the place it belongs to (src/ui/spot_stage.py STORY).
Used by src/states/version_pick.py, hoenn.py, sinnoh.py and orange_start.py.

    StoryPage(game, region, title, cards)   cards: {"accent", "title", "caption", "img", "place": a spec, "tint",
                                            "flat": a picture for a place with no 3D, "back": its colour until then, "lit": False dims it}
    buttons(specs)                          one under each card: (text, callback)"""
import pygame

from src.ui import rpg, spot_stage
from src.ui.change_show import trimmed


class StoryPage:
    def __init__(self, game, region, title, cards):
        self.game, self.region, self.title, self.cards = game, region, title, cards
        from src.utils import Utils
        bottom = Utils.get_full_dialogue_rect(game).top - 14
        n = len(cards)
        w = (game.width - 48 - (n - 1) * 18) // n
        self.rects = [pygame.Rect(24 + i * (w + 18), 86, w, bottom - 86) for i in range(n)]
        kept = {}   # (two cards in one place share its picture)
        self.stills = []
        for c in cards:
            key = (id(c.get("place")), c.get("tint"))
            if c.get("place") and key not in kept:
                kept[key] = spot_stage.Still(game, None, c["place"], c.get("tint"))
            self.stills.append(kept.get(key))
        self.done = {}

    def loading(self):
        return any(s is not None and s.spot is not None for s in self.stills)

    def shown(self):
        """How many cards show their place."""
        return sum(1 for c, s in zip(self.cards, self.stills) if c.get("flat") is not None or (s is not None and s.pic is not None))

    def release(self):
        for s in self.stills:
            if s is not None:
                s.release()

    def buttons(self, specs):
        from src.utils import Utils
        box = Utils.get_full_dialogue_rect(self.game)
        f = self.game.assets.fonts["button"]
        rects = self.rects if len(specs) == len(self.rects) else [pygame.Rect(0, 0, 260, 1).move(self.game.width // 2 - 130, 0)]
        out = []
        for r, (text, cb), c in zip(rects, specs, self.cards if len(specs) == len(self.cards) else [self.cards[-1]]):
            w = min(r.w - 60, 420)
            out.append(rpg.RpgButton((r.centerx - w // 2, box.centery - 38, w, 76), text, f, cb, accent=c["accent"], gem=True))
        return out

    def _card(self, i, size):
        """A card's stage: the place, its legend in it (made once)."""
        c, s = self.cards[i], self.stills[i]
        place = c.get("flat") if c.get("flat") is not None else s.picture(size) if s is not None else None
        key = (i, size, place is not None)
        if key not in self.done:
            pic = pygame.Surface(size)
            if place is not None:
                pic.blit(place, place.get_rect(center=(size[0] // 2, size[1] // 2)))
            else:
                rpg.stage(pic, pic.get_rect(), c.get("back") or (40, 36, 44))
            img = c.get("img")
            if img is not None:
                img = trimmed(img)
                k = min(size[1] * 0.68 / img.get_height(), size[0] * 0.62 / img.get_width(), 3.4)
                img = pygame.transform.scale(img, (int(img.get_width() * k), int(img.get_height() * k)))
                r = img.get_rect(midbottom=(size[0] // 2, int(size[1] * 0.80)))
                shade = pygame.Surface((int(r.w * 0.8), 26), pygame.SRCALPHA)
                pygame.draw.ellipse(shade, (0, 0, 0, 95), shade.get_rect())
                pic.blit(shade, shade.get_rect(center=(r.centerx, r.bottom - 4)))
                pic.blit(img, r)
            if c.get("lit") is False:
                pic.fill((84, 84, 98), special_flags=pygame.BLEND_RGB_MULT)
            self.done[key] = pic
        return self.done[key]

    def draw(self, screen):
        f, accent = self.game.assets.fonts, rpg.region_color(self.region)
        rpg.leather_background(screen, accent)
        rpg.ribbon(screen, self.game.width // 2, 12, self.title, f["button"], accent, min_w=420)
        for i, (r, c) in enumerate(zip(self.rects, self.cards)):
            rpg.gilded_frame(screen, r, c["accent"])
            stage = r.inflate(-24, -24)
            lit = c.get("lit") is not False
            screen.blit(self._card(i, stage.size), stage)
            pygame.draw.rect(screen, rpg.GOLD_DARK, stage, 2)
            words = c.get("caption")
            band = pygame.Rect(stage.x, 0, stage.w, 78 if words else 52)
            band.bottom = stage.bottom
            shade = pygame.Surface(band.size, pygame.SRCALPHA)
            shade.fill((18, 12, 12, 205))
            screen.blit(shade, band)
            pygame.draw.line(screen, rpg.GOLD, band.topleft, (band.right - 1, band.y), 2)
            title = f["s_med"] if f["s_med"].size(c["title"])[0] < band.w - 20 else f["label"]
            rpg.gold_text(screen, c["title"], title, band.centerx, band.y + 27, align="center", color=rpg.GOLD_LIGHT if lit else rpg.INK_DIM)
            if words:
                small = f["label"] if f["label"].size(words)[0] < band.w - 20 else f["caption"]
                rpg.ink_text(screen, words, small, band.centerx, band.y + 58, align="center", color=rpg.INK_DIM)
