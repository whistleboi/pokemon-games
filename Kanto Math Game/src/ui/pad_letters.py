"""Letters to type with a controller (12-15): X on a screen with a name or search box opens them over it.
The stick moves, A types, B takes one back, L swaps big and small letters, Y is a space, + is done."""
import pygame

from src.ui import theme

ROWS = ("1234567890", "QWERTYUIOP", "ASDFGHJKL'", "ZXCVBNM.-:")
KEY_W, KEY_H, GAP = 66, 46, 6


class PadLetters:
    def __init__(self, pad):
        self.pad, self.state = pad, pad.state
        self.row, self.col, self.small = 1, 0, False

    def _char(self, r, c):
        ch = ROWS[r][c]
        return ch.lower() if self.small else ch

    def move(self, dx, dy):
        self.row = (self.row + dy) % len(ROWS)
        self.col = (self.col + dx) % len(ROWS[0])

    def button(self, name):
        """True: the press was for the letters."""
        pad = self.pad
        if self.state is not pad.state or pad._box() is None:
            pad.letters = None
            return False
        if name == "A":
            pad.type(self._char(self.row, self.col))
        elif name == "B":
            pad._key(pygame.K_BACKSPACE, direct=True)
        elif name == "Y":
            pad.type(" ")
        elif name == "L":
            self.small = not self.small
        elif name in ("+", "X"):
            pad.letters = None
        return True

    def rect(self):
        w = len(ROWS[0]) * (KEY_W + GAP) + 34
        h = len(ROWS) * (KEY_H + GAP) + 74
        r = pygame.Rect(0, 0, w, h)
        game, box = self.pad.game, self.pad._box()
        r.midbottom = (game.width // 2, game.height - 10)
        if box is not None and r.colliderect(box):   # (never over the box being typed in)
            r.midtop = (game.width // 2, 10)
            if r.colliderect(box):
                r.midleft = (10, game.height // 2) if box.centerx > game.width // 2 else (game.width - 10 - w, game.height // 2)
        return r

    def draw(self, screen):
        f = self.pad.game.assets.fonts
        panel = self.rect()
        theme.draw_panel(screen, panel, radius=12)
        for r, line in enumerate(ROWS):
            for c in range(len(line)):
                k = pygame.Rect(panel.x + 20 + c * (KEY_W + GAP), panel.y + 16 + r * (KEY_H + GAP), KEY_W, KEY_H)
                on = (r, c) == (self.row, self.col)
                pygame.draw.rect(screen, (255, 214, 64) if on else (58, 62, 82), k, border_radius=8)
                theme.shadow_text(screen, self._char(r, c), f["label"], k.centerx, k.centery, color=(20, 20, 28) if on else (255, 255, 255),
                                  shadow=(255, 236, 150) if on else (0, 0, 0), align="center")
        x, y = panel.x + 40, panel.bottom - 30
        for name, text in (("A", "Type"), ("B", "Delete"), ("Y", "Space"), ("L", "Big / small"), ("+", "Done")):
            self.pad.badge(screen, name, (x, y))
            theme.shadow_text(screen, text, f["caption"], x + 25, y - f["caption"].get_height() // 2, color=(255, 255, 255), shadow=(0, 0, 0))
            x += 66 + f["caption"].size(text)[0]
