# [REF-0074: Pokemon-Amie]
"""
Pokemon-Amie (Kalos Pokemon Centers; 12-13: and the MENU in every region, home_menu.py): choose a party Pokemon, then PET it
or PLAY with it. Both raise its affection (src/pokemon/affection.py), up to a daily limit per Pokemon. Affection gives
battle perks in every region.

12-20 (UI polish, Jordan: "the amie/super training/contests/etc. should have the native math checks removed. those mechanics
should work as cannon with the redesign"): no math. PET is X/Y's: rub your Pokemon with the pointer (or move the hand with the
arrows and hold A) - the head is its favourite spot. PLAY is Berry Picker, one of Amie's own games: your Pokemon thinks of a
berry; pick that one from the tree before it loses interest. The Royal RPG look (src/ui/rpg.py), the berries the game's own
item pictures.
"""
import math
import random
import pygame

from src.states.poffin import _MenuState
from src.ui import rpg, theme
from src.pokemon import affection
from src.ui.hearts import draw_heart, draw_hearts  # noqa: F401 (shared)

ACCENT = (214, 92, 140)
PLAY_ROUNDS = 3
PLAY_TIME_MS = 6000
PET_GAIN = 4
PLAY_GAIN, PLAY_QUICK_GAIN = 8, 12
RUB_NEED = 1400          # (how far the hand rubs, in pixels, for one pet; the head counts double)
BERRIES = ("ORAN_BERRY", "PECHA_BERRY", "CHERI_BERRY", "RAWST_BERRY", "ASPEAR_BERRY", "LEPPA_BERRY", "PERSIM_BERRY",
           "SITRUS_BERRY", "CHESTO_BERRY", "LUM_BERRY")
TREE_BERRIES = 6

PET_LINES = ("{n} closed its eyes happily.", "{n} nuzzled your hand!", "{n} wiggled with joy!",
             "{n} made a happy little sound.")


def trimmed(img):
    """A sprite without its empty border (the Pokemon pictures sit on a square canvas)."""
    if img is None:
        return None
    box = img.get_bounding_rect()
    return img.subsurface(box) if box.w and box.h else img


class AmieState(_MenuState):
    # (petting and Berry Picker read the arrows and A themselves; the menus leave them to the buttons - src/ui/keyboard.py)
    own_arrows = property(lambda self: "enter" if self.phase in ("PLAY", "PET") else None)

    def __init__(self, game, previous_state):
        super().__init__(game, previous_state)
        self.mon = None
        self.phase = "PICK"
        self.pending = None
        self.hand = [game.width // 2, game.height // 2]
        self.rub = 0
        self.floaters = []      # (hearts floating up from where you rub: [x, y, life])
        self.tree = []
        self.wanted = None
        self.cursor = 0
        self._last_mouse = None
        flags = self.story.story_flags
        if not flags.get("amie_explained"):
            flags["amie_explained"] = True
            self.pending = ["Welcome to Pokemon-Amie!",
                            "Pet your Pokemon or play with it to raise its affection.",
                            "Pokemon that love you try harder in battle: they earn more XP, can hang on",
                            "after a big hit, dodge attacks, shake off status and land more critical hits!"]
        W, H = game.width, game.height
        self.room = pygame.Rect(32, 96, W - 32 - 360, H - 96 - 110)
        self.info = pygame.Rect(self.room.right + 16, 96, W - 32 - self.room.right - 16, self.room.h)
        self.bar = pygame.Rect(32, H - 98, W - 64, 76)

    # -- buttons -------------------------------------------------------------
    def _row(self, specs, rect=None, w=210):
        r = rect or self.bar
        n = len(specs)
        gap = 14
        w = min(w, (r.w - 40 - gap * (n - 1)) // max(1, n))
        x = r.centerx - (n * w + (n - 1) * gap) // 2
        f = self.game.assets.fonts
        return [rpg.RpgButton((x + i * (w + gap), r.y + 12, w, r.h - 24), text, f["button"] if len(text) < 12 else f["label"], cb,
                              accent=acc or ACCENT)
                for i, (text, cb, acc) in enumerate(specs)]

    # -- choosing a Pokemon ----------------------------------------------
    def show_party(self):
        self.phase = "PICK"
        self.mon = None
        self.dialogue_box.set_visibility(False)
        team = [p for p in self.story.player_team if p and not getattr(p, "is_egg", False)]
        f = self.game.assets.fonts
        buttons = []
        cw, ch = (self.room.w - 48 - 2 * 16) // 3, (self.room.h - 90 - 16) // 2
        for i, p in enumerate(team[:6]):
            x = self.room.x + 24 + (i % 3) * (cw + 16)
            y = self.room.y + 70 + (i // 3) * (ch + 16)
            b = rpg.RpgButton((x, y, cw, ch), f"{p.display_name.upper()}  Lv{p.level}", f["label"], (lambda p=p: self.pick(p)),
                              accent=ACCENT, gem=False)
            b.mon = p
            b.draw = (lambda surf, b=b: self._draw_card(surf, b))
            buttons.append(b)
        buttons += self._row([("LEAVE", self.leave, (150, 60, 60))], w=240)
        self.set_buttons(buttons)

    def _draw_card(self, surf, b):
        r, p = b.rect, b.mon
        lit = b.active or r.collidepoint(pygame.mouse.get_pos())
        rpg.gilded_frame(surf, r, ACCENT, fill=theme.mix(ACCENT, rpg.LEATHER, 0.7) if lit else rpg.LEATHER, gems=lit, radius=12)
        img = trimmed(p.image)
        if img is not None:
            h = min(r.h - 96, int((r.w - 30) * img.get_height() / max(1, img.get_width())))
            k = h / max(1, img.get_height())
            img = pygame.transform.scale(img, (max(1, int(img.get_width() * k)), h))
            bob = int(4 * math.sin(pygame.time.get_ticks() / 200)) if lit else 0
            surf.blit(img, img.get_rect(midbottom=(r.centerx, r.bottom - 60 + bob)))
        f = self.game.assets.fonts
        rpg.ink_text(surf, f"{p.display_name}  Lv{p.level}", f["label"], r.centerx, r.bottom - 44, align="center")
        draw_hearts(surf, p, r.centerx, r.bottom - 18, size=18)

    def pick(self, poke):
        self.mon = poke
        self.show_actions()

    def show_actions(self):
        self.phase = "WITH"
        self.dialogue_box.set_visibility(False)
        self.set_buttons(self._row([("PET", self.pet, (230, 120, 160)), ("PLAY", self.play, (90, 150, 230)),
                                    ("OTHERS", self.show_party, (120, 100, 160)), ("LEAVE", self.leave, (150, 60, 60))]))

    def _limit_lines(self):
        return [f"{self.mon.display_name.upper()} has had lots of attention today.",
                "Come back tomorrow to bond some more!"]

    def _heart_lines(self, before):
        after = affection.hearts(self.mon)
        if after > before:
            return [f"{self.mon.display_name.upper()}'s affection rose to {after} heart{'s' if after > 1 else ''}!"]
        return []

    # -- pet: rub it ---------------------------------------------------------
    def pet(self):
        if affection.gain_today(self.mon) >= affection.DAILY_CAP:
            self.say(self._limit_lines(), self.show_actions)
            return
        self.phase, self.rub = "PET", 0
        self.hand = list(self._mon_rect().center)
        self._last_mouse = None
        self.set_buttons(self._row([("DONE", self.show_actions, (110, 110, 130))], w=240))

    def _mon_rect(self):
        img = trimmed(self.mon.image) if self.mon else None
        h = int(self.room.h * (0.46 if self.phase == "PLAY" else 0.56))
        w = int(img.get_width() * h / max(1, img.get_height())) if img else h
        if w > self.room.w * 0.45:
            w = int(self.room.w * 0.45)
            h = int(img.get_height() * w / max(1, img.get_width())) if img else w
        cx = self.room.x + int(self.room.w * 0.72) if self.phase == "PLAY" else self.room.centerx
        return pygame.Rect(0, 0, w, h).move(cx - w // 2, self.room.bottom - 50 - h)

    def rub_at(self, x, y, dist):
        """The hand moved dist pixels while touching at (x, y): rubbing if it is on the Pokemon (its head counts double)."""
        body = self._mon_rect().inflate(-self._mon_rect().w // 5, -self._mon_rect().h // 8)
        if not body.collidepoint(x, y) or dist <= 0:
            return
        head = y < body.y + body.h * 0.4
        self.rub += dist * (2 if head else 1)
        if random.random() < min(0.6, dist / 30):
            self.floaters.append([x + random.randint(-14, 14), y - 10, 40])
        if self.rub >= RUB_NEED:
            self._pet_done()

    def _pet_done(self):
        self.phase = "WAIT"
        name = self.mon.display_name.upper()
        before = affection.hearts(self.mon)
        got = affection.add(self.mon, PET_GAIN)
        if not got:
            self.say(self._limit_lines(), self.show_actions)
            return
        for _ in range(10):
            r = self._mon_rect()
            self.floaters.append([random.randint(r.x, r.right), random.randint(r.y, r.centery), 50])
        self.say([random.choice(PET_LINES).format(n=name)] + self._heart_lines(before), self.show_actions)

    # -- play: Berry Picker --------------------------------------------------
    def play(self):
        if affection.gain_today(self.mon) >= affection.DAILY_CAP:
            self.say(self._limit_lines(), self.show_actions)
            return
        self.round, self.earned = 0, 0
        self.before = affection.hearts(self.mon)
        self.say([f"{self.mon.display_name.upper()} wants to play Berry Picker!",
                  "It's thinking of a berry. Pick that one from the tree, quickly!"], self.ask)

    def ask(self):
        self.set_buttons([])
        self.dialogue_box.set_visibility(False)
        self.tree = random.sample(BERRIES, TREE_BERRIES)
        self.wanted = random.choice(self.tree)
        self.cursor = 0
        self.asked_at = pygame.time.get_ticks()
        self.phase = "PLAY"

    def time_left(self):
        return max(0, PLAY_TIME_MS - (pygame.time.get_ticks() - self.asked_at))

    def _tree_spots(self):
        r = self.room
        cx, cy = r.x + r.w * 0.30, r.y + r.h * 0.42
        out = []
        for i in range(TREE_BERRIES):
            a = math.pi * (0.95 + 1.1 * i / (TREE_BERRIES - 1))
            out.append(pygame.Rect(0, 0, 76, 76).move(int(cx + math.cos(a) * r.w * 0.20) - 38, int(cy + math.sin(a) * r.h * 0.26) - 38))
        return out

    def pick_berry(self, i):
        if self.phase != "PLAY":
            return
        elapsed = pygame.time.get_ticks() - self.asked_at
        name = self.mon.display_name.upper()
        if self.tree[i] != self.wanted:
            msg = f"{name} tilted its head. Not that one..."
        elif elapsed > PLAY_TIME_MS:
            msg = f"{name} got a little bored waiting..."
        else:
            quick = elapsed <= PLAY_TIME_MS / 2
            got = affection.add(self.mon, PLAY_QUICK_GAIN if quick else PLAY_GAIN)
            self.earned += got
            msg = f"{name} gobbled it up, overjoyed!" if quick else f"{name} munched it happily!"
            r = self._mon_rect()
            for _ in range(6 if quick else 3):
                self.floaters.append([random.randint(r.x, r.right), r.y + 20, 46])
        self._next(msg)

    def _next(self, msg):
        self.phase = "WAIT"
        self.round += 1
        if self.round >= PLAY_ROUNDS:
            lines = [msg, f"You played with {self.mon.display_name.upper()}! (+{self.earned} affection)"]
            lines += self._heart_lines(self.before)
            self.say(lines, self.show_actions)
        else:
            self.say([msg], self.ask)

    # -- the rest -------------------------------------------------------------
    def leave(self):
        self.set_buttons([])
        self.drop_problem()
        self.game.data.save()
        self.game.change_state(self.previous_state)

    def handle_events(self, events):
        for e in events:
            if self.phase == "PLAY":
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    for i, r in enumerate(self._tree_spots()):
                        if r.collidepoint(e.pos):
                            self.pick_berry(i)
                            break
                elif e.type == pygame.KEYDOWN:
                    if e.key in (pygame.K_LEFT, pygame.K_UP):
                        self.cursor = (self.cursor - 1) % TREE_BERRIES
                    elif e.key in (pygame.K_RIGHT, pygame.K_DOWN):
                        self.cursor = (self.cursor + 1) % TREE_BERRIES
                    elif e.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_z):
                        self.pick_berry(self.cursor)
            elif self.phase == "PET" and e.type == pygame.MOUSEMOTION:
                if e.buttons[0]:
                    self.hand = list(e.pos)
                    self.rub_at(e.pos[0], e.pos[1], abs(e.rel[0]) + abs(e.rel[1]))
                else:
                    self.hand = list(e.pos)
            if self.phase not in ("PICK", "WITH") and e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                if self.phase in ("PET", "PLAY"):
                    self.show_actions()

    def update(self):
        super().update()
        if self.phase == "PLAY" and self.time_left() <= 0:
            self._next(f"{self.mon.display_name.upper()} got a little bored waiting...")
        if self.phase == "PET":   # (the arrows move the hand; holding A rubs)
            keys = pygame.key.get_pressed()
            dx = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 9
            dy = (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * 9
            if dx or dy:
                self.hand = [self.hand[0] + dx, self.hand[1] + dy]
                if keys[pygame.K_SPACE] or keys[pygame.K_RETURN] or keys[pygame.K_z]:
                    self.rub_at(self.hand[0], self.hand[1], abs(dx) + abs(dy))
        for fl in self.floaters:
            fl[1] -= 1.6
            fl[2] -= 1
        self.floaters = [fl for fl in self.floaters if fl[2] > 0]
        if self.phase == "PICK":
            for b in self.buttons:
                b.active = False

    def start(self):
        self.game.ui_manager.add_element(self.dialogue_box)
        if self.pending:
            lines, self.pending = self.pending, None
            self.say(lines, self.show_party)
        else:
            self.show_party()

    # -- drawing --------------------------------------------------------------
    def _draw_room(self, screen):
        r = self.room
        rpg.gilded_frame(screen, r, ACCENT, fill=(250, 226, 214))
        inner = r.inflate(-16, -16)
        wall = pygame.Surface(inner.size)
        floor_y = int(inner.h * 0.68)
        for y in range(inner.h):
            if y < floor_y:
                c = theme.mix((255, 236, 226), (248, 204, 214), y / floor_y)
            else:
                c = theme.mix((214, 160, 120), (176, 120, 88), (y - floor_y) / max(1, inner.h - floor_y))
            pygame.draw.line(wall, c, (0, y), (inner.w, y))
        for x in range(0, inner.w, 90):   # (the floorboards)
            pygame.draw.line(wall, (160, 108, 78), (x, floor_y), (x - 40, inner.h), 2)
        win = pygame.Rect(inner.w - 230, 34, 170, 130)   # (a window with the sky)
        pygame.draw.rect(wall, (170, 216, 250), win, border_radius=8)
        pygame.draw.rect(wall, (255, 255, 255), win, 8, border_radius=8)
        pygame.draw.line(wall, (255, 255, 255), win.midtop, win.midbottom, 5)
        pygame.draw.line(wall, (255, 255, 255), win.midleft, win.midright, 5)
        mask = pygame.Surface(inner.size, pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255, 255), mask.get_rect(), border_radius=8)
        wall = wall.convert_alpha()
        wall.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        screen.blit(wall, inner)
        t = pygame.time.get_ticks()
        for i in range(8):   # (soft hearts drifting up the wall)
            x = inner.x + int((i * 137 + 40) % inner.w)
            y = inner.y + floor_y - int(((t / 2400 + i * 0.37) % 1) * floor_y * 0.9)
            draw_heart(screen, x, y, 14, (255, 200, 214))

    def _draw_mon(self, screen):
        img = trimmed(self.mon.image)
        if img is None:
            return
        r = self._mon_rect()
        t = pygame.time.get_ticks()
        bob = int(6 * math.sin(t / 250))
        if self.phase == "PET" and self.rub:
            bob = int(10 * math.sin(t / 90))   # (wiggles while you rub it)
        sh = pygame.Surface((r.w, 40), pygame.SRCALPHA)
        pygame.draw.ellipse(sh, (0, 0, 0, 60), sh.get_rect())
        screen.blit(sh, (r.x, r.bottom - 20))
        screen.blit(pygame.transform.scale(img, r.size), r.move(0, bob))

    def _draw_tree(self, screen):
        r = self.room
        cx, cy = int(r.x + r.w * 0.30), int(r.y + r.h * 0.42)
        pygame.draw.rect(screen, (120, 80, 50), (cx - 22, cy, 44, r.bottom - 30 - cy), border_radius=8)
        for dx, dy, rr in ((0, -20, 150), (-110, 30, 100), (110, 30, 100), (-60, -90, 90), (60, -90, 90)):
            pygame.draw.circle(screen, (70, 150, 80), (cx + dx, cy + dy), rr)
        for dx, dy, rr in ((0, -20, 150), (-110, 30, 100), (110, 30, 100)):
            pygame.draw.circle(screen, (96, 176, 96), (cx + dx - 16, cy + dy - 18), rr - 40)
        for i, (key, spot) in enumerate(zip(self.tree, self._tree_spots())):
            lit = i == self.cursor or spot.collidepoint(pygame.mouse.get_pos())
            if lit:
                pygame.draw.circle(screen, (255, 240, 170), spot.center, 40)
                pygame.draw.circle(screen, rpg.GOLD, spot.center, 40, 3)
            img = self.game.assets.get_item_image(key)
            if img is not None:
                img = pygame.transform.scale(img, (60, 60))
                screen.blit(img, img.get_rect(center=spot.center))

    def _draw_bubble(self, screen):
        r = self._mon_rect()
        b = pygame.Rect(0, 0, 130, 110)
        b.midbottom = (max(self.room.x + 90, r.x - 20), r.y + 16)
        for k, (dx, dy, rr) in enumerate(((-34, 18, 8), (-50, 34, 5))):
            pygame.draw.circle(screen, (255, 255, 255), (b.x + 20 + dx // 2, b.bottom + dy - 6), rr)
        pygame.draw.ellipse(screen, (255, 255, 255), b)
        pygame.draw.ellipse(screen, (200, 170, 180), b, 3)
        img = self.game.assets.get_item_image(self.wanted)
        if img is not None:
            img = pygame.transform.scale(img, (64, 64))
            screen.blit(img, img.get_rect(center=b.center))

    def _draw_info(self, screen):
        f = self.game.assets.fonts
        r = self.info
        rpg.gilded_frame(screen, r, ACCENT, fill=rpg.LEATHER)
        if self.mon is None:
            rpg.gold_text(screen, "WHO'S VISITING?", f["label"], r.centerx, r.y + 36, align="center", color=rpg.GOLD_LIGHT)
            rpg.divider(screen, r.x + 20, r.y + 60, r.w - 40, gem=ACCENT)
            for k, ln in enumerate(("Pet it or play with it", "to raise its affection.", "", "Pokemon that love you",
                                    "fight harder for you!")):
                rpg.ink_text(screen, ln, f["caption"], r.centerx, r.y + 92 + k * 28, align="center", color=rpg.INK_DIM)
            return
        rpg.ink_text(screen, self.mon.display_name.upper(), f["s_med"], r.centerx, r.y + 34, align="center")
        rpg.gold_text(screen, f"Lv{self.mon.level}", f["label"], r.centerx, r.y + 66, align="center", color=rpg.GOLD_LIGHT)
        rpg.divider(screen, r.x + 20, r.y + 88, r.w - 40, gem=ACCENT)
        draw_hearts(screen, self.mon, r.centerx, r.y + 124, size=34)
        from src.ui.dialogue import wrap_text
        mood = f"{self.mon.display_name} {affection.mood(self.mon).strip('()').strip()}"
        for k, ln in enumerate(wrap_text(mood, f["caption"], r.w - 40)[:2]):
            rpg.ink_text(screen, ln, f["caption"], r.centerx, r.y + 160 + k * 24, align="center", color=rpg.INK_DIM)
        rpg.gold_text(screen, "TODAY", f["caption"], r.x + 24, r.y + 210, color=rpg.GOLD_LIGHT)
        bar = pygame.Rect(r.x + 24, r.y + 228, r.w - 48, 16)
        rpg.inset(screen, bar, fill=rpg.LEATHER_DARK)
        fill = bar.inflate(-4, -4)
        fill.w = int(fill.w * min(1, affection.gain_today(self.mon) / affection.DAILY_CAP))
        if fill.w:
            pygame.draw.rect(screen, ACCENT, fill, border_radius=5)
        how = {"PET": ("Rub it with the pointer,", "or arrows + hold A.", "Its head is its favourite!"),
               "PLAY": ("Pick the berry it's", "thinking of from the tree!", ""),
               }.get(self.phase, ("", "", ""))
        for k, ln in enumerate(how):
            rpg.ink_text(screen, ln, f["caption"], r.centerx, r.y + 280 + k * 28, align="center")
        if self.phase == "PET":
            meter = pygame.Rect(r.x + 24, r.bottom - 60, r.w - 48, 22)
            rpg.inset(screen, meter, fill=rpg.LEATHER_DARK)
            m = meter.inflate(-4, -4)
            m.w = int(m.w * min(1, self.rub / RUB_NEED))
            if m.w:
                pygame.draw.rect(screen, (255, 150, 190), m, border_radius=6)
            draw_heart(screen, meter.right - 6, meter.centery, 22, (255, 110, 150))
        if self.phase == "PLAY":
            meter = pygame.Rect(r.x + 24, r.bottom - 60, r.w - 48, 22)
            rpg.inset(screen, meter, fill=rpg.LEATHER_DARK)
            m = meter.inflate(-4, -4)
            ratio = self.time_left() / PLAY_TIME_MS
            m.w = int(m.w * ratio)
            if m.w:
                pygame.draw.rect(screen, (120, 210, 120) if ratio > 0.5 else rpg.GOLD if ratio > 0.25 else (220, 80, 70), m,
                                 border_radius=6)
            rpg.ink_text(screen, f"Berry {min(self.round + 1, PLAY_ROUNDS)} / {PLAY_ROUNDS}", f["caption"], r.centerx,
                         r.bottom - 84, align="center", color=rpg.INK_DIM)

    def draw(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        rpg.leather_background(screen, ACCENT)
        rpg.ribbon(screen, self.game.width // 2, 14, "POKEMON-AMIE", f["button"], ACCENT, min_w=380)
        self._draw_room(screen)
        if self.mon is not None:
            if self.phase == "PLAY":
                self._draw_tree(screen)
            self._draw_mon(screen)
            if self.phase == "PLAY":
                self._draw_bubble(screen)
        for x, y, life in self.floaters:
            draw_heart(screen, int(x), int(y), 18, (255, 120, 160) if life > 15 else (255, 180, 200))
        self._draw_info(screen)
        if not self.dialogue_box.visible:
            rpg.gilded_frame(screen, self.bar, ACCENT, fill=rpg.LEATHER_DARK, radius=8)
            if self.phase == "PLAY":
                rpg.ink_text(screen, "Tap the berry - or arrows to choose and A to pick!", f["label"], self.bar.centerx,
                             self.bar.centery, align="center")
        self.game.ui_manager.draw(screen)
        if self.phase == "PET":   # (the hand)
            hx, hy = self.hand
            pygame.draw.circle(screen, (0, 0, 0), (hx + 2, hy + 3), 17)
            pygame.draw.circle(screen, (255, 222, 196), (hx, hy), 16)
            for k in range(4):
                pygame.draw.circle(screen, (255, 222, 196), (hx - 12 + k * 8, hy - 16), 6)
            pygame.draw.circle(screen, (150, 100, 80), (hx, hy), 16, 2)
        rpg.hint_chips(screen, [("ESC", "Back")], f["caption"], y=self.game.height - 11)
