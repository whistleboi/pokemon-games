"""The PHONE screen (the Pokegear's phone, HGSS; Jordan 11-15): everyone who gave you their number. Tap a name to call them:
they tell you whether a rematch is ready and where to find them (src/world/phone.py).

12-20 (UI polish, Jordan: "better screens for pokegear functions like phone, radio"): the Royal RPG look (src/ui/rpg.py) -
the contacts down the left, each with the game's own trainer picture and a READY gem when a rematch waits; the one under the
pointer (or last called) large on the right with its signal and a CALL button; the call itself rings, then talks."""
import math
import os

import pygame

from src.states.base import GameState
from src.ui import rpg, theme
from src.ui.dialogue import ClassicDialogueBox
from src.utils import Utils

ACCENT = (52, 84, 170)
PER_PAGE = 6
RING_FRAMES = 40   # (the call rings for two-thirds of a second before they answer)

# The people in the phone book whose picture is under another name (sprites/trainers).
PICTURES = {"Prof. Elm": "elm", "Prof. Oak": "oak", "Prof. Birch": "birch", "Dad": "norman", "Mom": "mom", "Steven": "steven"}


def _picture(game, name, pool_sprite=None):
    """A contact's picture: its trainer sprite from the area's trainer list, else the named person's, else None."""
    names = []
    if pool_sprite:
        names.append(pool_sprite[:-4] if pool_sprite.endswith(".png") else pool_sprite)
    if name in PICTURES:
        names.append(PICTURES[name])
    last = str(name).split(" ")[-1].lower()
    names += [last, "ss_" + last]
    return picture_file(game, names)


def picture_file(game, names):
    """The first of names found as a picture: the battle portraits (sprites/trainers), then the professors' and family's
    own pictures (sprites/intro, sprites/png)."""
    root = os.path.dirname(game.assets.trainers_dir)
    for d in (game.assets.trainers_dir, os.path.join(root, "intro"), os.path.join(root, "png")):
        for n in names:
            path = Utils.get_actual_path(d, f"{n}.png")
            if os.path.exists(path):
                try:
                    return pygame.image.load(path).convert_alpha()
                except pygame.error:
                    pass
    return None


class ContactButton(rpg.RpgButton):
    """One contact: the picture in a round frame, the name, where they are, a READY gem."""

    def __init__(self, rect, contact, font, small, callback, accent):
        super().__init__(rect, contact["name"], font, callback, accent=accent, gem=False)
        self.contact, self.small = contact, small

    def draw(self, surface):
        if not self.visible:
            return
        r = self.rect
        lit = self.active or r.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(surface, (0, 0, 0), r.move(3, 4), border_radius=10)
        pygame.draw.rect(surface, theme.mix(self.accent, rpg.LEATHER, 0.5) if lit else rpg.LEATHER_DARK, r, border_radius=10)
        pygame.draw.rect(surface, rpg.GOLD if lit else rpg.GOLD_DARK, r, 2, border_radius=10)
        c = self.contact
        cx, cy, rad = r.x + 12 + (r.h - 20) // 2, r.centery, (r.h - 20) // 2
        pygame.draw.circle(surface, rpg.LEATHER, (cx, cy), rad)
        if c.get("pic") is not None:
            img = c["pic_small"]
            surface.blit(img, img.get_rect(center=(cx, cy)))
        pygame.draw.circle(surface, rpg.GOLD if lit else rpg.GOLD_DARK, (cx, cy), rad, 2)
        tx = cx + rad + 14
        rpg.ink_text(surface, c["name"], self.font if self.font.size(c["name"])[0] < r.right - tx - 70 else self.small, tx, r.y + r.h // 2 - 11)
        rpg.ink_text(surface, c["where"], self.small, tx, r.y + r.h // 2 + 13, color=rpg.INK_DIM)
        if c.get("ready"):
            rpg.corner_gem(surface, r.right - 26, r.centery, (80, 210, 110), 9)


class PhoneState(GameState):
    def __init__(self, game, previous_state):
        super().__init__(game)
        from src.world import phone
        self.previous_state = previous_state
        self.book = phone.book(game)
        f = game.assets.fonts
        self.match_call = phone.is_match_call(game.story_manager)
        self.btn_back = rpg.RpgButton((20, 16, 132, 48), "BACK", f["button"], self.go_back, gem=False)
        self.list_rect = pygame.Rect(40, 128, 560, game.height - 128 - 110)
        self.view_rect = pygame.Rect(self.list_rect.right + 20, 128, game.width - 40 - self.list_rect.right - 20, self.list_rect.h)
        self.bar_rect = pygame.Rect(40, game.height - 94, game.width - 80, 72)
        pools = {}
        for a in game.loader.area_data.get("STORY_PROGRESSION", {}).values():
            for t in (a.get("trainer_pool") or []) if isinstance(a, dict) else []:
                if isinstance(t, dict) and t.get("name") and t.get("sprite"):
                    pools.setdefault(t["name"], t["sprite"])
        self.contacts = []
        for name, where, line in self.book:
            pic = _picture(game, name, pools.get(name))
            self.contacts.append({"name": name, "where": where, "line": line, "pic": pic,
                                  "pic_small": self._round(pic, 46) if pic is not None else None,
                                  "pic_big": self._round(pic, 200) if pic is not None else None,
                                  "ready": "ready for a rematch" in str(line).lower()})
        self.page = 0
        self.rows = []
        rh = (self.list_rect.h - 32 - (PER_PAGE - 1) * 10) // PER_PAGE
        for i in range(PER_PAGE):
            r = (self.list_rect.x + 16, self.list_rect.y + 16 + i * (rh + 10), self.list_rect.w - 32, rh)
            self.rows.append(ContactButton(r, {"name": "", "where": ""}, f["label"], f["caption"], (lambda k=i: self.call_row(k)), ACCENT))
        bh = self.bar_rect.h - 26
        self.btn_prev = rpg.RpgButton((self.bar_rect.right - 18 - 150, self.bar_rect.y + 13, 70, bh), "<", f["button"],
                                      lambda: self.turn(-1), gem=False)
        self.btn_next = rpg.RpgButton((self.bar_rect.right - 18 - 70, self.bar_rect.y + 13, 70, bh), ">", f["button"],
                                      lambda: self.turn(1), gem=False)
        v = self.view_rect
        self.btn_call = rpg.RpgButton((v.centerx - 110, v.bottom - 74, 220, 54), "CALL", f["button"], self.call_selected,
                                      accent=(80, 190, 110))
        self.selected = 0 if self.contacts else None
        self.box = None
        self.ringing = 0
        self._pending = None
        self._layout()

    @staticmethod
    def _round(img, size):
        """A trainer's picture cut to a round frame: the head and shoulders."""
        box = img.get_bounding_rect()
        img = img.subsurface(box) if box.w and box.h else img
        k = size * 1.2 / max(1, img.get_width())
        img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), max(1, int(img.get_height() * k))))
        out = pygame.Surface((size, size), pygame.SRCALPHA)
        out.blit(img, img.get_rect(midtop=(size // 2, 2)))
        mask = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255, 255), (size // 2, size // 2), size // 2 - 1)
        out.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        return out

    def pages(self):
        return max(1, (len(self.contacts) + PER_PAGE - 1) // PER_PAGE)

    def turn(self, d):
        self.page = (self.page + d) % self.pages()
        self._layout()

    def _layout(self):
        for k, b in enumerate(self.rows):
            i = self.page * PER_PAGE + k
            if i < len(self.contacts):
                b.contact, b.text, b.visible = self.contacts[i], self.contacts[i]["name"], True
            else:
                b.visible = False
        many = self.pages() > 1
        self.btn_prev.visible = self.btn_next.visible = many
        self.btn_call.visible = self.selected is not None

    def call_row(self, k):
        i = self.page * PER_PAGE + k
        if i < len(self.contacts):
            self.selected = i
            self.call(self.contacts[i]["line"])

    def call_selected(self):
        if self.selected is not None:
            self.call(self.contacts[self.selected]["line"])

    def call(self, line):
        """Ring, ring... then they answer (the lines in the message box)."""
        self.ringing, self._pending = RING_FRAMES, line

    def _answer(self):
        self.box = ClassicDialogueBox(Utils.get_full_dialogue_rect(self.game), [self._pending], self.game.assets.fonts["med"],
                                      callback=self._hang_up)
        self._pending = None

    def _hang_up(self):
        self.box = None

    def go_back(self):
        from src.states.overworld import PlayState
        if isinstance(self.previous_state, PlayState):
            self.previous_state.is_resuming = True
        self.game.change_state(self.previous_state)

    def start(self):
        for b in [self.btn_back, self.btn_prev, self.btn_next, self.btn_call] + self.rows:
            self.game.ui_manager.add_element(b)

    def handle_events(self, events):
        for e in events:
            if self.box is None and e.type == pygame.KEYDOWN and e.key in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
                self.turn(-1 if e.key == pygame.K_PAGEUP else 1)
        if self.box is None:
            return
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN or (e.type == pygame.KEYDOWN and e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z)):
                self.box.advance()

    def update(self):
        if self.ringing:
            self.ringing -= 1
            if not self.ringing and self._pending is not None:
                self._answer()
        if self.box is not None:
            self.box.update()
        for k, b in enumerate(self.rows):   # (the row under the pointer is the one shown large)
            i = self.page * PER_PAGE + k
            b.active = i == self.selected
            if b.visible and b.rect.collidepoint(pygame.mouse.get_pos()) and not self.ringing and self.box is None:
                self.selected = i
        self.btn_call.visible = self.selected is not None and self.box is None and not self.ringing

    def draw(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        W = self.game.width
        rpg.leather_background(screen, ACCENT)
        rpg.ribbon(screen, W // 2, 14, "MATCH CALL" if self.match_call else "PHONE", f["button"], ACCENT, min_w=340)
        rpg.gold_text(screen, f"{len(self.contacts)} numbers", f["label"], W - 28, 96, align="right", color=rpg.GOLD_LIGHT)
        rpg.gilded_frame(screen, self.list_rect, ACCENT, fill=rpg.LEATHER)
        rpg.gilded_frame(screen, self.view_rect, ACCENT, fill=rpg.LEATHER)
        if not self.contacts:
            mid = self.list_rect.center
            rpg.ink_text(screen, "Nobody has given you", f["s_med"], mid[0], mid[1] - 18, align="center")
            rpg.ink_text(screen, "their number yet.", f["s_med"], mid[0], mid[1] + 14, align="center")
            self._draw_view_empty(screen, f)
        else:
            self._draw_view(screen, f, self.contacts[self.selected if self.selected is not None else 0])
        rpg.gilded_frame(screen, self.bar_rect, ACCENT, fill=rpg.LEATHER_DARK, radius=8)
        if not self.contacts:
            line = ("Beat a trainer while you carry your PokeNav, and they may ask for yours!" if self.match_call
                    else "Beat a trainer while you carry your Pokegear, and they may ask for yours!")
        else:
            ready = sum(1 for c in self.contacts if c["ready"])
            line = (f"{ready} ready for a rematch." if ready else "Tap a name to call.") + (
                f"   Page {self.page + 1} / {self.pages()}" if self.pages() > 1 else "")
        bf = f["s_med"] if f["s_med"].size(line)[0] < self.bar_rect.w - 200 else f["label"]
        rpg.ink_text(screen, line, bf, self.bar_rect.x + 30, self.bar_rect.centery)
        rpg.hint_chips(screen, ([("L/R", "Page")] if self.pages() > 1 else []) + [("ESC", "Back")], f["caption"], y=self.game.height - 11)
        self.game.ui_manager.draw(screen)
        if self.box is not None:
            self.box.draw(screen)

    def _signal(self, screen, x, y, n=4, color=rpg.GOLD):
        for k in range(4):
            h = 6 + k * 5
            pygame.draw.rect(screen, color if k < n else rpg.BRONZE, (x + k * 9, y - h, 6, h))

    def _draw_view_empty(self, screen, f):
        v = self.view_rect
        cx, cy = v.centerx, v.y + 150
        for k in range(3):
            pygame.draw.arc(screen, rpg.GOLD_DARK, pygame.Rect(0, 0, 60 + k * 50, 60 + k * 50).move(cx - 30 - k * 25, cy - 30 - k * 25),
                            math.pi * 0.25, math.pi * 0.75, 3)
        rpg.ink_text(screen, "No numbers yet", f["label"], cx, cy + 90, align="center", color=rpg.INK_DIM)

    def _draw_view(self, screen, f, c):
        v = self.view_rect
        cx, cy = v.centerx, v.y + 140
        t = pygame.time.get_ticks()
        if self.ringing:   # (rings spreading out while it rings)
            for k in range(3):
                rr = 100 + ((t // 12 + k * 30) % 90)
                lay = pygame.Surface((rr * 2 + 4, rr * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(lay, (*rpg.GOLD, max(0, 160 - (rr - 100) * 2)), (rr + 2, rr + 2), rr, 3)
                screen.blit(lay, (cx - rr - 2, cy - rr - 2))
        glow = pygame.Surface((240, 240), pygame.SRCALPHA)
        for r in range(118, 0, -10):
            pygame.draw.circle(glow, (*ACCENT, 12), (120, 120), r)
        screen.blit(glow, (cx - 120, cy - 120))
        pygame.draw.circle(screen, rpg.LEATHER_DARK, (cx, cy), 100)
        if c.get("pic_big") is not None:
            screen.blit(c["pic_big"], c["pic_big"].get_rect(center=(cx, cy)))
        pygame.draw.circle(screen, rpg.GOLD_DARK, (cx, cy), 104, 5)
        pygame.draw.circle(screen, rpg.GOLD, (cx, cy), 101, 2)
        rpg.ink_text(screen, c["name"], f["s_med"], cx, cy + 128, align="center")
        rpg.gold_text(screen, c["where"], f["label"], cx, cy + 158, align="center", color=rpg.GOLD_LIGHT)
        self._signal(screen, v.right - 66, v.y + 44, 4 if not self.ringing else 1 + (t // 150) % 4)
        state = "Calling..." if self.ringing else ("Ready for a rematch!" if c["ready"] else "")
        if state:
            rpg.ink_text(screen, state, f["label"], cx, cy + 190, align="center",
                         color=(140, 230, 160) if c["ready"] and not self.ringing else rpg.INK)
