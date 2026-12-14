"""Braille drawn as dots (Hoenn's Regi caves, 12-13: "Braille in dots", as Emerald and ORAS show it).

Text in the data writes braille as [[braille:WORDS]]; the text box turns it into Unicode braille cells (U+2800 block,
grade 1: one cell a letter) and draws each cell as its raised dots, since the game's fonts have no braille glyphs.
"""
import re

import pygame

# grade-1 letters: dots 1-6 as bits (dot n = bit n-1), the Unicode braille pattern's own numbering
_DOTS = {"A": "1", "B": "12", "C": "14", "D": "145", "E": "15", "F": "124", "G": "1245", "H": "125", "I": "24",
         "J": "245", "K": "13", "L": "123", "M": "134", "N": "1345", "O": "135", "P": "1234", "Q": "12345",
         "R": "1235", "S": "234", "T": "2345", "U": "136", "V": "1236", "W": "2456", "X": "1346", "Y": "13456",
         "Z": "1356", ".": "256", ",": "2", "!": "235", "?": "236", "'": "3", "-": "36"}
_TOKEN = re.compile(r"\[\[braille:([^\]]*)\]\]")


def cell(ch):
    """One character as its braille cell (a space stays a space)."""
    dots = _DOTS.get(ch.upper())
    if dots is None:
        return " "
    return chr(0x2800 + sum(1 << (int(d) - 1) for d in dots))


def to_braille(text):
    import unicodedata   # (Pokémon's é: its plain letter)
    plain = "".join(c for c in unicodedata.normalize("NFKD", str(text)) if not unicodedata.combining(c))
    return "".join(cell(c) for c in plain)


def expand(line):
    """A data line's [[braille:WORDS]] turned into braille cells."""
    if not isinstance(line, str):
        return line
    return _TOKEN.sub(lambda m: ("\n" if m.start() > 0 else "") + to_braille(m.group(1)), line)   # (the dots on rows of their own)


def is_cell(ch):
    return 0x2800 <= ord(ch) <= 0x28FF


def has(text):
    return any(is_cell(c) for c in str(text))


def cell_width(font):
    """A braille cell's width beside this font's letters (a cell is two dots wide, a little gap after)."""
    return max(9, int(font.get_height() * 0.7))


def width(font, text):
    """A row's drawn width: its letters in the font, its cells at cell_width."""
    cells = sum(1 for c in str(text) if is_cell(c))
    rest = "".join(c for c in str(text) if not is_cell(c))
    return (font.size(rest)[0] if rest else 0) + cells * cell_width(font)


# where each dot sits in a cell: (column, row) for dots 1-6
_PLACE = {1: (0, 0), 2: (0, 1), 3: (0, 2), 4: (1, 0), 5: (1, 1), 6: (1, 2)}


def draw_row(surface, text, font, x, y):
    """Draw a row that mixes ordinary letters and braille cells: letters in the font, each cell as its six dots (raised
    ones in the text colour, flat ones as faint pits) in the width the font gives the cell, so the box wraps it right."""
    from src.ui import theme
    colour, shadow = theme.adapt(theme.TEXT, theme.TEXT_SHADOW)
    h = font.get_height()
    cw = cell_width(font)   # (the same width the text box wraps the line by: width())
    step = max(4, cw // 3)
    r = max(2, step * 2 // 5)
    plain = ""
    for ch in str(text):
        if not is_cell(ch):
            plain += ch
            continue
        if plain:
            theme.shadow_text(surface, plain, font, x, y)
            x += font.size(plain)[0]
            plain = ""
        bits = ord(ch) - 0x2800
        left = x + (cw - step) // 2
        top = y + (h - step * 2) // 2
        for n, (cx, cy) in _PLACE.items():
            px, py = left + cx * step, top + cy * step
            if bits & (1 << (n - 1)):
                pygame.draw.circle(surface, shadow, (px + 1, py + 1), r)
                pygame.draw.circle(surface, colour, (px, py), r)
            else:
                pygame.draw.circle(surface, theme.TEXT_DIM, (px, py), 1)
        x += cw
    if plain:
        theme.shadow_text(surface, plain, font, x, y)
