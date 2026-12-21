"""The trading screen (12-15; the rules are src/world/trading.py's): the day's Wonder Trade, and the Version Trade where wild
Pokemon go by version. It opens off the MENU's TRADE in gold and leather, or from Hisui's notice board in wood and
paper. The boxes, the picking and the trade itself are the PSS's (src/states/kalos_pss.py)."""
import pygame

from src.states.base import GameState
from src.states.kalos_pss import BLUE, GREEN, PURPLE, RED, PssButton, PssState
from src.ui import rpg
from src.world import kalos_pss as pss
from src.world import trading

SIZE = (940, 560)
PLAIN = {"back": rpg.LEATHER, "card": rpg.LEATHER_DARK, "line": rpg.GOLD_DARK, "ink": rpg.INK, "dim": rpg.INK_DIM}   # (Royal: 12-21)
WOOD = {"back": (104, 70, 42), "card": (240, 226, 192), "line": (66, 42, 24), "ink": (58, 38, 24), "dim": (120, 92, 64)}


class TradeButton(PssButton):
    """The PSS's button in gold and leather."""
    def draw(self, to):
        if self.visible:
            rpg.plate(to, self.rect, self.text, self.font, self.bg_color, gem=self.rect.w > 200)


class TradeState(PssState):
    Button, box_ink = TradeButton, rpg.INK

    def _box_back(self, to, r):
        rpg.gilded_frame(to, r, self.accent, radius=14)

    def __init__(self, game, back, field):
        GameState.__init__(self, game)
        self.back_to, self.field = back, field   # (where BACK goes; the map itself)
        self.region = trading.region_of(game.story_manager)
        self.board = self.region == "HISUI"
        self.look = WOOD if self.board else PLAIN
        self.accent = rpg.region_color(self.region)
        self.backdrop = getattr(back, "backdrop", None) or game.screen.copy()
        self.glass = pygame.Rect((game.width - SIZE[0]) // 2, (game.height - SIZE[1]) // 2, *SIZE)
        self.ask = self.trade = None
        self.friends = ["here"]   # (the PSS waits for a friend; nobody does here)
        self.right = pygame.Rect(0, 0, 0, 0)
        self.buttons, self.box_buttons = [], []

    def start(self):
        self.refresh()

    # ---------------------------------------------------------------- what's on it
    def refresh(self):
        self.rec = trading.day(self.game, self.region)
        self.tally = trading.missing(self.game, self.region)
        g, f = self.glass, self.game.assets.fonts
        top, h = g.y + 78, g.h - 78 - 66
        w = (g.w - 36 - 16) // 2
        if self.tally is None:
            self.cards = [pygame.Rect(g.centerx - 250, top, 500, h)]
        else:
            self.cards = [pygame.Rect(g.x + 18, top, w, h), pygame.Rect(g.right - 18 - w, top, w, h)]
        c = self.cards[0]
        out = []
        if not self.rec["wonder"]:
            out.append(TradeButton((c.x + 40, c.bottom - 62, c.w - 80, 46), "PIN UP A NOTICE" if self.board else "SEND A POKEMON", f["label"], self.wonder, PURPLE))
        if self.tally is not None and self.rec["offer"]:
            c = self.cards[1]
            out.append(TradeButton((c.x + 40, c.bottom - 62, c.w - 80, 46), "MAKE THIS TRADE", f["label"], self.offer, BLUE))
        out.append(TradeButton((g.x + 18, g.bottom - 52, 130, 38), "BACK", f["label"], self.back, self.accent))
        out.append(TradeButton((g.right - 148, g.bottom - 52, 130, 38), "HELP", f["label"], self.help, self.accent))
        self.buttons = out
        self._pics = {k: self._pic(species=self.rec["offer"][k]) for k in ("want", "give")} if self.rec["offer"] else {}
        self._show()

    def turn(self, n):
        pass

    def back(self):
        if hasattr(self.back_to, "is_resuming"):   # (the map: you are where you were)
            self.back_to.is_resuming = True
        self.game.change_state(self.back_to)

    leave = back

    def help(self):
        name = trading.wonder_name(self.region).title()
        out = ["One %s a day. Strong Pokemon are rare, and Legendary ones rarest of all." % name]
        if self.tally is not None:
            out.append("Each day, somebody from the other version offers one that isn't wild in yours.")
        out.append("Eggs, Legendary Pokemon and your only partner stay with you.")
        self.say(out)

    # ---------------------------------------------------------------- trades
    def wonder(self):
        name = trading.wonder_name(self.region)
        if trading.waiting(self.game, self.region):
            return self.say(["Nobody's trading yet.", trading.waiting(self.game, self.region)])
        if not trading.wonder_ready(self.game, self.region):
            return self.say(["You've had today's. Come back tomorrow!"])
        have = pss.yours(self.game)
        if not have:
            return self.say(["You have no Pokemon to spare.", "Your only party Pokemon, Eggs and very rare Pokemon stay with you."])

        def sure(w, i, p):
            self.say([("Offer %s (Lv. %d) on the board?" if self.board else "Send off %s (Lv. %d)?") % (pss.mon_name(p), p.level),
                      "You'll get a surprise Pokemon. You can't undo it."],
                     yes=lambda: self._go(p, lambda: trading.wonder(self.game, w, i)), left=self._pic(p))
        self._pick(name + ": WHICH?", have, sure)

    def offer(self):
        o = self.rec["offer"]
        want, give = pss.species_name(self.game, o["want"]), pss.species_name(self.game, o["give"])
        have = pss.yours(self.game, o["want"])
        if not have:
            return self.say(["You don't have %s to spare." % want, "The offer stands until tomorrow."], left=self._pics["want"], right=self._pics["give"])

        def sure(w, i, p):
            self.say(["Trade your %s (Lv. %d) for %s?" % (pss.mon_name(p), p.level, give), "You can't undo a trade."],
                     yes=lambda: self._go(p, lambda: trading.take_offer(self.game, w, i)), left=self._pic(p), right=self._pics["give"])
        if len(have) == 1:
            return sure(*have[0])
        self._pick("TRADE WHICH %s?" % want.upper(), have, sure)

    # ---------------------------------------------------------------- drawing
    def draw(self):
        to, f, g, look = self.game.screen, self.game.assets.fonts, self.glass, self.look
        to.blit(self.backdrop, (0, 0))
        shade = pygame.Surface(to.get_size(), pygame.SRCALPHA)
        shade.fill((8, 12, 22, 150))
        to.blit(shade, (0, 0))
        rpg.gilded_frame(to, g.inflate(20, 20), self.accent, radius=14)
        if self.board:   # (its planks)
            to.blit(rpg.material(g.size, "wood", look["back"]), g)
        title, under = trading.NAMES[self.region]
        rpg.gold_text(to, title, f["button"], g.x + 22, g.y + 28, color=rpg.GOLD_LIGHT)
        self._text(to, under, f["caption"], g.x + 24, g.y + 46, (226, 206, 170) if self.board else look["dim"])
        if self.tally is not None:
            word = "Other version's caught: %d / %d" % self.tally
            self._text(to, word, f["caption"], g.right - 22 - f["caption"].size(word)[0], g.y + 46, look["dim"])
        self._wonder_card(to, f, self.cards[0])
        if self.tally is not None:
            self._version_card(to, f, self.cards[1])
        for b in self.buttons:
            b.draw(to)
        if self.ask or self.trade:
            shade = pygame.Surface(g.size, pygame.SRCALPHA)
            shade.fill((10, 24, 52, 170))
            to.blit(shade, g.topleft)
            self._box(to, f) if self.ask else self._trade(to, f)

    def _sheet(self, to, f, r, title, col):
        if self.board:
            pygame.draw.rect(to, (40, 24, 12), r.move(4, 6), border_radius=4)
            to.blit(rpg.material(r.size, "paper", self.look["card"]), r)
            pygame.draw.rect(to, (176, 150, 104), r, 2)
            for x in (r.x + 16, r.right - 16):
                pygame.draw.circle(to, (186, 52, 44), (x, r.y + 14), 6)
            self._text(to, title, f["label"], r.centerx, r.y + 10, self.look["ink"], mid=True)
        else:
            rpg.gilded_frame(to, r, col, fill=rpg.LEATHER_DARK, shadow=False)
            band = pygame.Rect(r.x + 18, r.y + 14, r.w - 36, 38)
            rpg.enamel(to, band, col)
            rpg.ink_text(to, title, f["label"], band.centerx, band.centery, align="center")

    def _rows(self, to, f, lines, r, y, color):
        from src.ui.dialogue import wrap_text
        for line in lines:
            for row in wrap_text(line, f["caption"], r.w - 48):
                self._text(to, row, f["caption"], r.centerx, y, color, mid=True)
                y += 22

    def _wonder_card(self, to, f, r):
        self._sheet(to, f, r, trading.wonder_name(self.region), PURPLE)
        ball = pygame.transform.scale(self.game.assets.ball_imgs[0], (84, 84))
        bob = int(6 * pygame.math.Vector2(0, 1).rotate(pygame.time.get_ticks() / 9).y)
        to.blit(ball, ball.get_rect(center=(r.centerx, r.y + 132 + bob)))
        done = self.rec["wonder"]
        if done:
            lines = ["%s came from %s." % (done[1], done[0]), "Come back tomorrow for another."]
        elif self.board:
            lines = ["Pin up a notice for one of your Pokemon. Somebody passing through will take it and leave one of theirs."]
        else:
            lines = ["Send one of your Pokemon to a stranger and get one of theirs. You won't know what it is until it's here!"]
        self._rows(to, f, lines, r, r.y + 206, self.look["ink"])

    def _version_card(self, to, f, r):
        self._sheet(to, f, r, "VERSION TRADE", BLUE)
        o = self.rec["offer"]
        if not o:
            done = self.rec["swapped"]
            lines = ["%s came from %s." % (done[1], done[0]), "Come back tomorrow for another offer."] if done else \
                ["No offers yet. They want Pokemon from places you've been: explore more of the region!"]
            return self._rows(to, f, lines, r, r.y + 150, self.look["ink"])
        y = r.y + 128
        for k, x, word in (("want", r.x + r.w // 4, "THEY WANT"), ("give", r.right - r.w // 4, "YOU GET")):
            to.blit(self._pics[k], self._pics[k].get_rect(center=(x, y)))
            self._text(to, word, f["caption"], x, r.y + 200, self.look["dim"], mid=True)
            self._text(to, pss.species_name(self.game, o[k]), f["label"], x, r.y + 220, self.look["ink"], w=r.w // 2 - 10, mid=True)
        pygame.draw.polygon(to, GREEN, [(r.centerx - 12, y - 14), (r.centerx + 14, y), (r.centerx - 12, y + 14)])
        own = len(pss.yours(self.game, o["want"]))
        self._rows(to, f, ["From %s, who plays Pokemon %s." % (o["who"], trading.SIDES[self.region][trading.my_side(self.game.story_manager, self.region)])],
                   r, r.y + 262, self.look["ink"])
        self._rows(to, f, ["You have %d to spare." % own if own else "You don't have one to spare yet."], r, r.y + 308, GREEN if own else RED)
