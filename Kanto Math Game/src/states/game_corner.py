"""The Game Corner's games and counters (Jordan, 11-01), drawn with Pokemon Essentials' Slot Machine
and Voltorb Flip pictures (from Pokemon Orre 2.1.1: dev/builders/import_game_corner.py), the
HeartGold/SoulSilver look. Each machine's 512 x 384 picture is scaled up (crisp) to the screen's height,
centred, with our buttons either side.

Coins: kept in story flag "game_corner_coins" (max 9,999). Bought at the counter (50 for $1,000),
won at the Slots and Voltorb Flip, spent at the Prize Counter.

- SlotsState: bet 1-3 coins (1-3 pay lines), START, then STOP each reel (tap its button, or 1 / 2 / 3,
  Space stops the next). The machine's own table pays: 7-7-7 300, mixed 7s 90, Pikachu or Psyduck
  15, Magnemite or Shellder 8, a cherry 2 (two: 4); 3 Replays: a free spin.
- VoltorbFlipState: the HeartGold/SoulSilver game. Each row and column shows its points and how many
  Voltorb hide in it; flip tiles (1, 2, 3 multiply your coins), find every 2 and 3 to clear the
  level; a Voltorb loses the round's coins. Memo marks; levels 1-8.
- PrizeCounterState: each Game Corner's prizes (Pokemon and items) for coins.
- BlackjackState: Blackjack for coins against Meowth (our own code; the classic card game).
- GymGamesState: the Gym games you've won (src/minigames), to play again for coins (Jordan, 11-06).
"""
import os
import random

import pygame

from src.states.base import GameState
from src.ui import theme
from src.ui.panels import CommandButton
from src.utils import Utils
from src.config import FPS

COINS_FLAG = "game_corner_coins"
MAX_COINS = 9999
COIN_PRICE = 20  # $1,000 for 50 coins, as in the games
COIN_PACKS = (50, 100, 500, 1000)  # the counter's choices (Jordan, 11-02)


def coins(story):
    return int(story.story_flags.get(COINS_FLAG, 0) or 0)


# (Platinum's Coin Case holds 50,000: Veilstone's best prizes cost 10,000-20,000; Sinnoh G5)
REGION_MAX_COINS = {"SINNOH": 50000}


def max_coins(story):
    """How many coins the Coin Case holds here."""
    try:
        region = str(story.get_current_region() or "").upper()
    except Exception:
        region = ""
    return REGION_MAX_COINS.get(region, MAX_COINS)


def add_coins(story, n):
    have, n = coins(story), int(n)
    if n > 0:   # (never past what the case holds here; a fuller case from Sinnoh keeps its coins elsewhere)
        n = max(0, min(n, max_coins(story) - have))
    story.story_flags[COINS_FLAG] = max(0, have + n)


def coin_cost(n):
    return n * COIN_PRICE


def buy_coins(story, n=50):
    """n coins for $20 each. Returns the line to show."""
    price = coin_cost(n)
    if story.money < price:
        return f"You need ${price:,} for {n:,} coins."
    if coins(story) + n > max_coins(story):
        return f"Your Coin Case can't hold {n:,} more coins! (It holds {max_coins(story):,}.)"
    story.money -= price
    add_coins(story, n)
    return f"You bought {n:,} coins for ${price:,}! You have {coins(story):,} coins."


class PriceButton(CommandButton):
    """A command button with a second line under its label (a price, what a game is)."""

    def __init__(self, rect, text, sub, font, small, callback, bg_color):
        super().__init__(rect, text, font, callback, bg_color=bg_color, autosize=False)
        self.sub, self.small = sub, small

    def draw(self, surface):
        if not self.visible:
            return
        hover = self.callback is not None and self.rect.collidepoint(pygame.mouse.get_pos())
        color = self.bg_color if self.callback is not None else (128, 132, 144)
        theme.command_button(surface, self.rect, self.text, self.font, color, hover=hover, small=self.small,
                             sub=self.sub)


_pics = {}


def pic(game, kind, name):
    """A Game Corner picture (assets/graphics/sprites/game_corner/<kind>/<name>), or None."""
    key = (kind, name)
    if key not in _pics:
        path = os.path.join(game.assets.assets_dir or "", "graphics", "sprites", "game_corner", kind, name)
        try:
            _pics[key] = pygame.image.load(path).convert_alpha()
        except (pygame.error, FileNotFoundError):
            _pics[key] = None
    return _pics[key]


def frames(img, count, vertical=False):
    if img is None:
        return []
    w, h = img.get_size()
    if vertical:
        return [img.subsurface((0, i * h // count, w, h // count)) for i in range(count)]
    return [img.subsurface((i * w // count, 0, w // count, h)) for i in range(count)]


class _Machine(GameState):
    """A machine screen: its 512 x 384 picture scaled to the screen height (crisp), centred; the
    Game Corner's background either side; EXIT and the coin count in the left margin."""
    W0, H0 = 512, 384

    def __init__(self, game, previous_state, background=None):
        super().__init__(game)
        self.previous_state = previous_state
        self.story = game.story_manager
        self.k = game.height / self.H0
        self.ox = (game.width - int(self.W0 * self.k)) // 2
        self.side = None
        if background is not None:
            self.side = pygame.transform.smoothscale(background, (game.width, game.height))
            shade = pygame.Surface(self.side.get_size(), pygame.SRCALPHA)
            shade.fill((10, 10, 20, 170))
            self.side.blit(shade, (0, 0))
        self.buttons = [CommandButton((16, 14, self.ox - 32, 60), "EXIT", game.assets.fonts["button"], self.leave,
                                      bg_color=theme.BACK, autosize=False)]

    def S(self, img):
        """A picture at the machine's scale (crisp)."""
        return pygame.transform.scale(img, (int(img.get_width() * self.k), int(img.get_height() * self.k)))

    def at(self, x, y):
        """A point of the 512 x 384 picture on the screen."""
        return self.ox + int(x * self.k), int(y * self.k)

    def leave(self):
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.transitioning = False
        self.game.ui_manager.elements.clear()
        for b in self.buttons:
            self.game.ui_manager.add_element(b)

    def draw_frame(self, screen):
        if self.side:
            screen.blit(self.side, (0, 0))
        else:
            screen.fill((24, 20, 36))

    def side_text(self, screen, text, cx, y, color=(255, 255, 255)):
        """A few words in a side margin, wrapped to fit it."""
        from src.ui.dialogue import wrap_text
        f = self.game.assets.fonts["caption"]
        for i, row in enumerate(wrap_text(text, f, self.ox - 24)):
            theme.shadow_text(screen, row, f, cx, y + i * (f.get_linesize() + 2), color=color, shadow=(20, 20, 30),
                              align="center")

    def draw_coins(self, screen, extra=None):
        f = self.game.assets.fonts
        box = pygame.Rect(16, 96, self.ox - 32, 110)
        theme.draw_textbox(screen, box)
        theme.shadow_text(screen, "COINS", f["label"], box.centerx, box.y + 22, align="center")
        theme.shadow_text(screen, f"{coins(self.story):,}", f["button"], box.centerx, box.y + 70, align="center")
        if extra:
            self.side_text(screen, extra, box.centerx, box.bottom + 24)


# ------------------------------------------------------------------------------------------- slots
SYMBOLS = ("CHERRY", "MAGNEMITE", "SHELLDER", "PIKACHU", "PSYDUCK", "RED7", "BLUE7", "REPLAY")
# How many of each on a reel (21 stops): the 7s are rare.
STRIP = {"CHERRY": 4, "MAGNEMITE": 4, "SHELLDER": 4, "PIKACHU": 3, "PSYDUCK": 3, "RED7": 1, "BLUE7": 1, "REPLAY": 1}
SEVENS = {"RED7", "BLUE7"}
# (row of the left, middle, right reel) for each pay line, by how many coins are bet
LINES = {1: [(1, 1, 1)], 2: [(1, 1, 1), (0, 0, 0), (2, 2, 2)], 3: [(1, 1, 1), (0, 0, 0), (2, 2, 2), (0, 1, 2), (2, 1, 0)]}


def line_pay(a, b, c):
    """Coins one pay line wins (the machine's table), or "REPLAY"."""
    if a == b == c:
        if a in SEVENS:
            return 300
        return {"PIKACHU": 15, "PSYDUCK": 15, "MAGNEMITE": 8, "SHELLDER": 8, "CHERRY": 4, "REPLAY": "REPLAY"}[a]
    if {a, b, c} <= SEVENS:
        return 90
    if a == b == "CHERRY":
        return 4
    if a == "CHERRY":
        return 2
    return 0


class SlotsState(_Machine):
    REEL_X = (64, 144, 224)
    REEL_Y = 112
    SYM_H = 48

    def __init__(self, game, previous_state, background=None, rng=None):
        super().__init__(game, previous_state, background)
        self.rng = rng or random.Random()
        self.bg = self.S(pic(game, "slots", "bg.png"))
        sheet = pic(game, "slots", "images.png")
        self.sym = {s: self.S(f) for s, f in zip(SYMBOLS, frames(sheet, 8))}
        self.button = self.S(pic(game, "slots", "button.png"))
        self.led = {k: [self.S(f) for f in frames(pic(game, "slots", f"{k}.png"), n)]
                    for k, n in (("insert", 2), ("press", 2), ("stop", 4), ("win", 4), ("lose", 2))}
        self.bonus = [self.S(f) for f in frames(pic(game, "slots", "bonus.png"), 2)]
        self.digits = [self.S(f) for f in frames(pic(game, "slots", "numbers.png"), 10)]
        self.line_pics = {k: self.S(pic(game, "slots", f"{k}.png")) for k in ("line1", "line2", "line3a", "line3b")}
        self.strips = []
        for _ in range(3):
            strip = [s for s, n in STRIP.items() for _ in range(n)]
            self.rng.shuffle(strip)
            self.strips.append(strip)
        self.pos = [float(self.rng.randrange(21)) for _ in range(3)]
        self.spinning = [False, False, False]
        self.bet = 0
        self.payout = 0
        self.paying = 0
        self.led_kind = "insert"
        self.led_time = 0
        self.spin_time = 0
        self.free = False
        self.won_lines = []
        f = game.assets.fonts
        x, w = game.width - self.ox + 16, self.ox - 32
        self.btn_bet = [CommandButton((x, 96 + i * 76, w, 64), f"BET {i + 1}", f["button"], (lambda n=i + 1: self.place_bet(n)),
                                      bg_color=theme.BAG, autosize=False) for i in range(3)]
        self.btn_start = CommandButton((x, 340, w, 90), "START", f["button"], self.spin, bg_color=theme.POKEMON,
                                       autosize=False)
        self.buttons += self.btn_bet + [self.btn_start]

    # ---- play
    def place_bet(self, n):
        if any(self.spinning) or self.paying:
            return
        if self.free:
            return
        if coins(self.story) + self.bet < n:
            self.led_kind = "insert"
            return
        add_coins(self.story, self.bet - n)  # change the bet: the old one comes back first
        self.bet = n
        self.led_kind = "press"

    def spin(self):
        if any(self.spinning) or self.paying:
            return
        if not self.bet and not self.free:
            if coins(self.story) < 1:
                return
            self.place_bet(min(3, coins(self.story)))
        self.spinning = [True, True, True]
        self.spin_time = 0
        self.won_lines = []
        self.payout = 0
        self.led_kind = "stop"

    def stop_reel(self, i):
        if 0 <= i < 3 and self.spinning[i]:
            self.spinning[i] = False
            self.pos[i] = float(int(self.pos[i]) % 21)  # click into place on a symbol
            if not any(self.spinning):
                self._settle()

    def _row(self, reel, row):
        return self.strips[reel][(int(self.pos[reel]) + row) % 21]

    def _settle(self):
        bet = self.bet
        self.free = False
        total = 0
        for idx, (ra, rb, rc) in enumerate(LINES.get(bet, [])):
            pay = line_pay(self._row(0, ra), self._row(1, rb), self._row(2, rc))
            if pay == "REPLAY":
                self.free = True
                self.won_lines.append(idx)
            elif pay:
                total += pay
                self.won_lines.append(idx)
        self.payout = total
        self.paying = total
        if not self.free:
            self.bet = 0
        self.led_kind = "win" if total or self.free else "lose"
        self.led_time = 0

    # ---- frame
    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    n = e.key - pygame.K_1
                    if any(self.spinning):
                        self.stop_reel(n)
                    else:
                        self.place_bet(n + 1)
                elif e.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if any(self.spinning):
                        self.stop_reel(self.spinning.index(True))
                    else:
                        self.spin()
                elif e.key == pygame.K_ESCAPE:
                    self.leave()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i in range(3):  # the round STOP buttons under the reels
                    cx, cy = self.at(self.REEL_X[i] + 32, 287)
                    if (e.pos[0] - cx) ** 2 + (e.pos[1] - cy) ** 2 < (30 * self.k) ** 2:
                        self.stop_reel(i)
                reels = pygame.Rect(*self.at(64, 112), int(224 * self.k), int(144 * self.k))
                if reels.collidepoint(e.pos) and any(self.spinning):
                    self.stop_reel(self.spinning.index(True))

    def update(self):
        self.led_time += 1
        if any(self.spinning):
            self.spin_time += 1
            for i in range(3):
                if self.spinning[i]:
                    self.pos[i] = (self.pos[i] + 0.55) % 21
            if self.spin_time > FPS * 6:  # nobody pressing: they stop by themselves
                self.stop_reel(self.spinning.index(True))
        elif self.paying:  # count the win into the Coin Case
            step = max(1, self.paying // 20)
            n = min(step, self.paying)
            add_coins(self.story, n)
            self.paying -= n

    def draw(self):
        screen = self.game.screen
        self.draw_frame(screen)
        screen.blit(self.bg, (self.ox, 0))
        k = self.k
        for i in range(3):  # the reels: three symbols showing, scrolling down while they spin
            window = pygame.Rect(*self.at(self.REEL_X[i], self.REEL_Y), int(64 * k), int(144 * k))
            screen.set_clip(window)
            pygame.draw.rect(screen, (250, 250, 250), window)
            frac = self.pos[i] - int(self.pos[i])
            for row in range(-1, 4):
                sym = self.strips[i][(int(self.pos[i]) + row) % 21]
                y = window.y + int((row - frac) * self.SYM_H * k)
                screen.blit(self.sym[sym], (window.x, y))
            screen.set_clip(None)
        for idx in range(len(LINES.get(self.bet or (3 if self.free else 0), []))):  # the lit pay lines
            if idx in self.won_lines and (self.led_time // 6) % 2:
                continue
            name, xy = (("line1", (2, 169)), ("line2", (2, 121)), ("line2", (2, 215)), ("line3a", (2, 82)),
                        ("line3b", (2, 82)))[idx]
            screen.blit(self.line_pics[name], self.at(*xy))
        for i in range(3):
            if self.spinning[i]:
                screen.blit(self.button, self.at(self.REEL_X[i] + 4, 259))
        led = self.led.get(self.led_kind) or []
        if led:
            screen.blit(led[(self.led_time // 6) % len(led)], self.at(359, 96))
        if self.won_lines and self.payout >= 90:
            screen.blit(self.bonus[1 if self.payout >= 300 else 0], self.at(359, 96))
        self._digits(screen, coins(self.story), 362, 66)
        self._digits(screen, self.payout, 438, 66)
        f = self.game.assets.fonts
        hint = "Free spin!" if self.free else ("Bet, then START" if not any(self.spinning) else "STOP each reel!")
        self.side_text(screen, hint, self.game.width - self.ox // 2, 460)
        theme.shadow_text(screen, f"Bet: {self.bet}", f["label"], self.game.width - self.ox // 2, 74,
                          color=(255, 255, 255), shadow=(20, 20, 30), align="center")
        self.draw_coins(screen, "Keys: 1 2 3 bet or stop a reel, Space: start / stop")
        self.game.ui_manager.draw(screen)

    def _digits(self, screen, n, x, y):
        s = str(max(0, min(99999, int(n)))).rjust(5)
        for i, ch in enumerate(s):
            if ch != " " and self.digits:
                screen.blit(self.digits[int(ch)], self.at(x + i * 14, y))


# ---------------------------------------------------------------------------------- Voltorb Flip
# HeartGold/SoulSilver's boards: (2s, 3s, Voltorb) for each level, one picked at random.
LEVELS = {
    1: [(3, 1, 6), (0, 3, 6), (5, 0, 6), (2, 2, 6), (4, 1, 6)],
    2: [(1, 3, 7), (6, 0, 7), (3, 2, 7), (0, 4, 7), (5, 1, 7)],
    3: [(2, 3, 8), (7, 0, 8), (4, 2, 8), (1, 4, 8), (6, 1, 8)],
    4: [(3, 3, 8), (0, 5, 8), (8, 0, 10), (5, 2, 10), (2, 4, 10)],
    5: [(7, 1, 10), (4, 3, 10), (1, 5, 10), (9, 0, 10), (6, 2, 10)],
    6: [(3, 4, 10), (0, 6, 10), (8, 1, 10), (5, 3, 10), (2, 5, 10)],
    7: [(7, 2, 10), (4, 4, 10), (1, 6, 13), (9, 1, 13), (6, 3, 10)],
    8: [(0, 7, 10), (8, 2, 10), (5, 4, 10), (2, 6, 10), (7, 3, 10)],
}
LEVEL_FLAG = "voltorb_flip_level"


def deal(level, rng):
    """A 5 x 5 board: 0 is a Voltorb, else the tile's points."""
    twos, threes, bombs = rng.choice(LEVELS[level])
    tiles = [2] * twos + [3] * threes + [0] * bombs
    tiles += [1] * (25 - len(tiles))
    rng.shuffle(tiles)
    return [tiles[r * 5:(r + 1) * 5] for r in range(5)]


class VoltorbFlipState(_Machine):
    TILE = 64

    def __init__(self, game, previous_state, background=None, rng=None):
        super().__init__(game, previous_state, background)
        self.rng = rng or random.Random()
        self.board_img = self.S(pic(game, "voltorb", "board.png"))
        self.tiles = [self.S(f) for f in frames(pic(game, "voltorb", "tiles.png"), 15)]
        self.small = [self.S(f) for f in frames(pic(game, "voltorb", "numbers_small.png"), 10)]
        self.boom = [self.S(f) for f in frames(pic(game, "voltorb", "explosion.png"), 6)]
        self.cursor = [self.S(f) for f in frames(pic(game, "voltorb", "cursor.png"), 2)]
        self.level = max(1, min(8, int(self.story.story_flags.get(LEVEL_FLAG, 1) or 1)))
        f = game.assets.fonts
        x, w = game.width - self.ox + 16, self.ox - 32
        self.btn_memo = CommandButton((x, 96, w, 70), "MEMO", f["button"], self.toggle_memo, bg_color=theme.BAG,
                                      autosize=False)
        self.btn_quit = CommandButton((x, 186, w, 70), "QUIT", f["button"], self.quit_round, bg_color=theme.FIGHT,
                                      autosize=False)
        self.buttons += [self.btn_memo, self.btn_quit]
        self.memo_mode = False
        self.message = ""
        self.new_round()

    def new_round(self):
        self.board = deal(self.level, self.rng)
        self.shown = [[False] * 5 for _ in range(5)]
        self.memo = [[None] * 5 for _ in range(5)]
        self.round_coins = 0
        self.flipping = {}   # (c, r) -> frames of the flip so far
        self.exploding = None
        self.over = None     # "WIN" / "BOOM" while the round's result shows
        self.over_time = 0
        self.cur = [0, 0]
        self.flips = 0
        self.message = f"Level {self.level}. Flip the tiles!"

    def toggle_memo(self):
        self.memo_mode = not self.memo_mode
        self.btn_memo.text = "FLIP" if self.memo_mode else "MEMO"

    def quit_round(self):
        """Keep the coins found so far and leave the board (it's the next one when you come back)."""
        if self.over:
            return
        if self.round_coins:
            add_coins(self.story, self.round_coins)
        self.leave()

    def tile_rect(self, c, r):
        x, y = self.at(128 + c * self.TILE, r * self.TILE)
        return pygame.Rect(x, y, int(self.TILE * self.k), int(self.TILE * self.k))

    def _sums(self):
        rows = [(sum(v for v in self.board[r]), sum(1 for v in self.board[r] if v == 0)) for r in range(5)]
        cols = [(sum(self.board[r][c] for r in range(5)), sum(1 for r in range(5) if self.board[r][c] == 0))
                for c in range(5)]
        return rows, cols

    def flip(self, c, r):
        if self.over or self.shown[r][c] or (c, r) in self.flipping:
            return
        if self.memo_mode:  # memo: Voltorb, 1, 2, 3, then nothing
            order = [None, 0, 1, 2, 3]
            self.memo[r][c] = order[(order.index(self.memo[r][c]) + 1) % len(order)]
            return
        self.flipping[(c, r)] = 0

    def _revealed(self, c, r):
        self.shown[r][c] = True
        if self.over:  # a tile still turning when the round ended: it just shows
            return
        v = self.board[r][c]
        self.flips += 1
        if v == 0:
            self.exploding = (c, r, 0)
            self.over, self.over_time = "BOOM", 0
            lost = self.round_coins
            self.round_coins = 0
            drop = max(1, min(self.level, self.flips - 1))
            self.message = "Oh no! A Voltorb! " + (f"You lost {lost} coins. " if lost else "") + \
                (f"Down to level {drop}." if drop < self.level else "")
            self.level = drop
        else:
            self.round_coins = v if not self.round_coins else min(MAX_COINS, self.round_coins * v)
            left = sum(1 for rr in range(5) for cc in range(5) if self.board[rr][cc] > 1 and not self.shown[rr][cc])
            if not left:
                add_coins(self.story, self.round_coins)
                self.message = f"Level {self.level} cleared! You got {self.round_coins} coins!"
                self.level = min(8, self.level + 1)
                self.over, self.over_time = "WIN", 0
        self.story.story_flags[LEVEL_FLAG] = self.level

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if self.over and self.over_time > FPS:
                    self.new_round()
                    continue
                for r in range(5):
                    for c in range(5):
                        if self.tile_rect(c, r).collidepoint(e.pos):
                            self.cur = [c, r]
                            self.flip(c, r)
                memo_box = pygame.Rect(*self.at(8, 210), int(112 * self.k), int(100 * self.k))
                if memo_box.collidepoint(e.pos):
                    self.toggle_memo()
            elif e.type == pygame.KEYDOWN:
                if self.over and self.over_time > FPS and e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.new_round()
                    continue
                d = {pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0), pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1)}.get(e.key)
                if d:
                    self.cur = [(self.cur[0] + d[0]) % 5, (self.cur[1] + d[1]) % 5]
                elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.flip(*self.cur)
                elif e.key == pygame.K_m:
                    self.toggle_memo()
                elif e.key == pygame.K_ESCAPE:
                    self.quit_round()

    def update(self):
        for key in list(self.flipping):
            self.flipping[key] += 1
            if self.flipping[key] >= 8:
                del self.flipping[key]
                self._revealed(*key)
        if self.exploding:
            c, r, t = self.exploding
            self.exploding = (c, r, t + 1) if t < 6 * 3 else None
        if self.over:
            self.over_time += 1
            if self.over == "BOOM" and self.over_time == FPS:  # show the whole board
                self.shown = [[True] * 5 for _ in range(5)]

    def draw(self):
        screen = self.game.screen
        self.draw_frame(screen)
        screen.blit(self.board_img, (self.ox, 0))
        rows, cols = self._sums()
        for r in range(5):  # the hints: points (two digits) and Voltorb (one), on each row's and column's panel
            self._hint(screen, 448, r * 64, *rows[r])
        for c in range(5):
            self._hint(screen, 128 + c * 64, 320, *cols[c])
        for r in range(5):
            for c in range(5):
                rect = self.tile_rect(c, r)
                v = self.board[r][c]
                if (c, r) in self.flipping:  # the flip: face-down, edge-on, then the face
                    t = self.flipping[(c, r)]
                    frame = (14, 5, 6, 7 + v, 7 + v, v, v, v)[min(t, 7)]
                    screen.blit(self.tiles[frame], rect)
                elif self.shown[r][c]:
                    screen.blit(self.tiles[v], rect)
                else:
                    screen.blit(self.tiles[14], rect)
                    m = self.memo[r][c]
                    if m == 0:
                        screen.blit(self.tiles[4], rect)
                    elif m:
                        d = self.small[m]
                        screen.blit(d, d.get_rect(center=rect.center))
        if self.exploding:
            c, r, t = self.exploding
            img = self.boom[min(5, t // 3)]
            screen.blit(img, img.get_rect(center=self.tile_rect(c, r).center))
        if not self.over:
            cur = self.cursor[1 if self.memo_mode else 0]
            screen.blit(cur, self.tile_rect(*self.cur).topleft)
        f = self.game.assets.fonts
        box = pygame.Rect(*self.at(10, 10), int(108 * self.k), int(100 * self.k))
        theme.shadow_text(screen, f"Lv. {self.level}", f["label"], box.centerx, box.y + 20, align="center")
        theme.shadow_text(screen, "This round", f["caption"], box.centerx, box.y + 62, align="center")
        theme.shadow_text(screen, str(self.round_coins), f["button"], box.centerx, box.y + 110, align="center")
        if self.memo_mode:
            theme.shadow_text(screen, "MEMO ON: tap a tile to mark it", f["caption"], self.game.width // 2,
                              self.game.height - 20, color=(255, 230, 120), shadow=(20, 20, 30), align="center")
        if self.message:
            self.side_text(screen, self.message, self.game.width - self.ox // 2, 290)
        if self.over and self.over_time > FPS:
            theme.shadow_text(screen, "Tap for the next board", f["label"], self.game.width // 2,
                              self.game.height // 2, color=(255, 255, 255), shadow=(20, 20, 30), align="center")
        self.draw_coins(screen, "Keys: arrows move, Enter flips, M: memo")
        self.game.ui_manager.draw(screen)

    def _hint(self, screen, x, y, points, bombs):
        tens, ones = divmod(points, 10)
        for i, dgt in enumerate((tens, ones)):
            screen.blit(self.small[dgt], self.at(x + 30 + i * 16, y + 8))
        screen.blit(self.small[bombs], self.at(x + 46, y + 38))


# ------------------------------------------------------------------------- Veilstone's slots (Platinum)
# Platinum's Veilstone Game Corner (Sinnoh G5, 12-14): its Clefairy slot machines. The reel marks are the game's own
# (from Bulbapedia's Veilstone Game Corner page, saved in sources/sinnoh: assets/graphics/sprites/game_corner/pt_slots);
# the machine itself is drawn here. The rules as Platinum has them (that page; the Game Corner's people, C07R0101):
# - 3 coins a spin (1 in the bonus round), five lines; stop the reels from the left.
# - three in a line pay: 7 100, the Galactic mark 100, Moon Stone 15, Pikachu 10, Berries 2; three Replays: a free spin.
# - no win comes up unless a Ball rolls out on the lower screen; then the reels stick to its mark - Poke Ball: the
#   Galactic mark, Premier Ball: any mark, Great Ball: Replays, Ultra Ball: Pikachu, Safari Ball: Moon Stones (Replays
#   and Pikachu line up by themselves; the better marks need aiming).
# - now and then Clefairy pops out of the Ball (a Ditto in disguise, a Clefairy or a shiny one): line up the 7s and the
#   bonus round starts - 15 spins at 1 coin; Clefairy points at the order to stop the reels: follow it and three Replays
#   pay 15. After the 15, Clefairy stays for another round or goes back in (a Ditto seldom stays, a shiny one mostly does).
# - a red moon: a Replay then tires Clefairy (less likely to stay); a white moon: follow Clefairy and it stays.
# - ten bonus rounds in a row: the attendant gives TM64 (Explosion), once, after the streak ends.
# The odds are ours (Platinum's reel tables aren't in our sources).
PT_MARKS = ("SEVEN", "GALACTIC", "MOON_STONE", "PIKACHU", "BERRY", "REPLAY")
PT_STRIP = {"SEVEN": 2, "GALACTIC": 2, "MOON_STONE": 3, "PIKACHU": 4, "BERRY": 5, "REPLAY": 5}   # (21 stops a reel)
PT_PAY = {"SEVEN": 100, "GALACTIC": 100, "MOON_STONE": 15, "PIKACHU": 10, "BERRY": 2}
PT_BET, PT_BONUS_BET, PT_BONUS_SPINS, PT_BONUS_PAY = 3, 1, 15, 15
PT_LINES = LINES[3]
PT_BALLS = {"POKE_BALL": "GALACTIC", "PREMIER_BALL": None, "GREAT_BALL": "REPLAY", "ULTRA_BALL": "PIKACHU",
            "SAFARI_BALL": "MOON_STONE"}
PT_BALL_ODDS = (("GREAT_BALL", 40), ("ULTRA_BALL", 30), ("SAFARI_BALL", 14), ("PREMIER_BALL", 10), ("POKE_BALL", 6))
PT_BALL_CHANCE = 0.22      # (a Ball rolls out, a spin)
PT_CLEFAIRY_CHANCE = 0.15  # (Clefairy pops out of it)
PT_CLEFAIRY = (("DITTO", 30), ("CLEFAIRY", 50), ("SHINY", 20))
PT_STAY = {"DITTO": 0.25, "CLEFAIRY": 0.5, "SHINY": 0.8}
PT_RED_MOON, PT_WHITE_MOON = 0.10, 0.05
PT_EASY = {"REPLAY", "PIKACHU"}   # (they always stick, as does the bonus round's Replay; the rest from up to 3 stops away,
PT_AVOID = 4                      #  4 with Clefairy out: aim. A reel slides up to 4 stops off a win nobody earned)
PT_STREAK_FLAG, PT_TM_FLAG, PT_TM = "veilstone_bonus_streak10", "got_veilstone_tm64", "TM281"   # (TM281: Explosion)


def _pick(rng, table):
    r = rng.uniform(0, sum(w for _, w in table))
    for k, w in table:
        r -= w
        if r <= 0:
            return k
    return table[-1][0]


class PtReels:
    """Platinum's slot machine, its rules only (no drawing): spin(), stop(reel, at) each reel, then settle()."""

    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.strips = []
        for _ in range(3):   # (each mark spread round its reel, not bunched)
            s = sorted(((k + self.rng.uniform(0.1, 0.6)) / n, m) for m, n in PT_STRIP.items() for k in range(n))
            self.strips.append([m for _k, m in s])
        self.pos = [self.rng.randrange(21) for _ in range(3)]
        self.stopped = [True, True, True]
        self.mode = "normal"   # normal / chance (Clefairy's out: line up the 7s) / bonus
        self.ball = self.target = self.clefairy = self.order = self.moon = None
        self.stops = []        # the order the reels were stopped this spin
        self.tired = self.sure = False
        self.bonus_left = 0
        self.rounds = 0        # bonus rounds in a row
        self.free = False      # (three Replays: the next spin costs nothing)

    def mark(self, reel, row, at=None):
        return self.strips[reel][((self.pos[reel] if at is None else at) + row) % 21]

    def cost(self):
        return 0 if self.free else (PT_BONUS_BET if self.mode == "bonus" else PT_BET)

    def spin(self):
        """Start a spin: the lower screen's Ball, Clefairy, pointing order and moon, and the mark the reels stick to."""
        rng = self.rng
        self.free = False
        self.stopped = [False, False, False]
        self.stops, self.ball, self.target, self.moon, self.order = [], None, None, None, None
        if self.mode == "bonus":
            self.order = rng.sample(range(3), 3)
            self.target = "REPLAY"
            r = rng.random()
            self.moon = "RED" if r < PT_RED_MOON else "WHITE" if r < PT_RED_MOON + PT_WHITE_MOON else None
        elif self.mode == "chance":
            self.target = "SEVEN"
        elif rng.random() < PT_BALL_CHANCE:
            self.ball = _pick(rng, PT_BALL_ODDS)
            self.target = PT_BALLS[self.ball] or rng.choice([m for m in PT_MARKS if m != "REPLAY"])
            if rng.random() < PT_CLEFAIRY_CHANCE:
                self.mode, self.clefairy, self.target = "chance", _pick(rng, PT_CLEFAIRY), "SEVEN"
                return ["clefairy"]
        return []

    def _slip(self):
        if self.mode == "bonus" or self.target in PT_EASY:
            return 20
        return 4 if self.mode == "chance" else 3

    def _alive(self, at):
        """The lines still open for the target with the stopped reels at `at` {reel: stop}."""
        return [ln for ln in PT_LINES if all(self.mark(j, ln[j], p) == self.target for j, p in at.items())]

    def _pays(self, at):
        return [ln for ln in PT_LINES if self.mark(0, ln[0], at[0]) == self.mark(1, ln[1], at[1]) == self.mark(2, ln[2], at[2])]

    def following(self):
        return self.order is None or self.stops == self.order[:len(self.stops)]

    def stop(self, reel, at):
        """Stop a reel pressed at stop `at`: it slides on a few stops to put the target on an open line, else (the last
        reel) away from any win nobody earned. Returns where it stopped."""
        if self.stopped[reel]:
            return self.pos[reel]
        self.stops.append(reel)
        done = {j: self.pos[j] for j in range(3) if self.stopped[j]}
        cands = [(int(at) + k) % 21 for k in range(self._slip() + 1)]
        pick = None
        if self.target and self.following():   # (the nearest stop that keeps the most lines open)
            best = max(len(self._alive({**done, reel: c})) for c in cands)
            pick = next((c for c in cands if len(self._alive({**done, reel: c})) == best), None) if best else None
        if pick is None:
            pick = cands[0]
            if len(done) == 2:
                pick = next((c for c in ((int(at) + k) % 21 for k in range(PT_AVOID + 1)) if not self._pays({**done, reel: c})), cands[0])
        self.pos[reel] = pick
        self.stopped[reel] = True
        return pick

    def settle(self):
        """All three stopped: {"pay": coins, "replay": bool, "lines": [line index], "events": [...]}."""
        at = {j: self.pos[j] for j in range(3)}
        lines = self._pays(at)
        marks = [self.mark(0, ln[0]) for ln in lines]
        out = {"pay": 0, "replay": False, "lines": [PT_LINES.index(ln) for ln in lines], "events": []}
        if self.mode == "bonus":
            if "REPLAY" in marks and self.stops == self.order:
                out["pay"] = PT_BONUS_PAY
                self.tired = self.tired or self.moon == "RED"
                self.sure = self.sure or self.moon == "WHITE"
            else:
                out["lines"] = []
            self.bonus_left -= 1
            if self.bonus_left <= 0:
                self.rounds += 1
                stay = 1.0 if self.sure else PT_STAY.get(self.clefairy, 0.5) * (0.5 if self.tired else 1.0)
                self.tired = self.sure = False
                if self.rng.random() < stay:
                    self.bonus_left = PT_BONUS_SPINS
                    out["events"].append("again")
                else:
                    out["events"].append("over")
                    if self.rounds >= 10:
                        out["events"].append("streak")
                    self.mode, self.clefairy, self.rounds = "normal", None, 0
            return out
        for m in marks:
            if m == "REPLAY":
                out["replay"] = True
            else:
                out["pay"] += PT_PAY[m]
        self.free = out["replay"]
        if self.mode == "chance" and {"SEVEN", "GALACTIC"} & set(marks):
            self.mode, self.bonus_left = "bonus", PT_BONUS_SPINS
            out["events"].append("bonus")
        return out


PT_BALL_COLORS = {"POKE_BALL": ((222, 52, 52), (250, 250, 250)), "GREAT_BALL": ((48, 104, 216), (222, 52, 52)),
                  "ULTRA_BALL": ((40, 40, 48), (248, 208, 48)), "SAFARI_BALL": ((96, 150, 72), (214, 190, 120)),
                  "PREMIER_BALL": ((250, 250, 250), (222, 52, 52))}


class PlatinumSlotsState(_Machine):
    """Veilstone's Clefairy slots (Platinum): the reels on top, the lower screen (moon, Ball, Clefairy) under the STOP
    buttons. START (Space / Enter) puts in the coins and spins; 1 2 3 (or the round buttons) stop a reel, Space the next."""
    CELL_W, CELL_H = 150, 92

    def __init__(self, game, previous_state, background=None, rng=None):
        super().__init__(game, previous_state, background)
        self.reels = PtReels(rng)
        self.anim = [float(p) for p in self.reels.pos]
        self.spinning = [False, False, False]
        self.spin_time = 0
        self.led_time = 0
        self.paying = 0
        self.last = None        # the last spin's result
        self.message = "Put in 3 coins and START!"
        mw = int(self.W0 * self.k)
        self.cx = self.ox + mw // 2
        self.reel_rects = [pygame.Rect(self.cx - 3 * self.CELL_W // 2 - 12 + i * (self.CELL_W + 12), 36, self.CELL_W,
                                       3 * self.CELL_H) for i in range(3)]
        self.stop_at = [(r.centerx, self.reel_rects[0].bottom + 44) for r in self.reel_rects]
        top = self.stop_at[0][1] + 44
        self.lower = pygame.Rect(self.cx - mw // 2 + 40, top, mw - 80, game.height - top - 20)
        self.marks = {}
        for m in PT_MARKS:
            img = pic(game, "pt_slots", m.lower() + ".png")
            if img is not None:
                s = min((self.CELL_W - 24) / img.get_width(), (self.CELL_H - 14) / img.get_height())
                img = pygame.transform.scale(img, (int(img.get_width() * s), int(img.get_height() * s)))
            self.marks[m] = img
        self.clefs = {}
        f = game.assets.fonts
        x, w = game.width - self.ox + 16, self.ox - 32
        self.btn_start = CommandButton((x, 96, w, 90), "START", f["button"], self.spin, bg_color=theme.POKEMON,
                                       autosize=False)
        self.buttons += [self.btn_start]

    # ---- play
    def spin(self):
        if any(self.spinning) or self.paying:
            return
        cost = self.reels.cost()
        if coins(self.story) < cost:
            self.message = f"You need {cost} coins to play."
            return
        add_coins(self.story, -cost)
        self.reels.spin()
        self.spinning = [True, True, True]
        self.spin_time = 0
        self.last = None
        r = self.reels
        if r.mode == "bonus":
            self.message = f"Bonus round: {PT_BONUS_SPINS - r.bonus_left + 1} of {PT_BONUS_SPINS}. Stop the reels the way Clefairy points!"
        elif r.mode == "chance" and r.ball is not None:
            self.message = "Clefairy popped out! Line up the 7s for the bonus round!"
        elif r.mode == "chance":
            self.message = "Clefairy's waiting... line up the 7s!"
        elif r.ball:
            self.message = "A Ball rolled out! The reels will stick to its mark."
        else:
            self.message = "Stop the reels from the left!"

    def stop_reel(self, i):
        if not (0 <= i < 3 and self.spinning[i]):
            return
        self.spinning[i] = False
        self.anim[i] = float(self.reels.stop(i, int(self.anim[i]) % 21))
        if not any(self.spinning):
            self._settle()

    def next_reel(self):
        r = self.reels
        if r.order is not None:   # (the bonus round: the next one Clefairy points at, if it's still spinning)
            nxt = next((j for j in r.order if self.spinning[j]), None)
            if nxt is not None:
                return self.stop_reel(nxt)
        self.stop_reel(self.spinning.index(True))

    def _settle(self):
        out = self.reels.settle()
        self.last = out
        self.paying = out["pay"]
        self.led_time = 0
        ev = out["events"]
        if "bonus" in ev:
            self.message = f"The 7s! {out['pay']} coins - and the BONUS ROUND starts: {PT_BONUS_SPINS} spins at 1 coin!"
        elif "again" in ev:
            self.message = "Clefairy is staying! Another bonus round!"
        elif "over" in ev:
            self.message = "Clefairy went back into its Ball. The bonus is over."
            if "streak" in ev:
                self.story.story_flags[PT_STREAK_FLAG] = True
                self.message += " Ten bonus rounds in a row - see the attendant!"
        elif out["pay"]:
            self.message = f"You won {out['pay']} coins!"
        elif out["replay"]:
            self.message = "Replay! The next spin is free."
        elif self.reels.mode == "bonus":
            self.message = "Clefairy pointed another way... no coins that spin."
        else:
            self.message = "No luck. Try again!"

    def leave(self):
        """Off the machine; ten bonus rounds in a row since: the attendant's TM64 (Explosion), once (Platinum)."""
        story = self.story
        lines = None
        if story.story_flags.get(PT_STREAK_FLAG) and not story.story_flags.get(PT_TM_FLAG):
            story.story_flags[PT_TM_FLAG] = True
            story.add_item(PT_TM, 1)
            from src.pokemon import tms
            lines = ["Attendant: Ten bonus rounds in a row! What a burst of luck!",
                     "Attendant: Please take this as a souvenir!", f"You received {tms.label(self.game, PT_TM)}!"]
        super().leave()
        if lines and hasattr(self.previous_state, "show_message"):
            self.previous_state.show_message(lines)

    # ---- frame
    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    self.stop_reel(e.key - pygame.K_1)
                elif e.key in (pygame.K_SPACE, pygame.K_RETURN):
                    if any(self.spinning):
                        self.next_reel()
                    else:
                        self.spin()
                elif e.key == pygame.K_ESCAPE and not any(self.spinning):
                    self.leave()
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i, (x, y) in enumerate(self.stop_at):
                    if (e.pos[0] - x) ** 2 + (e.pos[1] - y) ** 2 < 36 ** 2:
                        self.stop_reel(i)

    def update(self):
        self.led_time += 1
        if any(self.spinning):
            self.spin_time += 1
            for i in range(3):
                if self.spinning[i]:
                    self.anim[i] = (self.anim[i] + 0.5) % 21
            if self.spin_time > FPS * 6:   # (nobody pressing: they stop by themselves)
                self.next_reel()
        elif self.paying:
            n = min(max(1, self.paying // 20), self.paying)
            add_coins(self.story, n)
            self.paying -= n

    def _clefairy(self, kind, size):
        key = (kind, size)
        if key not in self.clefs:
            base = os.path.join(self.game.assets.assets_dir or "", "graphics", "sprites", "pokemon")
            path = os.path.join(base, "shiny", "35.png") if kind == "SHINY" else os.path.join(base, "35.png")
            try:
                img = pygame.image.load(path).convert_alpha()
                img = img.subsurface(img.get_bounding_rect()) if img.get_bounding_rect().w else img
                s = size / max(img.get_size())
                img = pygame.transform.scale(img, (int(img.get_width() * s), int(img.get_height() * s)))
                if kind == "DITTO":   # (a Ditto in Clefairy's shape: Ditto's purple)
                    img = img.copy()
                    img.fill((200, 150, 240, 255), special_flags=pygame.BLEND_RGBA_MULT)
            except (pygame.error, FileNotFoundError):
                img = None
            self.clefs[key] = img
        return self.clefs[key]

    def _ball(self, screen, kind, center, r):
        top, bottom = PT_BALL_COLORS.get(kind, PT_BALL_COLORS["POKE_BALL"])
        pygame.draw.circle(screen, bottom, center, r)
        pygame.draw.circle(screen, top, center, r, draw_top_right=True, draw_top_left=True)
        pygame.draw.line(screen, (24, 24, 30), (center[0] - r, center[1]), (center[0] + r, center[1]), 4)
        pygame.draw.circle(screen, (24, 24, 30), center, r, 4)
        pygame.draw.circle(screen, (250, 250, 250), center, r // 3)
        pygame.draw.circle(screen, (24, 24, 30), center, r // 3, 3)

    def draw(self):
        screen = self.game.screen
        f = self.game.assets.fonts
        self.draw_frame(screen)
        r = self.reels
        body = pygame.Rect(self.ox + 8, 8, int(self.W0 * self.k) - 16, self.game.height - 16)
        pygame.draw.rect(screen, (92, 58, 150), body, border_radius=26)
        pygame.draw.rect(screen, (236, 196, 72), body, 6, border_radius=26)
        frame = self.reel_rects[0].union(self.reel_rects[2]).inflate(28, 28)
        pygame.draw.rect(screen, (40, 28, 72), frame, border_radius=16)
        for i, rect in enumerate(self.reel_rects):   # (the reels: three marks showing, rolling down while they spin)
            screen.set_clip(rect)
            pygame.draw.rect(screen, (250, 248, 240), rect)
            frac = self.anim[i] - int(self.anim[i])
            for row in range(-1, 4):
                m = r.strips[i][(int(self.anim[i]) + row) % 21]
                y = rect.y + int((row - frac) * self.CELL_H)
                img = self.marks.get(m)
                if img is not None:
                    screen.blit(img, img.get_rect(center=(rect.centerx, y + self.CELL_H // 2)))
                else:
                    theme.shadow_text(screen, m.title(), f["label"], rect.centerx, y + self.CELL_H // 2 - 10, align="center")
            screen.set_clip(None)
            pygame.draw.rect(screen, (24, 16, 40), rect, 4, border_radius=6)
        if self.last and self.last["lines"] and (self.led_time // 8) % 2 == 0:   # (the winning lines, blinking)
            for idx in self.last["lines"]:
                ln = PT_LINES[idx]
                pts = [(self.reel_rects[j].centerx, self.reel_rects[j].y + ln[j] * self.CELL_H + self.CELL_H // 2) for j in range(3)]
                pts = [(self.reel_rects[0].x - 10, pts[0][1])] + pts + [(self.reel_rects[2].right + 10, pts[2][1])]
                pygame.draw.lines(screen, (248, 80, 60), False, pts, 5)
        for i, (x, y) in enumerate(self.stop_at):   # (the round STOP buttons; Clefairy's order over them in the bonus round)
            lit = self.spinning[i]
            pygame.draw.circle(screen, (24, 16, 40), (x, y + 4), 34)
            pygame.draw.circle(screen, (230, 60, 60) if lit else (130, 70, 80), (x, y), 32)
            pygame.draw.circle(screen, (255, 255, 255), (x, y), 32, 3)
            theme.shadow_text(screen, "STOP", f["caption"], x, y - 9, align="center")
            if r.order is not None and self.spinning[i]:
                theme.shadow_text(screen, str(r.order.index(i) + 1), f["button"], x + 48, y - 18, color=(255, 230, 90),
                                  align="center")
        lo = self.lower   # (the lower screen: a night sky, the moon, the Ball and Clefairy)
        pygame.draw.rect(screen, (16, 22, 56), lo, border_radius=18)
        pygame.draw.rect(screen, (236, 196, 72), lo, 4, border_radius=18)
        moon = {"RED": (236, 72, 64), "WHITE": (255, 255, 255)}.get(r.moon, (250, 226, 120))
        mc = (lo.right - 70, lo.y + 62)
        if r.moon:
            pygame.draw.circle(screen, theme.shade(moon, 0.6), mc, 50)
        pygame.draw.circle(screen, moon, mc, 40)
        if r.clefairy:
            img = self._clefairy(r.clefairy, min(150, lo.h - 40))
            if img is not None:
                bob = int(4 * ((self.led_time // 10) % 2))
                screen.blit(img, img.get_rect(midbottom=(lo.centerx, lo.bottom - 14 - bob)))
            if r.order is not None and any(self.spinning):   # (Clefairy points at the reel to stop next)
                nxt = next((j for j in r.order if self.spinning[j]), None)
                if nxt is not None:
                    tx = self.stop_at[nxt][0]
                    pygame.draw.polygon(screen, (255, 230, 90), [(tx, lo.y + 8), (tx - 16, lo.y + 34), (tx + 16, lo.y + 34)])
        elif r.ball:
            self._ball(screen, r.ball, (lo.centerx, lo.bottom - 50), 32)
        if r.mode == "bonus":
            theme.shadow_text(screen, f"BONUS  {PT_BONUS_SPINS - r.bonus_left + (1 if any(self.spinning) else 0)}/{PT_BONUS_SPINS}",
                              f["label"], lo.x + 24, lo.y + 18)
        elif r.mode == "chance":
            theme.shadow_text(screen, "LINE UP THE 7s!", f["label"], lo.x + 24, lo.y + 18, color=(255, 230, 90))
        self.btn_start.text = "START" if not r.free else "FREE SPIN"
        cost = r.cost()
        self.side_text(screen, f"{cost} coin{'s' if cost != 1 else ''} a spin" if cost else "Free spin!",
                       self.game.width - self.ox // 2, 204)
        self.side_text(screen, self.message, self.game.width - self.ox // 2, 270)
        self.draw_coins(screen, "Keys: Space start / stop, 1 2 3 stop a reel")
        if self.last and self.last["pay"]:
            theme.shadow_text(screen, f"+{self.last['pay']}", f["button"], self.ox // 2, 360, color=(255, 230, 90),
                              align="center")
        self.game.ui_manager.draw(screen)


# A Game Corner's walked-up machines and its SLOTS by town: Veilstone's are Platinum's Clefairy slots; elsewhere the
# HeartGold/SoulSilver look (Voltorb Flip at a machine, Essentials' slots on the counter menu).
# "module:function" - the town's own machines by the tile walked up to (Mauville: Emerald's slots and roulette, 12-14).
MACHINES = {"VEILSTONE_CITY": "PlatinumSlotsState", "MAUVILLE_CITY": "src.states.game_corner_emerald:machine"}


def _town_machine(game, previous_state, background, tile):
    spec = MACHINES.get(game.story_manager.current_area_key, "")
    if ":" not in spec:
        return None
    import importlib
    mod, fn = spec.split(":")
    return getattr(importlib.import_module(mod), fn)(game, previous_state, background, tile)


def machine_state(game, previous_state, background=None, tile=None):
    """The screen for a Game Corner machine walked up to in this town."""
    own = _town_machine(game, previous_state, background, tile)
    if own is not None:
        return own
    cls = globals().get(MACHINES.get(game.story_manager.current_area_key, ""), VoltorbFlipState)
    return cls(game, previous_state, background=background)


def slots_state(game, previous_state, background=None):
    """The counter menu's SLOTS in this town."""
    own = _town_machine(game, previous_state, background, None)
    if own is not None:
        return own
    cls = globals().get(MACHINES.get(game.story_manager.current_area_key, ""), SlotsState)
    return cls(game, previous_state, background=background)


# ------------------------------------------------------------------------------- the Prize Counter
# Each Game Corner's prizes (FireRed/LeafGreen's Celadon; HeartGold/SoulSilver's Goldenrod...):
# ("POKEMON", species id, coins) or ("ITEM", item key, coins).
PRIZES = {
    # FireRed's three windows (Jordan 12-13): its Pokemon plus LeafGreen's Pinsir, its five TMs, its held items
    "CELADON_CITY": [("POKEMON", 63, 180), ("POKEMON", 35, 500), ("POKEMON", 127, 2500), ("POKEMON", 147, 2800),
                     ("POKEMON", 123, 5500), ("POKEMON", 137, 9999),
                     ("ITEM", "TM135", 4000), ("ITEM", "TM265", 3500), ("ITEM", "TM126", 4000),   # Ice Beam, Iron Tail, Thunderbolt,
                     ("ITEM", "TM114", 4500), ("ITEM", "TM125", 4000),                           #  Shadow Ball, Flamethrower
                     ("ITEM", "SMOKE_BALL", 800), ("ITEM", "MIRACLE_SEED", 1000), ("ITEM", "CHARCOAL", 1000),
                     ("ITEM", "MYSTIC_WATER", 1000), ("ITEM", "YELLOW_FLUTE", 1600)],
    "GOLDENROD_CITY": [("POKEMON", 63, 200), ("POKEMON", 23, 700), ("POKEMON", 147, 2100),
                       ("POKEMON", 137, 6500), ("ITEM", "UPGRADE", 4000),   # (Jordan 11-16: Porygon and its Up-Grade, so Porygon2 is in Johto's first run)
                       ("ITEM", "EVERSTONE", 300), ("ITEM", "RARE_CANDY", 500), ("ITEM", "AMULET_COIN", 2000)],
    # Emerald's two prize windows (Bulbapedia): Double Team, Psychic, Flamethrower, Thunderbolt, Ice Beam (its three
    # starter dolls are decorations, left out with the Secret Bases)
    "MAUVILLE_CITY": [("ITEM", "TM275", 1500), ("ITEM", "TM120", 3500), ("ITEM", "TM125", 4000),
                      ("ITEM", "TM126", 4000), ("ITEM", "TM135", 4000)],
    "HOENN_BATTLE_FRONTIER": [("ITEM", "RARE_CANDY", 500), ("ITEM", "PP_UP", 800), ("ITEM", "NUGGET", 1000),   # (the Battle Tower's
                              ("ITEM", "KINGS_ROCK", 1500), ("ITEM", "LEFTOVERS", 4000)],  #  secret floor, 11-15)
    "TWO_ISLAND": [],   # FireRed's Joyful Game Corner has no prize counter: its games give Berries (src/world/joyful_games.py)
    # Platinum's Prize Exchange, the house right of the Game Corner (Bulbapedia's Veilstone Game Corner page): four
    # held items and fifteen TMs (Substitute, Endure, Swords Dance, Double Team, Rest, U-turn, Hidden Power, Return,
    # Frustration, Flamethrower, Thunderbolt, Ice Beam, Psychic, Gyro Ball, Giga Impact - by our TM numbers)
    "VEILSTONE_CITY": [("ITEM", "SILK_SCARF", 1000), ("ITEM", "WIDE_LENS", 1000), ("ITEM", "ZOOM_LENS", 1000),
                       ("ITEM", "METRONOME", 1000), ("ITEM", "TM103", 2000), ("ITEM", "TM047", 2000),
                       ("ITEM", "TM088", 4000), ("ITEM", "TM275", 4000), ("ITEM", "TM085", 6000), ("ITEM", "TM060", 6000),
                       ("ITEM", "TM272", 6000), ("ITEM", "TM274", 8000), ("ITEM", "TM273", 8000),
                       ("ITEM", "TM125", 10000), ("ITEM", "TM126", 10000), ("ITEM", "TM135", 10000),
                       ("ITEM", "TM120", 10000), ("ITEM", "TM180", 15000), ("ITEM", "TM152", 20000)],
}
DEFAULT_PRIZES = PRIZES["CELADON_CITY"]


def prizes_here(story):
    return PRIZES.get(story.current_area_key, DEFAULT_PRIZES)


class PrizeCounterState(GameState):
    def __init__(self, game, previous_state, background=None):
        super().__init__(game)
        self.previous_state = previous_state
        self.story = game.story_manager
        self.bg = background
        self.list = prizes_here(self.story)
        self.message = "What prize would you like?"
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.leave, bg_color=theme.BACK,
                                      autosize=False)
        self.cards = []
        self.compact = len(self.list) > 8   # (Celadon's three FireRed windows: 16 prizes on one screen, 12-13)
        cols, (w, h), gap = (6, (196, 156), 10) if self.compact else (4, (280, 200), 20)
        if len(self.list) > 18:   # (Veilstone's nineteen, Platinum: seven across)
            cols, (w, h), gap = 7, (166, 156), 8
        x0 = (game.width - (cols * w + (cols - 1) * gap)) // 2
        for i, prize in enumerate(self.list):
            r, c = divmod(i, cols)
            self.cards.append((pygame.Rect(x0 + c * (w + gap), 104 + r * (h + gap), w, h), prize))

    def leave(self):
        self.game.change_state(self.previous_state)

    def _name(self, prize):
        kind, what, _ = prize
        if kind == "POKEMON":
            from src.minigames.base import species_name
            return species_name(self.game, what)
        from src.pokemon import tms
        if tms.is_tm(what):   # (Celadon's TMs, FireRed 12-13)
            return tms.label(self.game, what)
        return str(what).replace("_", " ").title()

    def _image(self, prize):
        kind, what, _ = prize
        if kind == "POKEMON":
            from src.minigames.base import icon
            return icon(self.game, what, 110)
        from src.pokemon import tms
        if tms.is_tm(what):
            img = self.game.assets.get_item_image(what)
            if img is not None:
                return pygame.transform.smoothscale(img, (80, 80))
        from src.minigames.base import item
        return item(self.game, str(what).lower().replace("_", "-"), 80)

    def buy(self, prize):
        kind, what, cost = prize
        if coins(self.story) < cost:
            self.message = f"You need {cost:,} coins for {self._name(prize)}."
            return
        if kind != "POKEMON" and not self.story.has_room(what):
            self.message = f"Your Bag can't hold any more {self._name(prize)}."
            return
        add_coins(self.story, -cost)
        if kind == "POKEMON":
            from src.world import story_events
            story_events.gift_pokemon(self.game, what)
            self.message = f"You got {self._name(prize)}!"
        else:
            self.story.add_item(what, 1)
            self.message = f"You got a {self._name(prize)}!"

    def start(self):
        self.game.ui_manager.elements.clear()
        self.game.ui_manager.add_element(self.btn_back)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for rect, prize in self.cards:
                    if rect.collidepoint(e.pos):
                        self.buy(prize)

    def update(self):
        pass

    def draw(self):
        screen = self.game.screen
        theme.menu_background(screen, (196, 70, 140), "PRIZE COUNTER", self.game.assets.fonts["button"], title_x=176)
        f = self.game.assets.fonts
        Utils.draw_text_outline(screen, f"{coins(self.story):,} coins", f["button"], (255, 255, 255),
                                self.game.width - 24, theme.HEADER_H // 2 - 4, align="right")
        mouse = pygame.mouse.get_pos()
        for rect, prize in self.cards:
            theme.card(screen, rect, hover=rect.collidepoint(mouse), accent=(196, 70, 140))
            img = self._image(prize)
            ys = (56, 106, 132) if self.compact else (70, 140, 176)
            if self.compact and img.get_height() > 84:
                img = pygame.transform.smoothscale(img, (img.get_width() * 84 // img.get_height(), 84))
            screen.blit(img, img.get_rect(center=(rect.centerx, rect.y + ys[0])))
            theme.shadow_text(screen, self._name(prize), f["caption" if self.compact else "label"], rect.centerx,
                              rect.y + ys[1], align="center")
            theme.shadow_text(screen, f"{prize[2]:,} coins", f["caption"], rect.centerx, rect.y + ys[2],
                              color=(176, 60, 120), align="center")
        bar = pygame.Rect(16, self.game.height - 86, self.game.width - 32, 78)
        theme.draw_textbox(screen, bar)
        theme.shadow_text(screen, self.message, f["s_med"], bar.x + 32, bar.centery - f["s_med"].get_height() // 2)
        self.game.ui_manager.draw(screen)


# ------------------------------------------------------------------------------------------ Battle Points
class BPShopState(PrizeCounterState):
    """A battle facility's Exchange Service Corner: items and TMs for Battle Points (src/world/battle_points.py), a page
    of twelve at a time. shop: a key of battle_points.SHOPS (Jordan 11-22: Battle Points in every walkable region)."""
    PER_PAGE = 12

    def __init__(self, game, previous_state, shop=None, background=None, items=None, title=None):
        from src.world import battle_points as bpl
        GameState.__init__(self, game)
        self.previous_state = previous_state
        self.story = game.story_manager
        self.bg = background
        self.title = (title or bpl.SHOPS[shop][0]).upper()   # (items: [(key, BP)] of its own - a Battle Point tutor's TM)
        self.list = [("ITEM", key, cost) for key, cost in (items if items is not None else bpl.stock(game, shop))]
        self.page = 0
        self.message = "What would you like? Prizes are paid for in Battle Points (BP)."
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.leave, bg_color=theme.BACK, autosize=False)
        pages = max(1, (len(self.list) + self.PER_PAGE - 1) // self.PER_PAGE)
        self.btn_prev = CommandButton((16, game.height - 160, 150, 56), "< PREV", f["button"], lambda: self._turn(-1),
                                      bg_color=theme.BACK, autosize=False, visible=pages > 1)
        self.btn_next = CommandButton((game.width - 166, game.height - 160, 150, 56), "NEXT >", f["button"], lambda: self._turn(1),
                                      bg_color=theme.BACK, autosize=False, visible=pages > 1)
        self._lay_out()

    def _turn(self, d):
        pages = max(1, (len(self.list) + self.PER_PAGE - 1) // self.PER_PAGE)
        self.page = (self.page + d) % pages
        self._lay_out()

    def _lay_out(self):
        cols, w, h, gap = 4, 280, 140, 14
        x0 = (self.game.width - (cols * w + (cols - 1) * gap)) // 2
        here = self.list[self.page * self.PER_PAGE:(self.page + 1) * self.PER_PAGE]
        self.cards = [(pygame.Rect(x0 + (i % cols) * (w + gap), 100 + (i // cols) * (h + gap), w, h), prize)
                      for i, prize in enumerate(here)]

    def _name(self, prize):
        from src.pokemon import tms
        what = prize[1]
        return tms.label(self.game, what) if tms.is_tm(what) else str(what).replace("_", " ").title()

    def _image(self, prize):
        img = self.game.assets.get_item_image(prize[1])
        if img is None:
            return super()._image(prize)
        return pygame.transform.smoothscale(img, (64, 64))

    def buy(self, prize):
        from src.world import battle_points as bpl
        self.message = bpl.buy(self.game, prize[1], prize[2])

    def _wallet(self):
        from src.world import battle_points as bpl
        return f"{bpl.bp(self.story):,} BP"

    def _price(self, cost):
        return f"{cost} BP"

    def start(self):
        self.game.ui_manager.elements.clear()
        for b in (self.btn_back, self.btn_prev, self.btn_next):
            self.game.ui_manager.add_element(b)

    def draw(self):
        from src.world import battle_points as bpl
        screen = self.game.screen
        accent = (70, 130, 196)
        theme.menu_background(screen, accent, self.title, self.game.assets.fonts["button"], title_x=176)
        f = self.game.assets.fonts
        Utils.draw_text_outline(screen, self._wallet(), f["button"], (255, 255, 255),
                                self.game.width - 24, theme.HEADER_H // 2 - 4, align="right")
        mouse = pygame.mouse.get_pos()
        for rect, prize in self.cards:
            theme.card(screen, rect, hover=rect.collidepoint(mouse), accent=accent)
            img = self._image(prize)
            screen.blit(img, img.get_rect(center=(rect.centerx, rect.y + 44)))
            theme.shadow_text(screen, self._name(prize), f["caption"], rect.centerx, rect.y + 86, align="center")
            theme.shadow_text(screen, self._price(prize[2]), f["caption"], rect.centerx, rect.y + 112, color=(50, 100, 170), align="center")
        pages = max(1, (len(self.list) + self.PER_PAGE - 1) // self.PER_PAGE)
        if pages > 1:
            theme.shadow_text(screen, f"Page {self.page + 1} of {pages}", f["caption"], self.game.width // 2,
                              self.game.height - 132, align="center")
        bar = pygame.Rect(16, self.game.height - 86, self.game.width - 32, 78)
        theme.draw_textbox(screen, bar)
        theme.shadow_text(screen, self.message, f["s_med"], bar.x + 32, bar.centery - f["s_med"].get_height() // 2)
        self.game.ui_manager.draw(screen)


class CouponShopState(BPShopState):
    """Mt. Battle's prize corner: items and TMs for Poke Coupons (src/world/orre_coupons.py; Orre G5b, 12-13)."""

    def __init__(self, game, previous_state):
        from src.world import orre_coupons as oc
        super().__init__(game, previous_state, items=oc.stock(game), title="Mt. Battle Prize Corner")
        self.message = "What would you like? Prizes are paid for in Poke Coupons."

    def buy(self, prize):
        from src.world import orre_coupons as oc
        self.message = oc.buy(self.game, prize[1], prize[2])

    def _wallet(self):
        from src.world import orre_coupons as oc
        return f"{oc.coupons(self.story):,} COUPONS"

    def _price(self, cost):
        return f"{cost:,} coupons"


# ------------------------------------------------------------------------------------------ Scratch-Off
# HGSS / Platinum's Pokemon Scratch-Off Corner (Bulbapedia's Gen IV Battle Frontier, 11-22): 1 BP buys three cards; on each,
# scratch three of its nine squares, three of the same Pokemon win that Pokemon's prize (a Ditto stands in for any one);
# the prizes are a Nugget and three Berries - type-resist and stat-lowering ones (a new three each day, by the real date, as the
# DS's own clock). Leave before scratching a square and your 1 BP comes back; once you've started, unplayed cards are lost.
SCRATCH_MONS = (25, 175, 446, 54)   # (Pikachu, Togepi, Munchlax, Psyduck: the cards' four, each with its prize; easy to tell apart)
SCRATCH_DITTO = 132
SCRATCH_BERRIES = ("QUALOT_BERRY", "TAMATO_BERRY", "WACAN_BERRY", "CHOPLE_BERRY", "COBA_BERRY", "POMEG_BERRY", "HONDEW_BERRY",
                   "OCCA_BERRY", "RINDO_BERRY", "KEBIA_BERRY", "PAYAPA_BERRY", "KELPSY_BERRY", "GREPA_BERRY", "PASSHO_BERRY",
                   "YACHE_BERRY", "SHUCA_BERRY", "TANGA_BERRY", "CHARTI_BERRY", "COLBUR_BERRY", "KASIB_BERRY", "BABIRI_BERRY",
                   "HABAN_BERRY", "CHILAN_BERRY")


def scratch_prizes(day):
    """{Pokemon: (item, how many)} for a day: the Nugget, and three Berries (3 each)."""
    rng = random.Random(f"scratch:{day}")
    berries = rng.sample(SCRATCH_BERRIES, 3)
    mons = list(SCRATCH_MONS)
    rng.shuffle(mons)
    return {mons[0]: ("NUGGET", 1), mons[1]: (berries[0], 3), mons[2]: (berries[1], 3), mons[3]: (berries[2], 3)}


def scratch_card(rng):
    """Nine squares: the four Pokemon and a Ditto, the lucky one three times."""
    mons = list(SCRATCH_MONS)
    rng.shuffle(mons)
    squares = [mons[0]] * 3 + [mons[1]] * 2 + [mons[2]] * 2 + [mons[3], SCRATCH_DITTO]
    rng.shuffle(squares)
    return squares


def scratch_result(picked):
    """The Pokemon three scratched squares win with (a Ditto counts as any), or None."""
    real = [m for m in picked if m != SCRATCH_DITTO]
    if len(picked) == 3 and real and all(m == real[0] for m in real):
        return real[0]
    return None


class ScratchOffState(GameState):
    """Three cards for 1 BP: scratch three squares on each (a quick flip as each opens); three of a kind wins its prize."""
    SQ = 104

    def __init__(self, game, previous_state, rng=None):
        from src.world import battle_points as bpl
        import datetime
        super().__init__(game)
        self.previous_state = previous_state
        self.story = game.story_manager
        self.rng = rng or random.Random()
        self.prizes = scratch_prizes(datetime.date.today().isoformat())
        f = game.assets.fonts
        self.btn_back = CommandButton((16, 14, 140, 56), "BACK", f["button"], self.leave, bg_color=theme.BACK, autosize=False)
        self.btn_next = CommandButton((game.width - 236, game.height - 160, 220, 56), "NEXT CARD", f["button"], self.next_card,
                                      bg_color=theme.POKEMON, autosize=False, visible=False)
        self.cards_left, self.card, self.won = 0, None, []
        self._paid, self._scratched = False, False
        if bpl.bp(self.story) < 1:
            self.message = "A Scratch-Off costs 1 BP. Win some at the facilities!"
        else:
            bpl.add_bp(self.story, -1)
            self._paid = True
            self.cards_left = 3
            self.message = "Three cards for 1 BP! Scratch three squares on each."
            self.next_card()

    def next_card(self):
        if self.cards_left <= 0:
            return
        self.cards_left -= 1
        self.card = {"squares": scratch_card(self.rng), "open": {}, "done": False}
        self.btn_next.set_visibility(False)

    def _grid_rect(self, i):
        gx = (self.game.width - 3 * self.SQ - 2 * 12) // 2 - 120
        return pygame.Rect(gx + (i % 3) * (self.SQ + 12), 130 + (i // 3) * (self.SQ + 12), self.SQ, self.SQ)

    def scratch(self, i):
        c = self.card
        if not c or c["done"] or i in c["open"] or len(c["open"]) >= 3:
            return
        c["open"][i] = pygame.time.get_ticks()
        self._scratched = True
        if len(c["open"]) == 3:
            c["done"] = True
            win = scratch_result([c["squares"][j] for j in c["open"]])
            if win:
                item, n = self.prizes[win]
                self.story.add_item(item, n)
                self.won.append((item, n))
                _nm = item.replace('_', ' ').title()
                self.message = f"Three of a kind! You won {n} {(_nm[:-1] + 'ies') if n > 1 and _nm.endswith('y') else _nm + ('s' if n > 1 else '')}!"
            else:
                self.message = "No match this time..."
            if self.cards_left > 0:
                self.btn_next.set_visibility(True)
            else:
                self.message += " That was your last card. Thanks for playing!"

    def leave(self):
        if getattr(self, "_paid", False) and not getattr(self, "_scratched", False):   # (not one square scratched: the BP back)
            from src.world import battle_points as bpl
            bpl.add_bp(self.story, 1)
            self._paid = False
        self.game.change_state(self.previous_state)

    def start(self):
        self.game.ui_manager.elements.clear()
        for b_ in (self.btn_back, self.btn_next):
            self.game.ui_manager.add_element(b_)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.card:
                for i in range(9):
                    if self._grid_rect(i).collidepoint(e.pos):
                        self.scratch(i)

    def update(self):
        pass

    def draw(self):
        from src.minigames.base import icon
        from src.world import battle_points as bpl
        screen = self.game.screen
        accent = (200, 150, 60)
        theme.menu_background(screen, accent, "SCRATCH-OFF", self.game.assets.fonts["button"], title_x=176)
        f = self.game.assets.fonts
        Utils.draw_text_outline(screen, f"{bpl.bp(self.story):,} BP", f["button"], (255, 255, 255),
                                self.game.width - 24, theme.HEADER_H // 2 - 4, align="right")
        now = pygame.time.get_ticks()
        if self.card:
            for i in range(9):
                r = self._grid_rect(i)
                t0 = self.card["open"].get(i)
                k = 0.0 if t0 is None else min(1.0, (now - t0) / 220)   # (the flip: the silver layer narrows, the Pokemon widens)
                w = int(r.w * abs(1 - 2 * k)) or 1
                face = pygame.Rect(0, 0, w, r.h); face.center = r.center
                if k < 0.5:
                    pygame.draw.rect(screen, (190, 196, 206), face, border_radius=10)
                    pygame.draw.rect(screen, (120, 126, 140), face, 3, border_radius=10)
                else:
                    pygame.draw.rect(screen, (250, 244, 228), face, border_radius=10)
                    img = icon(self.game, self.card["squares"][i], 80)
                    img = pygame.transform.scale(img, (max(1, int(img.get_width() * w / r.w)), img.get_height()))
                    screen.blit(img, img.get_rect(center=r.center))
        px = self.game.width - 400   # the prizes: who wins what
        theme.shadow_text(screen, "PRIZES", f["label"], px, 120)
        for n_, (mon, (item, cnt)) in enumerate(self.prizes.items()):
            y = 160 + n_ * 76
            screen.blit(icon(self.game, mon, 64), (px, y))
            theme.shadow_text(screen, f"{item.replace('_', ' ').title()}{' x' + str(cnt) if cnt > 1 else ''}", f["caption"], px + 76, y + 22)
        screen.blit(icon(self.game, SCRATCH_DITTO, 48), (px, 160 + 4 * 76))
        theme.shadow_text(screen, "Ditto: counts as any one", f["caption"], px + 76, 160 + 4 * 76 + 14)
        theme.shadow_text(screen, f"Cards left after this one: {self.cards_left}" if self.card else "", f["caption"],
                          self.game.width // 2 - 120, self.game.height - 132, align="center")
        bar = pygame.Rect(16, self.game.height - 86, self.game.width - 32, 78)
        theme.draw_textbox(screen, bar)
        theme.shadow_text(screen, self.message, f["s_med"], bar.x + 32, bar.centery - f["s_med"].get_height() // 2)
        self.game.ui_manager.draw(screen)


# ------------------------------------------------------------------------------------------ Blackjack
RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
SUITS = ("spade", "heart", "diamond", "club")


def hand_total(cards):
    """The best total of a hand (an Ace counts 11 unless that goes over 21) and whether it's soft."""
    total = sum(10 if r in ("J", "Q", "K", "10") else 1 if r == "A" else int(r) for r, _ in cards)
    aces = sum(1 for r, _ in cards if r == "A")
    if aces and total + 10 <= 21:
        return total + 10, True
    return total, False


def blackjack(cards):
    return len(cards) == 2 and hand_total(cards)[0] == 21


def _suit(screen, suit, center, size, color):
    """A suit sign drawn from shapes (the pixel font has none)."""
    x, y = center
    s = size
    if suit == "diamond":
        pygame.draw.polygon(screen, color, [(x, y - s), (x + s * 0.7, y), (x, y + s), (x - s * 0.7, y)])
    elif suit == "heart":
        pygame.draw.circle(screen, color, (int(x - s * 0.45), int(y - s * 0.25)), int(s * 0.5))
        pygame.draw.circle(screen, color, (int(x + s * 0.45), int(y - s * 0.25)), int(s * 0.5))
        pygame.draw.polygon(screen, color, [(x - s * 0.92, y - s * 0.05), (x + s * 0.92, y - s * 0.05), (x, y + s)])
    elif suit == "spade":
        pygame.draw.circle(screen, color, (int(x - s * 0.45), int(y + s * 0.15)), int(s * 0.5))
        pygame.draw.circle(screen, color, (int(x + s * 0.45), int(y + s * 0.15)), int(s * 0.5))
        pygame.draw.polygon(screen, color, [(x - s * 0.92, y + s * 0.05), (x + s * 0.92, y + s * 0.05), (x, y - s)])
        pygame.draw.polygon(screen, color, [(x, y + s * 0.2), (x - s * 0.35, y + s), (x + s * 0.35, y + s)])
    else:  # club
        r = int(s * 0.42)
        for dx, dy in ((0, -0.45), (-0.5, 0.15), (0.5, 0.15)):
            pygame.draw.circle(screen, color, (int(x + dx * s), int(y + dy * s)), r)
        pygame.draw.polygon(screen, color, [(x, y), (x - s * 0.35, y + s), (x + s * 0.35, y + s)])


class BlackjackState(GameState):
    """Blackjack for coins: get closer to 21 than the dealer without going over. Blackjack (an Ace and
    a 10 or face card) pays 3 to 2; a win pays 1 to 1; a tie gives the bet back. The dealer draws to
    17. DOUBLE: double the bet for exactly one more card."""
    CARD = (120, 168)
    BETS = (1, 5, 10, 25)
    DEALER = 52  # Meowth (Pay Day!)

    def __init__(self, game, previous_state, background=None, rng=None):
        super().__init__(game)
        self.previous_state = previous_state
        self.story = game.story_manager
        self.rng = rng or random.Random()
        self.bg = None
        if background is not None:
            self.bg = pygame.transform.smoothscale(background, (game.width, game.height))
        self.shoe = []
        self.bet = 0
        self.doubled = False
        self.player, self.dealer = [], []
        self.phase = "BET"   # BET -> DEALING -> PLAY -> DEALER -> DONE
        self.hide = True     # the dealer's second card face down
        self.queue = []      # cards still to deal ("P" / "D"), a few frames apart
        self.wait = 0
        self.message = "Place a bet, then DEAL."
        f = game.assets.fonts
        y = game.height - 96
        self.btn_exit = CommandButton((16, 14, 140, 56), "EXIT", f["button"], self.leave, bg_color=theme.BACK,
                                      autosize=False)
        self.bet_buttons = [CommandButton((24 + i * 150, y, 136, 70), f"+{b}", f["button"],
                                          (lambda b=b: self.add_bet(b)), bg_color=theme.BAG, autosize=False)
                            for i, b in enumerate(self.BETS)]
        self.btn_clear = CommandButton((24 + 4 * 150, y, 150, 70), "CLEAR", f["button"], self.clear_bet,
                                       bg_color=theme.BACK, autosize=False)
        self.btn_deal = CommandButton((game.width - 240, y, 216, 70), "DEAL", f["button"], self.deal,
                                      bg_color=theme.POKEMON, autosize=False)
        self.btn_hit = CommandButton((game.width - 720, y, 216, 70), "HIT", f["button"], self.hit,
                                     bg_color=theme.POKEMON, autosize=False)
        self.btn_stand = CommandButton((game.width - 480, y, 216, 70), "STAND", f["button"], self.stand,
                                       bg_color=theme.FIGHT, autosize=False)
        self.btn_double = CommandButton((game.width - 240, y, 216, 70), "DOUBLE", f["button"], self.double,
                                        bg_color=theme.MEGA, autosize=False)

    # ---- the cards
    def _draw_card(self):
        if len(self.shoe) < 15:  # a fresh shuffled deck when it runs low
            self.shoe = [(r, s) for r in RANKS for s in SUITS]
            self.rng.shuffle(self.shoe)
        return self.shoe.pop()

    def add_bet(self, n):
        if self.phase not in ("BET", "DONE"):
            return
        if self.phase == "DONE":
            self._new_hand()
        n = min(n, coins(self.story))
        if n <= 0:
            self.message = "You're out of coins! Buy more at the counter."
            return
        add_coins(self.story, -n)
        self.bet += n
        self.message = f"Bet: {self.bet} coins. DEAL when you're ready."

    def clear_bet(self):
        if self.phase == "BET" and self.bet:
            add_coins(self.story, self.bet)
            self.bet = 0
            self.message = "Place a bet, then DEAL."

    def _new_hand(self):
        self.player, self.dealer = [], []
        self.bet = 0
        self.doubled = False
        self.phase = "BET"
        self.hide = True

    def deal(self):
        if self.phase == "DONE":
            self._new_hand()
        if self.phase != "BET":
            return
        if not self.bet:
            if not coins(self.story):
                self.message = "You're out of coins! Buy more at the counter."
                return
            self.add_bet(1)
        self.phase = "DEALING"
        self.queue = ["P", "D", "P", "D"]
        self.message = "Dealing..."

    def hit(self):
        if self.phase == "PLAY" and not self.queue:
            self.queue = ["P"]

    def stand(self):
        if self.phase == "PLAY" and not self.queue:
            self.phase = "DEALER"
            self.hide = False

    def double(self):
        if self.phase == "PLAY" and not self.queue and len(self.player) == 2 and coins(self.story) >= self.bet:
            add_coins(self.story, -self.bet)
            self.bet *= 2
            self.doubled = True
            self.queue = ["P"]

    def _after_player_card(self):
        total = hand_total(self.player)[0]
        if total > 21:
            self._finish("BUST")
        elif total == 21 or self.doubled:
            self.stand()

    def _finish(self, how):
        self.hide = False
        p, d = hand_total(self.player)[0], hand_total(self.dealer)[0]
        bet, pay = self.bet, 0
        if how == "BUST":
            self.message = f"Bust! {p} is over 21. You lose {bet} coins."
        elif blackjack(self.player) and not blackjack(self.dealer):
            pay = bet + bet * 3 // 2
            self.message = f"Blackjack! You win {pay - bet} coins!"
        elif blackjack(self.dealer) and not blackjack(self.player):
            self.message = f"The dealer has Blackjack. You lose {bet} coins."
        elif d > 21:
            pay = bet * 2
            self.message = f"The dealer busts with {d}! You win {bet} coins!"
        elif p > d:
            pay = bet * 2
            self.message = f"{p} beats {d}! You win {bet} coins!"
        elif p == d:
            pay = bet
            self.message = f"Both {p}: a tie. Your bet comes back."
        else:
            self.message = f"{d} beats {p}. You lose {bet} coins."
        add_coins(self.story, pay)
        self.bet = 0
        self.doubled = False
        self.phase = "DONE"

    # ---- frame
    def leave(self):
        if self.phase == "BET" and self.bet:
            self.clear_bet()
        if self.phase in ("BET", "DONE"):
            self.game.change_state(self.previous_state)

    def _buttons(self):
        if self.phase in ("BET", "DONE"):
            return [self.btn_exit, *self.bet_buttons, self.btn_clear, self.btn_deal]
        if self.phase == "PLAY":
            return [self.btn_exit, self.btn_hit, self.btn_stand, self.btn_double]
        return [self.btn_exit]

    def start(self):
        self.game.transitioning = False
        self._shown = None
        self._sync_buttons()

    def _sync_buttons(self):
        want = self._buttons()
        if getattr(self, "_shown", None) != want:
            self.game.ui_manager.elements.clear()
            for b in want:
                self.game.ui_manager.add_element(b)
            self._shown = want

    def handle_events(self, events):
        for e in events:
            if e.type != pygame.KEYDOWN:
                continue
            if e.key == pygame.K_h:
                self.hit()
            elif e.key == pygame.K_s:
                self.stand()
            elif e.key == pygame.K_d:
                self.double()
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.deal()
            elif e.key in (pygame.K_UP, pygame.K_EQUALS, pygame.K_PLUS):
                self.add_bet(1)
            elif e.key == pygame.K_ESCAPE:
                self.leave()

    def update(self):
        if self.wait:
            self.wait -= 1
        elif self.queue:
            who = self.queue.pop(0)
            (self.player if who == "P" else self.dealer).append(self._draw_card())
            self.wait = FPS // 3
            if not self.queue:
                if self.phase == "DEALING":
                    if blackjack(self.player) or blackjack(self.dealer):
                        self._finish("NATURAL")
                    else:
                        self.phase = "PLAY"
                        self.message = "HIT for another card, or STAND."
                elif self.phase == "PLAY":
                    self._after_player_card()
        elif self.phase == "DEALER":  # the dealer draws to 17
            if hand_total(self.dealer)[0] < 17:
                self.queue = ["D"]
            else:
                self._finish("STAND")
        self._sync_buttons()

    def _card(self, screen, card, x, y, face=True):
        r = pygame.Rect(x, y, *self.CARD)
        pygame.draw.rect(screen, (20, 30, 20), r.move(4, 6), border_radius=12)
        if not face:
            from src.minigames.board import _ball_back
            _ball_back(screen, r)
            return
        pygame.draw.rect(screen, (250, 250, 246), r, border_radius=12)
        pygame.draw.rect(screen, (60, 60, 70), r, 3, border_radius=12)
        rank, suit = card
        color = (210, 40, 40) if suit in ("heart", "diamond") else (30, 30, 40)
        f = self.game.assets.fonts
        theme.shadow_text(screen, rank, f["button"], r.x + 14, r.y + 8, color=color, shadow=(230, 230, 230))
        _suit(screen, suit, (r.x + 28, r.y + 62), 12, color)
        _suit(screen, suit, (r.centerx + 8, r.centery + 20), 30, color)

    def draw(self):
        screen = self.game.screen
        if self.bg:
            screen.blit(self.bg, (0, 0))
        else:
            screen.fill((24, 20, 36))
        table = pygame.Rect(40, 80, self.game.width - 80, self.game.height - 200)
        pygame.draw.rect(screen, (20, 70, 40), table.move(0, 8), border_radius=40)
        pygame.draw.rect(screen, (32, 120, 66), table, border_radius=40)
        pygame.draw.rect(screen, (196, 150, 60), table, 8, border_radius=40)
        f = self.game.assets.fonts
        from src.minigames.base import icon
        meowth = icon(self.game, self.DEALER, 110)
        screen.blit(meowth, (table.x + 40, table.y + 20))
        theme.shadow_text(screen, "Dealer", f["label"], table.x + 95, table.y + 140, color=(255, 255, 255),
                          shadow=(20, 50, 30), align="center")
        for i, rule in enumerate(("Blackjack pays 3 to 2", "Dealer draws to 17")):
            theme.shadow_text(screen, rule, f["caption"], table.x + 120, table.y + 178 + i * 30, color=(230, 210, 140),
                              shadow=(20, 50, 30), align="center")
        for hand, y, hide in ((self.dealer, table.y + 24, self.hide),
                              (self.player, table.bottom - self.CARD[1] - 24, False)):
            x0 = table.centerx - (len(hand) * 70 + 50) // 2
            for i, card in enumerate(hand):
                self._card(screen, card, x0 + i * 70, y, face=not (hide and i == 1))
        if self.dealer:
            shown = self.dealer[:1] if self.hide else self.dealer
            more = " + ?" if self.hide and len(self.dealer) > 1 else ""
            theme.shadow_text(screen, f"{hand_total(shown)[0]}{more}", f["big"], table.right - 140, table.y + 70,
                              color=(255, 255, 255), shadow=(20, 50, 30), align="center")
        if self.player:
            total, soft = hand_total(self.player)
            theme.shadow_text(screen, str(total), f["big"], table.right - 140, table.bottom - 110,
                              color=(255, 255, 255), shadow=(20, 50, 30), align="center")
            if soft and total < 21:
                theme.shadow_text(screen, "(an Ace as 11)", f["caption"], table.right - 140, table.bottom - 60,
                                  color=(230, 230, 200), shadow=(20, 50, 30), align="center")
        tw = f["dialog"].size(self.message)[0]
        box = pygame.Rect(0, 0, min(table.w - 40, tw + 70), 54)
        box.center = (table.centerx, table.y + 24 + self.CARD[1] + (table.h - 48 - 2 * self.CARD[1]) // 2)
        theme.draw_textbox(screen, box)
        theme.shadow_text(screen, self.message, f["dialog"], box.centerx, box.centery, align="center")
        Utils.draw_text_outline(screen, f"{coins(self.story):,} coins   Bet: {self.bet}", f["button"],
                                (255, 255, 255), self.game.width - 24, 40, align="right")
        self.game.ui_manager.draw(screen)


# ------------------------------------------------------------------------------------------ Gym games
GYM_GAME_COINS = 50  # a Gym game won again here


class GymGamesState(GameState):
    """GYM GAMES: each Gym challenge you've won, a button each (like the counter's games); win one
    again for coins. BACK: the counter."""

    def __init__(self, game, corner, message=None):
        super().__init__(game)
        from src import minigames
        self.corner = corner
        self.bg = getattr(corner, "bg", None)
        self.games = minigames.beaten(game)
        self.message = message or (f"Win a game again for {GYM_GAME_COINS} coins!" if self.games
                                   else "Win a Gym's challenge, and you can play it here!")
        f = game.assets.fonts
        prog = game.loader.area_data.get("STORY_PROGRESSION", {})
        cols = 3
        margin, gap, bh = 60, 20, 84
        bw = (game.width - 2 * margin - (cols - 1) * gap) // cols
        top = 190
        colors = (theme.FIGHT, theme.POKEMON, theme.MEGA, theme.RUN, theme.BAG)
        self.buttons = []
        for i, (key, area) in enumerate(self.games):
            cls = minigames.GAMES[key]
            r, c = divmod(i, cols)
            rect = (margin + c * (bw + gap), top + r * (bh + gap), bw, bh)
            where = (prog.get(area) or {}).get("route_name") or area.replace("_", " ").title()
            name = cls.title_for(game).upper()
            font = f["label"] if f["label"].size(name)[0] <= bw - 30 else f["small"]
            self.buttons.append(PriceButton(rect, name, f"{where} Gym", font, f["caption"],
                                            lambda k=key, a=area: self.play(k, a), colors[i % len(colors)]))
        self.btn_back = CommandButton((game.width // 2 - 110, game.height - 92, 220, 62), "BACK", f["button"],
                                      self.go_back, bg_color=theme.BACK, autosize=False)

    def start(self):
        for b in self.buttons + [self.btn_back]:
            if b not in self.game.ui_manager.elements:
                self.game.ui_manager.add_element(b)

    def go_back(self):
        self.game.change_state(self.corner)

    def play(self, key, area):
        """The game as its Gym has it (its Leader's team), as hard as your badges in the region now."""
        from src import minigames
        game, story = self.game, self.game.story_manager
        gym = (game.loader.area_data.get("STORY_PROGRESSION", {}).get(area) or {}).get("gym") or {}
        leader = dict(gym.get("leader") or {})
        lead = next((p for p in story.player_team if p), None)
        region = story.get_current_region()

        def done(won):
            line = None
            if won:
                add_coins(story, GYM_GAME_COINS)
                line = f"You won {GYM_GAME_COINS} coins! You have {coins(story):,} now."
            game.change_state(GymGamesState(game, self.corner, line))

        mg = minigames.GAMES[key](game, done, level=len(story.badges.get(region, [])), background=self.bg,
                                  leader=leader, team=leader.get("team"), partner=getattr(lead, "id", 25))
        mg.win_line = f"You did it! {GYM_GAME_COINS} coins are yours."
        game.change_state(mg)

    def handle_events(self, events):
        for e in events:
            if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                self.go_back()

    def update(self):
        pass

    def draw(self):
        screen, f = self.game.screen, self.game.assets.fonts
        if self.bg:
            screen.blit(pygame.transform.scale(self.bg, (self.game.width, self.game.height)), (0, 0))
        else:
            screen.fill(theme.MENU_BG)
        shade = pygame.Surface((self.game.width, self.game.height), pygame.SRCALPHA)
        shade.fill((10, 14, 30, 150))
        screen.blit(shade, (0, 0))
        head = pygame.Rect(40, 20, self.game.width - 80, 140)
        theme.draw_panel(screen, head)
        Utils.draw_text_outline(screen, "GYM GAMES", f["button"], (255, 255, 255), head.centerx, head.y + 44,
                                outline_color=theme.PANEL_BORDER, thickness=3)
        Utils.draw_text_outline(screen, self.message, f["label"], (214, 222, 246), head.centerx, head.y + 104,
                                outline_color=theme.PANEL_BORDER, thickness=2)
        self.game.ui_manager.draw(screen)
