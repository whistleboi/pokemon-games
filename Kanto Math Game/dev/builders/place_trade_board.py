"""The notice board by Simona's Trading Post in Jubilife Village (12-15, Jordan: Hisui's trades on "some sort of bulletin board",
since it's in the past; src/world/trading.py). Draws its picture (hi_trade_board.png, ours) and stands it on an open tile beside
her; build_town_maps.py runs apply() too.
    python dev/builders/place_trade_board.py"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import place_hyper_trainers as pht

KEY, TEXT, SHEET = "HISUI_JUBILIFE", "Trade notices", "hi_trade_board.png"
MARK = "_trade_board"
PIC = os.path.join("assets", "graphics", "dungeon", "characters", "hisui", SHEET)


def draw():
    """A roofed village board with slips of paper on it: 32 x 32, twice its size, the same from every side (a 4 x 4 sheet)."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink, dark, wood, lit = (48, 32, 24, 255), (92, 60, 36, 255), (138, 94, 56, 255), (170, 122, 76, 255)
    for x in (4, 25):   # (its posts)
        d.rectangle((x, 8, x + 2, 31), fill=dark, outline=ink)
    d.rectangle((3, 9, 28, 24), fill=wood, outline=ink)
    for y in (13, 18):
        d.line((4, y, 27, y), fill=dark)
    d.polygon([(0, 8), (5, 2), (26, 2), (31, 8)], fill=lit, outline=ink)
    d.line((3, 6, 28, 6), fill=dark)
    paper, line = (244, 236, 212, 255), (150, 136, 112, 255)
    for x, y, w, h in ((6, 11, 5, 7), (13, 10, 6, 6), (21, 12, 5, 6), (9, 18, 6, 5), (17, 17, 5, 6)):
        d.rectangle((x, y, x + w - 1, y + h - 1), fill=paper)
        for k in range(2, h - 1, 2):
            d.line((x + 1, y + k, x + w - 2, y + k), fill=line)
        im.putpixel((x + w // 2, y), (190, 54, 44, 255))
    big = im.resize((64, 64), Image.NEAREST)
    sheet = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    for r in range(4):
        for c in range(4):
            sheet.paste(big, (c * 64, r * 64))
    sheet.save(PIC)


def _opts(o):
    return [x for x in (o if isinstance(o, list) else [o]) if isinstance(x, dict)]


def _spots(part):
    return sorted((y, x) for y, r in enumerate(part["art"]) for x, c in enumerate(r) if c == "N")


def apply(maps, figures=None):
    """Once, however often it's run. Returns where it stands."""
    if KEY not in maps:
        return None
    part = maps[KEY]
    ns = _spots(part)
    old = next((i for i, o in enumerate(part["people"][:len(ns)]) if any(x.get(MARK) for x in _opts(o))), None)
    if old is not None:
        y, x = ns[old]
        part["art"][y] = part["art"][y][:x] + "." + part["art"][y][x + 1:]
        del part["people"][old]
        ns = _spots(part)
    sy, sx = next(ns[i] for i, o in enumerate(part["people"][:len(ns)]) if any(x.get("text") == "Simona" for x in _opts(o)))

    def free(x, y):
        return 0 <= y < len(part["art"]) and 0 <= x < len(part["art"][y]) and part["art"][y][x] == "."
    # (beside her, two or more tiles off so there's room to stand before either; open ground in front of it and on both sides)
    x, y = min(((a, b) for b in range(sy - 5, sy + 6) for a in range(sx - 6, sx + 7)
                if free(a, b) and free(a, b + 1) and free(a - 1, b) and free(a + 1, b) and free(a, b + 2) and abs(a - sx) >= 2),
               key=lambda t: (abs(t[0] - sx) + 2 * abs(t[1] - sy), t))
    pht._add(part, x, y, {"text": TEXT, "action": "EVENT", "_look": "sheet:" + SHEET, MARK: True, "no_tag": True,
                          "event": {"world": "trading", "lines": []}, "condition": ["hi_joined"]})
    if figures is not None:
        figures["%s:%s" % (KEY, TEXT)] = {"sheet": SHEET}
    return x, y


def main():
    draw()
    tm, ds = os.path.join("assets", "data", "town_maps.json"), os.path.join("assets", "data", "dungeon_sprites.json")
    with open(tm, encoding="utf-8") as f:
        maps = json.load(f)
    with open(ds, encoding="utf-8") as f:
        sprites = json.load(f)
    print("  the board stands at", apply(maps, sprites["figures"]))
    with open(tm, "w", encoding="utf-8", newline="\r\n") as f:   # (each file's own layout kept)
        f.write(json.dumps(maps, ensure_ascii=False, indent=1) + "\n")
    with open(ds, "w", encoding="utf-8", newline="\r\n") as f:
        f.write(json.dumps(sprites, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
