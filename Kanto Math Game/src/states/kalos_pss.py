"""The PSS's screen (12-15, Systems 2), laid out from Jordan's picture: the Kalos device held close, your friends down the
left, the Trainers nearby on the right, the Holo Caster's news and the PSS's own buttons along the bottom. The rules (who's
there, the battles, the trades, the Wonder Trade) are src/world/kalos_pss.py's. Everything pressed is a button, so the arrows
and a controller move between them; Page Up / Down (L / R) turn the Trainers' pages, ESC goes back."""
import datetime

import pygame

from src.states.base import GameState
from src.ui.widgets import Button
from src.world import kalos_pss as pss

ZOOM = 1.3
NAVY, DIM, WHITE = (28, 44, 72), (98, 116, 146), (255, 255, 255)
RED, BLUE, GREEN, ORANGE, GREY = (222, 66, 74), (48, 122, 220), (46, 168, 92), (236, 142, 44), (132, 144, 164)
TEAL, PURPLE = (26, 168, 178), (134, 92, 206)
STATUS = {"BATTLE": ("READY TO BATTLE", RED), "TRADE": ("WANTS TO TRADE", BLUE), "ONLINE": ("ONLINE", GREEN),
          "EXPLORING": ("EXPLORING", ORANGE), "IDLE": ("IDLE", GREY)}
SHORT = {"BATTLE": "BATTLE", "TRADE": "TRADE"}
NEWS = {"CHALLENGE": RED, "TRADE": BLUE, "WONDER": PURPLE, "CLIP": TEAL, "NEWS": GREEN}
SWAP = 96   # frames of the trade


class PssButton(Button):
    """A flat rounded button."""
    def __init__(self, rect, text, font, callback, color):
        super().__init__(rect, text, font, callback, bg_color=color, autosize=False)

    def draw(self, to):
        if not self.visible:
            return
        hot = self.rect.collidepoint(pygame.mouse.get_pos())
        col = tuple(min(255, int(c * (1.14 if hot else 1))) for c in self.bg_color)
        pygame.draw.rect(to, tuple(int(c * 0.72) for c in self.bg_color), self.rect.move(0, 2), border_radius=8)
        pygame.draw.rect(to, col, self.rect, border_radius=8)
        img = self.font.render(self.text, True, WHITE)
        to.blit(img, img.get_rect(center=self.rect.center))


_RUNS = {}


def _across(size, a, b, down=False):
    """A smooth run of colour from a to b (drawn line by line, once: smoothscale reads past so small a picture)."""
    k = (tuple(size), a, b, down)
    if k not in _RUNS:
        w, h = k[0]
        out, n = pygame.Surface((w, h)), h if down else w
        for i in range(n):
            col = tuple(int(p + (q - p) * i / max(1, n - 1)) for p, q in zip(a, b))
            pygame.draw.line(out, col, (0, i) if down else (i, 0), (w - 1, i) if down else (i, h - 1))
        _RUNS[k] = out
    return _RUNS[k]


class PssState(GameState):
    Button, box_ink = PssButton, NAVY   # (the trading screen has its own: src/states/trading.py)

    def _box_back(self, to, r):
        pygame.draw.rect(to, WHITE, r, border_radius=14)
        pygame.draw.rect(to, (30, 96, 206), r, 4, border_radius=14)

    def __init__(self, game, menu):
        super().__init__(game)
        self.menu = menu          # (the Kalos device: BACK goes to it)
        self.page = 0
        self.ask = None           # {"lines", "yes", "no", "left", "right"}: a question, or a word with only OK
        self.trade = None         # {"old", "new", "t", "lines"}: a trade as it happens
        d = menu.dev
        body = menu.body
        w, h = body.get_size()
        self.body = pygame.transform.smoothscale(body, (int(w * ZOOM), int(h * ZOOM)))
        sx, sy, sw, sh = d["screen"]
        gw, gh = int(sw * ZOOM), int(sh * ZOOM)
        self.glass = pygame.Rect((game.width - gw) // 2, (game.height - gh) // 2, gw, gh)
        self.at = (self.glass.x - int(sx * ZOOM), self.glass.y - int(sy * ZOOM))
        self.ground = _across(self.glass.size, (40, 104, 190), (92, 214, 220), down=True)
        g = self.glass
        self.left = pygame.Rect(g.x + 10, g.y + 54, 372, 368)
        self.right = pygame.Rect(g.x + 392, g.y + 54, g.w - 402, 368)
        self.news = pygame.Rect(g.x + 10, g.y + 430, 566, 168)
        self.tools = pygame.Rect(g.x + 586, g.y + 430, g.w - 596, 168)
        self._faces = {}
        self._news = []
        self.buttons = []

    # ---------------------------------------------------------------- what's on it
    def start(self):
        self.game.story_manager.story_flags[pss.KEY + "_on"] = True
        self.refresh()

    def refresh(self):
        """Everything as it is now, and its buttons."""
        rec = pss.day(self.game)
        self.friends = pss.friends(self.game)
        self.near = list(rec["near"])
        self.page = max(0, min(self.page, self.pages() - 1))
        self._news = pss.feed(self.game)
        self.state_of = {k: pss.status(self.game, k) for k in self.friends + self.shown()}
        f, g = self.game.assets.fonts, self.glass
        out = []
        for i, who in enumerate(self.friends):
            r, x = self.friend_rect(i), self.friend_rect(i).right - 106
            rows = self._offers(who)
            for n, (word, go, col) in enumerate(rows):
                h = 30 if len(rows) > 1 else 36
                y = r.centery - (len(rows) * (h + 6) - 6) // 2 + n * (h + 6)
                out.append(PssButton((x, y, 98, h), word, f["caption"], go, col))
        for i, who in enumerate(self.shown()):
            r = self.near_rect(i)
            rows = self._offers(who)
            w = (r.w - 12 - 4 * (len(rows) - 1)) // max(1, len(rows))
            for n, (word, go, col) in enumerate(rows):
                out.append(PssButton((r.x + 6 + n * (w + 4), r.bottom - 34, w, 28), word, f["caption"], go, col))
        t = self.tools
        for i, (word, go, col) in enumerate((("O-POWERS", self.o_powers, ORANGE), ("HOLO CASTER", self.holo, TEAL),
                                             ("WONDER TRADE", self.wonder, PURPLE), ("CO-OP", self.coop, BLUE))):
            w = (t.w - 30) // 2
            out.append(PssButton((t.x + 10 + (i % 2) * (w + 10), t.y + 42 + (i // 2) * 60, w, 52), word, f["label"], go, col))
        foot = [("BACK", self.back, (70, 92, 132)), ("HELP", self.help, (70, 92, 132)), ("EXIT PSS", self.leave, RED)]
        if self.pages() > 1:
            foot.insert(1, ("MORE TRAINERS", lambda: self.turn(1), (70, 92, 132)))
        x = g.x + 10
        for word, go, col in foot:
            w = 170 if len(word) > 8 else 120
            if word == "EXIT PSS":
                x = g.right - 10 - w
            out.append(PssButton((x, g.bottom - 40, w, 32), word, f["caption"], go, col))
            x += w + 10
        self.buttons = out
        self._show()

    def _show(self):
        ui = self.game.ui_manager
        ui.elements[:] = [e for e in ui.elements if not isinstance(e, PssButton)]
        f = self.game.assets.fonts
        self.box_buttons = []
        if self.ask:
            r = self.box_rect()
            words = [("YES", self.ask["yes"], GREEN), ("NO", self.ask.get("no") or self.shut, GREY)] if self.ask.get("yes") else \
                    [("OK", self.ask.get("no") or self.shut, BLUE)]
            x = r.centerx - (len(words) * 150 - 14) // 2
            self.box_buttons = [self.Button((x + i * 150, r.bottom - 56, 136, 42), w, f["label"], go, c) for i, (w, go, c) in enumerate(words)]
        for b in self.buttons:   # (the arrows keep to the box while it's up)
            b.nav_hidden = bool(self.ask or self.trade)
        for b in self.box_buttons if self.ask else [] if self.trade else self.buttons:
            ui.add_element(b)

    def _offers(self, who):
        """The buttons on somebody's card."""
        out = []
        if pss.can_battle(self.game, who):
            out.append(("BATTLE", lambda: self.battle(who), RED))
        if (pss.day(self.game).get("offer") or {}).get("who") == who:
            out.append(("TRADE", self.offer, BLUE))
        return out

    def pages(self):
        return max(1, -(-len(self.near) // pss.PAGE))

    def shown(self):
        return self.near[self.page * pss.PAGE:(self.page + 1) * pss.PAGE]

    def turn(self, n):
        self.page = (self.page + n) % self.pages()
        self.refresh()

    def friend_rect(self, i):
        return pygame.Rect(self.left.x + 6, self.left.y + 38 + i * 82, self.left.w - 12, 76)

    def near_rect(self, i):
        w = (self.right.w - 12 - 25) // 6
        return pygame.Rect(self.right.x + 6 + (i % 6) * (w + 5), self.right.y + 38 + (i // 6) * 164, w, 158)

    def box_rect(self):
        h = 330 if self.ask and (self.ask.get("left") or self.ask.get("right")) else 220
        return pygame.Rect(0, 0, 660, h).move(self.glass.centerx - 330, self.glass.centery - h // 2)

    # ---------------------------------------------------------------- what the buttons do
    def say(self, lines, then=None, **more):
        """A box on the PSS: only OK, or YES / NO with "yes"."""
        self.ask = dict(more, lines=[str(s) for s in lines], no=then)
        self._show()

    def shut(self):
        self.ask = None
        self.refresh()

    def _return(self, lines=None):
        """Back from something opened off the PSS."""
        self.game.change_state(self)
        if lines:
            self.game.show_dialogue(lines)

    def back(self):
        self.game.change_state(self.menu)

    def leave(self):
        """Out, and the device with it: the map."""
        self.game.change_state(self.menu.previous_state)

    def help(self):
        self.say(["Battle each friend once a day. Their teams grow with your badges.",
                  "Trainers you've beaten turn up nearby. A few want a rematch each day.",
                  "Someone may offer a trade, and the Wonder Trade works once a day."])

    def o_powers(self):
        from src.world import kalos_opowers
        if self.game.story_manager.inventory.get("O_POWERS", 0) <= 0:
            return self.say(["You don't have any O-Powers yet."])
        kalos_opowers.use_item(self, self._return)

    def holo(self):
        from src.world import kalos_story
        kalos_story.holo_caster(self, self._return)

    def coop(self):
        from src.states.coop_lobby import CoopState
        self.game.change_state(CoopState(self.game, self.menu.previous_state, "host"))

    def battle(self, who):
        name = pss.name_of(self.game, who)
        if not pss.able(self.game):
            return self.say(["Your Pokemon can't battle. Heal them first!"])
        info = pss.battle_info(self.game, who)
        self.say(["Battle %s?" % name, "%d Pokemon, up to Lv. %d" % (len(info["team"]), max(info["levels"]))],
                 yes=lambda: pss.start_battle(self.game, who, self.menu.previous_state))

    # ---------------------------------------------------------------- trades
    def _pic(self, p=None, species=None):
        a = self.game.assets
        img = a.get_pokemon_image(p.id, getattr(p, "form", "normal") or "normal", bool(p.is_shiny)) if p is not None else \
            a.get_pokemon_image(int(species), "normal", False)
        cut = img.subsurface(img.get_bounding_rect())
        k = 130 / max(1, max(cut.get_size()))
        return pygame.transform.scale(cut, (max(1, int(cut.get_width() * k)), max(1, int(cut.get_height() * k))))

    def _pick(self, title, rows, chosen):
        """Which of your Pokemon?"""
        from src.states.systems.pick_list import PickListState

        def done(v):
            if v is not None:
                chosen(*v)
        self.game.change_state(PickListState(self.game, self, title, [(pss.label(w, i, p), (w, i, p)) for w, i, p in rows], done))

    def offer(self):
        o = pss.day(self.game)["offer"]
        name, want, give = pss.name_of(self.game, o["who"]), pss.species_name(self.game, o["want"]), pss.species_name(self.game, o["give"])
        have = pss.yours(self.game, o["want"])
        if not have:
            return self.say(["%s wants %s for %s." % (name, want, give), "You don't have one to spare. The offer stands until tomorrow."],
                            left=self._pic(species=o["want"]), right=self._pic(species=o["give"]))

        def sure(w, i, p):
            self.say(["Trade your %s (Lv. %d) for %s's %s?" % (pss.mon_name(p), p.level, name, give), "You can't undo a trade."],
                     yes=lambda: self._go(p, lambda: pss.take_offer(self.game, w, i)), left=self._pic(p), right=self._pic(species=o["give"]))
        if len(have) == 1:
            return sure(*have[0])
        self._pick("TRADE WHICH %s?" % want.upper(), have, sure)

    def wonder(self):
        if not self.friends or not self.game.story_manager.catch_unlocked():
            return self.say(["The Wonder Trade isn't open yet."])
        if not pss.wonder_ready(self.game):
            return self.say(["You've had today's Wonder Trade. Come back tomorrow!"])
        have = pss.yours(self.game)
        if not have:
            return self.say(["You have no Pokemon to spare.", "Your only party Pokemon, Eggs and very rare Pokemon stay with you."])

        def sure(w, i, p):
            self.say(["Send %s (Lv. %d) on a Wonder Trade?" % (pss.mon_name(p), p.level), "You'll get a surprise Pokemon. You can't undo it."],
                     yes=lambda: self._go(p, lambda: pss.wonder(self.game, w, i)), left=self._pic(p))
        self._pick("WONDER TRADE: SEND WHICH?", have, sure)

    def _go(self, p, make):
        old = self._pic(p)
        got = make()
        self.ask = None
        if not got:
            return self.say(["The trade fell through."])
        new = got[1]
        who = got[2] if len(got) > 2 else pss.name_of(self.game, pss.day(self.game)["traded"][0])
        self.trade = {"old": old, "new": self._pic(new), "t": 0,
                      "lines": ["%s was traded for %s!" % (pss.mon_name(got[0]), pss.mon_name(new)), "It came from %s." % who]}
        self._show()

    # ---------------------------------------------------------------- keys
    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if self.trade:
                    self.trade["t"] = max(self.trade["t"], SWAP)
                elif self.ask:
                    if e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                        return (self.ask.get("no") or self.shut)()
                elif e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    return self.back()
                elif e.key in (pygame.K_PAGEUP, pygame.K_PAGEDOWN):
                    self.turn(1 if e.key == pygame.K_PAGEDOWN else -1)
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.trade:
                self.trade["t"] = max(self.trade["t"], SWAP)
            elif e.type == pygame.MOUSEWHEEL and not self.ask and not self.trade and self.right.collidepoint(pygame.mouse.get_pos()):
                self.turn(-1 if e.y > 0 else 1)

    def update(self):
        if self.trade:
            self.trade["t"] += 1
            if self.trade["t"] >= SWAP:
                t, self.trade = self.trade, None
                self.refresh()
                self.say(t["lines"], left=None, right=t["new"])

    # ---------------------------------------------------------------- drawing
    def _text(self, to, text, font, x, y, color, w=None, mid=False):
        text = str(text)
        if w and font.size(text)[0] > w:
            while text and font.size(text + "...")[0] > w:
                text = text[:-1]
            text = text.rstrip() + "..."
        img = font.render(text, True, color)
        to.blit(img, (x - img.get_width() // 2 if mid else x, y))
        return img.get_width()

    def face(self, who, size):
        """Their head and shoulders in a round frame."""
        k = (who, size)
        if k not in self._faces:
            from src.states.overworld.common import _trainer_sprite
            img = _trainer_sprite(self.game, pss.sprite_of(self.game, who))
            box = img.get_bounding_rect()
            side = max(8, min(box.w, int(box.h * 0.56)))
            cut = img.subsurface(pygame.Rect(box.centerx - side // 2, box.y, side, min(side, box.h)).clip(img.get_rect()))
            out = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(out, (212, 232, 246), (size // 2, size // 2), size // 2)
            out.blit(pygame.transform.smoothscale(cut.copy(), (size - 8, int((size - 8) * cut.get_height() / cut.get_width()))), (4, 5))
            mask = pygame.Surface((size, size), pygame.SRCALPHA)
            pygame.draw.circle(mask, (255, 255, 255, 255), (size // 2, size // 2), size // 2)
            out.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            self._faces[k] = out
        return self._faces[k]

    def _panel(self, to, r, title, a, b, extra=None):
        f = self.game.assets.fonts
        pygame.draw.rect(to, (226, 240, 250), r, border_radius=10)
        strip = _across((r.w, 32), a, b)
        to.blit(strip, r.topleft)
        pygame.draw.rect(to, (18, 62, 120), r, 2, border_radius=3)
        self._text(to, title, f["label"], r.x + 12, r.y + 4, WHITE)
        if extra:
            self._text(to, extra, f["caption"], r.right - 12 - f["caption"].size(extra)[0], r.y + 7, WHITE)

    def _card(self, to, r, ring):
        pygame.draw.rect(to, (176, 200, 222), r.move(0, 2), border_radius=10)
        pygame.draw.rect(to, WHITE, r, border_radius=10)
        pygame.draw.rect(to, ring, r, 2, border_radius=10)

    def draw(self):
        screen, f, g = self.game.screen, self.game.assets.fonts, self.glass
        screen.blit(self.menu.backdrop, (0, 0))
        screen.blit(self.body, self.at)
        screen.blit(self.ground, g.topleft)
        self._header(screen, f, g)
        self._friends(screen, f)
        self._nearby(screen, f)
        self._feed(screen, f)
        t = self.tools
        self._panel(screen, t, "PSS UTILITIES", (58, 70, 160), (134, 92, 206))
        for b in self.buttons:
            b.draw(screen)
        if self.ask or self.trade:
            shade = pygame.Surface(g.size, pygame.SRCALPHA)
            shade.fill((10, 24, 52, 150))
            screen.blit(shade, g.topleft)
            self._box(screen, f) if self.ask else self._trade(screen, f)

    def _header(self, to, f, g):
        to.blit(_across((g.w, 44), (16, 38, 86), (30, 92, 160)), g.topleft)
        pygame.draw.line(to, (120, 226, 232), (g.x, g.y + 44), (g.right - 1, g.y + 44), 2)
        x = g.x + 14
        x += self._text(to, "PLAYER SEARCH SYSTEM", f["label"], x, g.y + 10, WHITE) + 12
        self._text(to, "// PSS v4.0   KALOS NETWORK", f["caption"], x, g.y + 13, (150, 226, 236))
        now = datetime.datetime.now()
        hour = "%d:%02d" % (now.hour, now.minute) if self.game.story_manager.story_flags.get("clock_24h") else \
            "%d:%02d %s" % (now.hour % 12 or 12, now.minute, "AM" if now.hour < 12 else "PM")
        pygame.draw.rect(to, WHITE, (g.right - 46, g.y + 15, 30, 15), 2, border_radius=3)   # (the battery)
        pygame.draw.rect(to, (110, 230, 130), (g.right - 43, g.y + 18, 20, 9))
        pygame.draw.rect(to, WHITE, (g.right - 16, g.y + 19, 3, 7))
        x = g.right - 58 - f["caption"].size(hour)[0]
        self._text(to, hour, f["caption"], x, g.y + 13, WHITE)
        for k in range(3):   # (the signal)
            pygame.draw.arc(to, WHITE, (x - 34 - k * 4, g.y + 16 - k * 4, 10 + k * 8, 10 + k * 8), 0.8, 2.35, 2)
        pygame.draw.circle(to, WHITE, (x - 29, g.y + 26), 2)

    def _friends(self, to, f):
        self._panel(to, self.left, "FRIENDS", (30, 96, 206), (30, 186, 190))
        if not self.friends:
            self._text(to, "You haven't met anyone yet.", f["caption"], self.left.centerx, self.left.centery, DIM, mid=True)
        call = pss.day(self.game).get("call")
        for i, who in enumerate(self.friends):
            r = self.friend_rect(i)
            word, col = STATUS[self.state_of[who]]
            if who == call and self.state_of[who] == "BATTLE":
                word = "CHALLENGES YOU!"
            self._card(to, r, (176, 214, 240))
            c = (r.x + 40, r.centery)
            to.blit(self.face(who, 60), (c[0] - 30, c[1] - 30))
            pygame.draw.circle(to, col, c, 32, 3)
            pygame.draw.circle(to, WHITE, (c[0] + 23, c[1] + 22), 8)
            pygame.draw.circle(to, col, (c[0] + 23, c[1] + 22), 6)
            room = r.w - 84 - (110 if self._offers(who) else 8)
            self._text(to, pss.name_of(self.game, who), f["label"], r.x + 82, r.y + 6, NAVY, w=room)
            y = r.y + 39
            pygame.draw.circle(to, TEAL, (r.x + 87, y - 1), 5)   # (a pin)
            pygame.draw.polygon(to, TEAL, [(r.x + 83, y + 1), (r.x + 91, y + 1), (r.x + 87, y + 8)])
            pygame.draw.circle(to, WHITE, (r.x + 87, y - 1), 2)
            self._text(to, pss.friend_place(self.game, who), f["caption"], r.x + 98, r.y + 29, DIM, w=room - 16)
            self._text(to, word, f["caption"], r.x + 82, r.y + 50, col, w=room)

    def _nearby(self, to, f):
        from src.ui.dialogue import wrap_text
        more = "%d / %d" % (self.page + 1, self.pages()) if self.pages() > 1 else None
        self._panel(to, self.right, "NEARBY TRAINERS", (24, 150, 176), (70, 190, 130), more)
        if not self.near:
            self._text(to, "Trainers you've beaten in Kalos turn up here.", f["caption"], self.right.centerx, self.right.centery, DIM, mid=True)
        for i, who in enumerate(self.shown()):
            r = self.near_rect(i)
            word, col = STATUS[self.state_of[who]]
            self._card(to, r, col if self._offers(who) else (190, 212, 230))
            to.blit(self.face(who, 62), (r.centerx - 31, r.y + 7))
            pygame.draw.circle(to, col, (r.centerx, r.y + 38), 33, 2)
            area, _i, info = pss.trainer(self.game, who)
            name = str(info["name"]).split(" (")[0]
            self._text(to, name.rsplit(" ", 1)[-1] if f["caption"].size(name)[0] > r.w - 8 else name, f["caption"], r.centerx, r.y + 73, NAVY,
                       w=r.w - 8, mid=True)
            rows = wrap_text(pss.place_name(self.game, area), f["caption"], r.w - 8)[:2]   # (a long place's name: two lines)
            for n, row in enumerate(rows):
                self._text(to, row, f["caption"], r.centerx, r.y + (94 if len(rows) == 1 else 88 + n * 16), DIM, w=r.w - 8, mid=True)
            if not self._offers(who):
                pill = pygame.Rect(r.x + 10, r.bottom - 32, r.w - 20, 24)
                pygame.draw.rect(to, tuple(c + (255 - c) * 4 // 5 for c in col), pill, border_radius=12)
                self._text(to, word, f["caption"], pill.centerx, pill.y + 2, col, w=pill.w - 6, mid=True)

    def _feed(self, to, f):
        r = self.news
        self._panel(to, r, "HOLO CASTER NEWS", (20, 120, 170), (40, 190, 200))
        light = pygame.Rect(r.x + 8, r.y + 38, 104, r.h - 46)
        pygame.draw.rect(to, (14, 44, 84), light, border_radius=8)
        for k in range(3):
            rad = 20 + k * 11 + (pygame.time.get_ticks() // 60) % 11
            pygame.draw.ellipse(to, (40, 130 + k * 30, 200), (light.centerx - rad, light.bottom - 20 - rad // 4, rad * 2, rad // 2), 2)
        img = self._holo()
        to.blit(img, img.get_rect(midbottom=(light.centerx, light.bottom - 16)))
        for i, (kind, line) in enumerate(self._news[:5]):
            y = r.y + 38 + i * 25
            pygame.draw.circle(to, NEWS[kind], (light.right + 16, y + 10), 6)
            self._text(to, line, f["caption"], light.right + 30, y, NAVY, w=r.right - light.right - 40)

    def _holo(self):
        """Professor Sycamore, in light (X's own person of the maps)."""
        if "holo" not in self._faces:
            self._faces["holo"] = hologram(self.game)
        return self._faces["holo"]

    def _box(self, to, f):
        from src.ui.dialogue import wrap_text
        r, a = self.box_rect(), self.ask
        self._box_back(to, r)
        y = r.y + 22
        left, right = a.get("left"), a.get("right")
        if left or right:
            mid = r.y + 92
            if left and right:
                to.blit(left, left.get_rect(center=(r.centerx - 150, mid)))
                to.blit(right, right.get_rect(center=(r.centerx + 150, mid)))
                for k, yy in ((1, mid - 12), (-1, mid + 12)):
                    pygame.draw.line(to, BLUE, (r.centerx - 34, yy), (r.centerx + 34, yy), 5)
                    pygame.draw.polygon(to, BLUE, [(r.centerx + k * 48, yy), (r.centerx + k * 30, yy - 10), (r.centerx + k * 30, yy + 10)])
            else:
                one = left or right
                to.blit(one, one.get_rect(center=(r.centerx, mid)))
            y = r.y + 170
        for line in a["lines"]:
            for row in wrap_text(line, f["label"], r.w - 60):
                self._text(to, row, f["label"], r.centerx, y, self.box_ink, mid=True)
                y += 26
        for b in self.box_buttons:
            b.draw(to)

    def _trade(self, to, f):
        """Yours into its ball and away, theirs along the same line and out."""
        t, g = self.trade, self.glass
        k, ball = t["t"], pygame.transform.smoothscale(self.game.assets.ball_imgs[0], (44, 44))
        a, b = (g.centerx - 260, g.centery), (g.centerx + 260, g.centery)
        pygame.draw.line(to, (120, 226, 232), a, b, 3)
        for n in range(8):
            x = a[0] + (n * 65 + k * 5) % 520
            pygame.draw.circle(to, WHITE, (x, g.centery), 3)

        def grown(img, s, at):
            if s > 0.04:
                im = pygame.transform.scale(img, (max(1, int(img.get_width() * s)), max(1, int(img.get_height() * s))))
                to.blit(im, im.get_rect(center=at))
        if k < 24:
            grown(t["old"], 1 - k / 24, a)
        if k < 66:
            go = max(0, min(1, (k - 24) / 42))
            lift = int(90 * go * (1 - go) * 4 * 0.5)
            if k >= 14:
                to.blit(ball, ball.get_rect(center=(a[0] + (b[0] - a[0]) * go, g.centery - lift)))
            to.blit(ball, ball.get_rect(center=(b[0] - (b[0] - a[0]) * go, g.centery + lift)))
        else:
            grown(t["new"], min(1, (k - 66) / 18), a)


def hologram(game):
    """Professor Sycamore in the Holo Caster's light: his own sheet from the maps, twice its size."""
    import os
    sheet = pygame.image.load(os.path.join(game.assets.assets_dir, "graphics", "dungeon", "characters", "kalos", "kx_sycamore.png")).convert_alpha()
    img = sheet.subsurface((0, 0, sheet.get_width() // 4, sheet.get_height() // 4))
    box = img.get_bounding_rect()
    img = pygame.transform.scale(img.subsurface(box), (2 * box.w, 2 * box.h))
    img.fill((90, 190, 255, 210), special_flags=pygame.BLEND_RGBA_MULT)
    img.fill((30, 60, 80, 0), special_flags=pygame.BLEND_RGBA_ADD)
    return img
