"""Kanto's people in the Black 2 style: RegentOfRaios's overworld sheets (deviantart.com/regentofraios; Jordan 12-10).

Source: sources/kanto/RegentOfRaios/<who>.png (as Jordan sent them). Out: assets/graphics/dungeon/characters/kanto/
g5_kanto_<who>.png in our Black 2 layout (128 x 192: 4 x 4 cells of 32 x 48, rows down / left / right / up, columns stand /
step / stand / step, the feet ending on the cell's row 47), and Alola's Rainbow Rocket g5_rr_grunt_m / _f / g5_rr_giovanni
redrawn from his USUM page.

The pages come three ways:
- 2x: 256 x 256, 64-pixel cells, every pixel doubled (Ariana, Archer, Proton, Giovanni, Blue): halved.
- 1x: 256 x 256, 64-pixel cells at their own size with a see-through shadow (alpha 128) under the feet (the Gym Leaders,
  Janine, the Rocket Elites): the shadow dropped (the game draws its own); drawn in more detail (an adult ~54 px), so they
  keep 64 x 64 cells as g5_kantohd_<who>.png (SET_ADULT 46: as tall as the rest).
- the Elite Four: 272 x 288 (68 x 72 cells, pixels doubled) on white, saved with soft colours: halved, the white around
  them cleared from each cell's edge, and every colour snapped to the sheet's own few (a 24-colour palette).
- the USUM page (Team Rainbow Rocket): soft colours on green, 3 x 4 blocks (columns up / left / down, rows the steps);
  right = left mirrored.
Run: python dev/builders/import_kanto_regent_sheets.py
"""
import os
from collections import Counter
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(os.path.dirname(HERE))
def _sources():
    """pokemon-games/sources: the first folder above the game that holds it (the checkout, or a worktree deeper down)."""
    d = GAME
    while os.path.dirname(d) != d:
        d = os.path.dirname(d)
        if os.path.isdir(os.path.join(d, "sources")):
            return os.path.join(d, "sources")
    return os.path.join(os.path.dirname(os.path.dirname(GAME)), "sources")


SRC = os.path.join(_sources(), "kanto", "RegentOfRaios")
OUT = os.path.join(GAME, "assets", "graphics", "dungeon", "characters", "kanto")
OUT_ALOLA = os.path.join(GAME, "assets", "graphics", "dungeon", "characters", "alola")
OUT_KALOS = os.path.join(GAME, "assets", "graphics", "dungeon", "characters", "kalos")
OUT_HOENN = os.path.join(GAME, "assets", "graphics", "dungeon", "characters", "hoenn")
OUT_SHARED = os.path.join(GAME, "assets", "graphics", "dungeon", "characters")

DOUBLED = {"ariana": "ariana", "archer": "archer_hat", "archer_nohat": "archer", "proton": "proton", "giovanni": "giovanni",
           "blue": "blue", "petrel": "petrel"}
SINGLE = {"blaine": "blaine", "sabrina": "sabrina", "lt_surge": "surge", "erika": "erika", "janine": "janine",
          "misty": "misty", "brock": "brock", "rocket_elite_m": "rocket_elite_m", "rocket_elite_f": "rocket_elite_f"}
# Alola (Jordan 12-10): the same 2x pages, from sources/alola/RegentOfRaios -> characters/alola/g5_alola_<who>.png
ALOLA = ["acerola", "mina", "ilima", "kahili", "wicke", "lusamine", "sightseer_f", "swimmer_f", "punk_girl", "punk_guy",
         "rising_star_m", "rising_star_f", "veteran_m", "veteran_f"]
ALOLA_DIEGOWT = ["hiker", "police_officer"]   # (the youngster: sources/alola/gen5_12-10, Jordan's pick 12-10; diegowt's kept unused)   # (diegowt's, DeviantArt: sources/alola/diegowt, 12-10)
KALOS = ["breeder_m", "waitress", "ramos", "breeder_f", "backpacker", "ranger_m", "ranger_f", "swimmer_f", "furisode_1",
         "valerie", "clemont", "grant", "swimmer_m", "madame"]   # (Jordan 12-10: Gen 5 versions of Kalos's fan sheets; each replaces its kx_<who>)
ELITE = {"lance": "lance", "agatha": "agatha", "bruno": "bruno", "lorelei": "lorelei"}


def halve(im):
    """Every 2 x 2 block -> its most common pixel (an opaque one first)."""
    out = Image.new("RGBA", (im.width // 2, im.height // 2), (0, 0, 0, 0))
    px = im.load()
    for y in range(out.height):
        for x in range(out.width):
            c = Counter(px[2 * x + i, 2 * y + j] for i in (0, 1) for j in (0, 1))
            solid = [(n, p) for p, n in c.items() if p[3] >= 128]
            out.putpixel((x, y), max(solid)[1] if solid else (0, 0, 0, 0))
    return out


def clear_edge(cell, near=40):
    """Clear the background reached from the cell's edge: pixels within `near` of the corner colour."""
    px = cell.load()
    w, h = cell.size
    bg = px[0, 0]
    close = lambda p: p[3] == 0 or sum(abs(a - b) for a, b in zip(p[:3], bg[:3])) <= near
    todo = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    seen = set()
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h) or not close(px[x, y]):
            continue
        seen.add((x, y))
        px[x, y] = (0, 0, 0, 0)
        todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    return cell


def dehalo(im, passes=2, near=90):
    """Drop the light fringe a white page leaves: near-white pixels next to a see-through one (twice)."""
    for _ in range(passes):
        px = im.load()
        w, h = im.size
        drop = []
        for y in range(h):
            for x in range(w):
                p = px[x, y]
                if p[3] and sum(255 - v for v in p[:3]) <= near and any(
                        not (0 <= x + dx < w and 0 <= y + dy < h) or px[x + dx, y + dy][3] == 0
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    drop.append((x, y))
        for x, y in drop:
            px[x, y] = (0, 0, 0, 0)
    return im


def lone_px(im):
    """Clear opaque pixels with no opaque neighbour (specks a soft page leaves round a figure)."""
    px = im.load()
    w, h = im.size
    lone = [(x, y) for y in range(h) for x in range(w) if px[x, y][3] and not any(
        0 <= x + dx < w and 0 <= y + dy < h and px[x + dx, y + dy][3] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)]
    for x, y in lone:
        px[x, y] = (0, 0, 0, 0)
    return im


def snap(im, colours=24):
    """Snap every opaque pixel to the sheet's own small palette (the soft-colour pages)."""
    alpha = im.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    q = im.convert("RGB").quantize(colors=colours, method=Image.Quantize.MEDIANCUT).convert("RGBA")
    q.putalpha(alpha)
    return q


def cells(im, cw, ch, cols=4, rows=4):
    return [[im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)) for c in range(cols)] for r in range(rows)]


def pack(grid, cw=32, ch=48):
    """4 x 4 frames (any size) -> a 4 x 4 sheet of cw x ch cells: each frame centred, the sheet's lowest foot on the
    cell's last row (Black 2's 32 x 48 by default; the detailed ones keep 64 x 64, as Kalos's fan sheets)."""
    boxes = [f.getbbox() for row in grid for f in row if f.getbbox()]
    bottom = max(b[3] for b in boxes)
    top = min(b[1] for b in boxes)
    if bottom - top > ch:
        raise ValueError("taller than a cell: %d" % (bottom - top))
    out = Image.new("RGBA", (4 * cw, 4 * ch), (0, 0, 0, 0))
    for r, row in enumerate(grid):
        for c, f in enumerate(row):
            x0 = (f.width - cw) // 2
            frame = f.crop((x0, bottom - ch, x0 + cw, bottom))
            out.paste(frame, (c * cw, r * ch), frame)
    return out


def no_shadow(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] < 255:
                px[x, y] = (0, 0, 0, 0)
    return im


def load(name):
    p = os.path.join(SRC, name + ".png")
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None


def usum():
    """The Team Rainbow Rocket page: grunt M, grunt F, Giovanni (3 x 4 blocks of 32 x 32, columns up / left / down)."""
    im = load("usum_grunts_giovanni")
    if im is None:
        return {}
    out = {}
    for name, x0 in (("g5_rr_grunt_m.png", 1), ("g5_rr_grunt_f.png", 98), ("g5_rr_giovanni.png", 195)):
        block = im.crop((x0, 163, x0 + 96, 163 + 128))
        fr = cells(block, 32, 32, cols=3, rows=4)        # fr[step][direction]
        fr = [[snap(clear_edge(f.copy()), 16) for f in row] for row in fr]
        up = [fr[s][0] for s in range(4)]
        left = [fr[s][1] for s in range(4)]
        down = [fr[s][2] for s in range(4)]
        right = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in left]
        out[name] = pack([down, left, right, up])
    return out


def cooltrainer(path):
    """Hoenn's Cooltrainer M (12-10): a page of 3 x 4 cells, 2x, soft colours on purple (right half: cells 48 x 62 at
    x 86 / 136 / 186, y 1 / 65 / 129 / 193); rows up / down / left / left, columns stand / step / step. Right = left mirrored."""
    if not os.path.exists(path):
        return None
    im = Image.open(path).convert("RGBA")
    fr = [[clear_edge(im.crop((x, y, x + 48, y + 62)), 70) for x in (86, 136, 186)] for y in (1, 65, 129, 193)]
    # (every other pixel from (1, 1), not halve(): the page is a soft 2x, and the 2 x 2 vote lost his eyes - Jordan 12-10
    #  "the eyes went transparent"; 32 colours keep their blue apart from his hair)
    odd = lambda f: f.crop((1, 1, f.width, f.height)).resize(((f.width - 1) // 2, (f.height - 1) // 2), Image.NEAREST)
    fr = [[lone_px(snap(odd(f), 32)) for f in row] for row in fr]
    order = lambda row: [row[0], row[1], row[0], row[2]]
    up, down, left = order(fr[0]), order(fr[1]), order(fr[2])
    right = [f.transpose(Image.FLIP_LEFT_RIGHT) for f in left]
    return pack([down, left, right, up])


def build():
    os.makedirs(OUT, exist_ok=True)
    made = {}
    for src, who in DOUBLED.items():
        im = load(src)
        if im is not None:
            made["g5_kanto_%s.png" % who] = pack(cells(halve(im), 32, 32))
    for src, who in SINGLE.items():
        im = load(src)
        if im is not None:
            made["g5_kantohd_%s.png" % who] = pack(cells(no_shadow(im), 64, 64), 64, 64)
    for src, who in ELITE.items():
        im = load(src)
        if im is not None:
            g = [[clear_edge(f) for f in row] for row in cells(im.convert("RGBA"), 68, 72)]
            sheet = Image.new("RGBA", im.size, (0, 0, 0, 0))
            for r, row in enumerate(g):
                for c, f in enumerate(row):
                    sheet.paste(f, (c * 68, r * 72))
            made["g5_kanto_%s.png" % who] = pack(cells(dehalo(snap(halve(sheet))), 34, 36))
    for name, sheet in made.items():
        sheet.save(os.path.join(OUT, name))
    for who in KALOS:   # (Kalos, 12-10: sources/kalos/gen5_12-10 -> characters/kalos/g5_kalos_<who>.png)
        p = os.path.join(_sources(), "kalos", "gen5_12-10", who + ".png")
        if os.path.exists(p):
            name = "g5_kalos_%s.png" % who
            made[name] = pack(cells(halve(Image.open(p).convert("RGBA")), 32, 32))
            made[name].save(os.path.join(OUT_KALOS, name))
    for region, who, out in (("kanto", "rocker", OUT), ("alola", "youngster", OUT_ALOLA)):   # (sent 12-10, sources/<region>/gen5_12-10)
        p = os.path.join(_sources(), region, "gen5_12-10", who + ".png")
        if os.path.exists(p):
            name = "g5_%s_%s.png" % (region, who)
            made[name] = pack(cells(halve(Image.open(p).convert("RGBA")), 32, 32))
            made[name].save(os.path.join(out, name))
    for region, who, out in (("hoenn", "twin_a", OUT_HOENN), ("hoenn", "twin_b", OUT_HOENN), ("shared", "breeder_f", OUT_SHARED)):
        p = os.path.join(_sources(), region, "gen5_12-10", who + ".png")   # (12-10: Hoenn's Twins, one sheet each; a
        if os.path.exists(p):                                               #  Breeder F for Kanto/Sevii and Sinnoh)
            name = ("g5_hoenn_%s.png" if region == "hoenn" else "g5_%s.png") % who
            made[name] = pack(cells(halve(Image.open(p).convert("RGBA")), 32, 32))
            made[name].save(os.path.join(out, name))
    ace = cooltrainer(os.path.join(_sources(), "hoenn", "gen5_12-10", "ace_trainer_m.png"))
    if ace is not None:
        made["g5_hoenn_ace_trainer_m.png"] = ace
        ace.save(os.path.join(OUT_HOENN, "g5_hoenn_ace_trainer_m.png"))
    for who in ALOLA + ALOLA_DIEGOWT:
        p = os.path.join(_sources(), "alola", "diegowt" if who in ALOLA_DIEGOWT else "RegentOfRaios", who + ".png")
        if os.path.exists(p):
            name = "g5_alola_%s.png" % who
            made[name] = pack(cells(halve(Image.open(p).convert("RGBA")), 32, 32))
            made[name].save(os.path.join(OUT_ALOLA, name))
    # (usum(): NOT used - that page is USUM's own overworlds, frames in no fixed order and soft colours; Alola's g5_rr_ sheets
    #  stay as they are until a clean page turns up, 12-10)
    return made


if __name__ == "__main__":
    for n in sorted(build()):
        print(n)
