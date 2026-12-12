"""Mega Greninja, Meganium and Feraligatr walking sheets from Rafael Sanna's sheet (Jordan 12-12): "free to use, give credits".

The sheet reached us as one noisy picture: each sprite is drawn doubled (Greninja) or tripled (the other two) on a plain band,
so every block becomes one pixel and the colours near one another become one. Greninja's star turns as it walks (three frames);
the others have two. Its shiny is the artist's; the other two's are recoloured to the official ones (their battle pictures').
Run from the game folder: python dev/builders/import_rafael_sanna_megas.py [output folder] [dex ...]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageOps

SRC = "C:/Users/Dad/Games/Python Games/pokemon-games/sources/shared/rafael_sanna_megas/mega_overworlds_greninja_meganium_feraligatr.png"
OUT = "assets/graphics/dungeon/followers"
# name: the band's lines, its ground colour, px a pixel, how far from the ground a colour is a sprite's, the widest gap inside one
BANDS = {"658": (42, 105, (106, 191, 48), 2, 45, 3), "658 shiny": (145, 210, (154, 211, 164), 2, 45, 3),
         "154": (278, 382, (95, 205, 229), 3, 60, 4), "160": (442, 546, (153, 208, 160), 3, 60, 4)}
FRINGE = {"658": ("6fb842", "85cd70", "89c68b"), "658 shiny": ("9bd0b2", "a1cea9"), "154": ("6ec8d9", "89c3ac"), "160": ("a1c8a5",)}
# The picture's noise dulled these: Greninja's eyes are red, the star's tip blue, the outline black
MEND = {"658": {"8b4e4c": "e0452f", "4b8956": "749abe", "243f28": "0d1615"}}
SHINY = {"154": {"bfcf57": "f6f608", "839e5b": "c5cd00", "465b29": "7b7b18", "596e4b": "7b7b18", "71314c": "a42000", "603757": "a42000",
                 "802949": "a42000", "993c4e": "d55200", "b03145": "d55200", "eb6068": "ff8300", "ad5275": "ef8680", "f291b6": "efb68c",
                 "e5c6d2": "f7d6bc", "c093a7": "ef8680"},
         "160": {"f03655": "4a7bff", "cc405c": "4a7bff", "cd203b": "385ebc", "b2263e": "385ebc", "791726": "00189c", "8d1221": "00189c",
                 "611c29": "00189c", "461f26": "001260", "74aee3": "4adec5", "81aad2": "4adec5", "5280b2": "18aca4", "426887": "007362",
                 "133f5a": "004c41", "9ccdf4": "7bffee", "d7c187": "eeee6a", "a4a37e": "cdc529", "b0a266": "cdc529", "1b0000": "000400"}}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def blocks(page, y0, y1, ground, n, tol, gap):
    """The band's sprites, a block a pixel, at the block grid that fits each best."""
    band, ground = page[y0:y1, 4:595 if n == 3 else 788], np.array(ground, float)
    fg = np.abs(band - ground).sum(2) > tol
    runs, start, last = [], None, 0
    for x, c in enumerate(list(fg.any(0)) + [False] * 12):
        if c:
            start, last = x if start is None else start, x
        elif start is not None and x - last > gap:
            if last - start > 20:
                runs.append((start, last + 1))
            start = None
    wide = np.full((band.shape[0] + 24, band.shape[1] + 24, 3), ground)
    wide[12:-12, 12:-12] = band
    out = []
    for a, b in runs:
        ys = np.where(fg[:, a:b].any(1))[0]
        best = None
        for px in range(n):
            for py in range(n):
                x, y = a - px + 12, ys[0] - py + 12
                w, h = (b + 12 - x + n - 1) // n, (ys[-1] + 13 - y + n - 1) // n
                cut = wide[y:y + n * h, x:x + n * w].reshape(h, n, w, n, 3)
                rough = cut.var(axis=(1, 3)).mean()
                if best is None or rough < best[0]:
                    best = rough, (np.median(cut.transpose(0, 2, 1, 3, 4).reshape(h, w, n * n, 3), axis=2) if n == 3 else cut.mean(axis=(1, 3)))
        out.append(best[1])
    return out


def palette(cells, ground, rare_too):
    """The colours that are there, the commonest first, each taking what is close to it; the ground is the first."""
    px = np.concatenate([c.reshape(-1, 3) for c in cells])
    cent = [np.array(ground, float)]
    for k in range(26 if rare_too else 22):
        rare = k >= 22   # (last, the few strong spots nothing is near, such as Greninja's red eyes)
        far = px[np.min([np.abs(px - c).sum(1) for c in cent], axis=0) > (75 if rare else 42)]
        if len(far) < (2 if rare else 6):
            if rare:
                break
            continue
        u, n = np.unique((far // 10).astype(int), axis=0, return_counts=True)
        near = far[np.abs(far - (u[np.argmax(n)] * 10 + 5)).sum(1) < 30]
        cent.append(np.median(near if len(near) else far[:1], axis=0))
    for _ in range(4):
        a = np.argmin([np.abs(px - c).sum(1) for c in cent], axis=0)
        cent = [cent[0]] + [np.median(px[a == i], axis=0) if (a == i).any() else cent[i] for i in range(1, len(cent))]
    return np.array(cent)


def clean(im, fringe):
    """Without the ground's fringe and the specks it leaves."""
    im = im.copy()
    bad, seen = [rgb(h) for h in fringe], set()
    spots = [(x, y) for y in range(im.height) for x in range(im.width)]

    def beside(p):
        return [(p[0] + a, p[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= p[0] + a < im.width and 0 <= p[1] + b < im.height]
    for _ in range(3):   # (from the outside in)
        for p in spots:
            if im.getpixel(p)[:3] in bad and im.getpixel(p)[3] and (len(beside(p)) < 4 or any(not im.getpixel(q)[3] for q in beside(p))):
                im.putpixel(p, (0, 0, 0, 0))
    for p in spots:   # (inside the sprite it is a light spot the noise tinted: the palest beside it)
        if im.getpixel(p)[:3] in bad and im.getpixel(p)[3]:
            im.putpixel(p, max((im.getpixel(q) for q in beside(p) if im.getpixel(q)[:3] not in bad), key=lambda c: c[2], default=(0, 0, 0, 0)))
    for p in spots:
        if p in seen or not im.getpixel(p)[3]:
            continue
        todo, isle = [p], []
        seen.add(p)
        while todo:
            a, b = todo.pop()
            isle.append((a, b))
            for q in [(u, v) for u in (a - 1, a, a + 1) for v in (b - 1, b, b + 1)]:
                if 0 <= q[0] < im.width and 0 <= q[1] < im.height and q not in seen and im.getpixel(q)[3]:
                    seen.add(q)
                    todo.append(q)
        if len(isle) < 4:
            for q in isle:
                im.putpixel(q, (0, 0, 0, 0))
    return im.crop(im.getbbox())


def filled(im, colour):
    """With the see-through spots inside it in this colour (Feraligatr's nose from the front, as pale as its ground)."""
    grown = Image.new("RGBA", (im.width + 2, im.height + 2))
    grown.paste(im, (1, 1))
    out, todo = {(0, 0)}, [(0, 0)]
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < grown.width and 0 <= q[1] < grown.height and q not in out and not grown.getpixel(q)[3]:
                out.add(q)
                todo.append(q)
    for y in range(im.height):
        for x in range(im.width):
            if not im.getpixel((x, y))[3] and (x + 1, y + 1) not in out:
                im.putpixel((x, y), rgb(colour) + (255,))
    return im


def frames(page, name):
    y0, y1, ground, n, tol, gap = BANDS[name]
    cells = blocks(page, y0, y1, ground, n, tol, gap)
    inks = palette(cells, ground, name == "658")
    out = []
    for cell in cells:
        a = np.argmin([np.abs(cell - c).sum(2) for c in inks], axis=0)
        im = np.zeros(cell.shape[:2] + (4,), np.uint8)
        im[..., :3], im[..., 3] = inks[a].astype(np.uint8), np.where(a == 0, 0, 255)
        out.append(recoloured(clean(Image.fromarray(im), FRINGE[name]), MEND.get(name, {})))
    if out[-1].width > 40:   # (Feraligatr's last three stand close: the back, then the two sides, touching)
        last = out.pop()
        gap = next(x for x in range(last.width) if not last.crop((x, 0, x + 1, last.height)).getbbox())
        side = last.crop((gap, 0, last.width, last.height))
        side = side.crop(side.getbbox())
        half = side.width // 2
        out += [im.crop(im.getbbox()) for im in (last.crop((0, 0, gap, last.height)), side.crop((0, 0, half, side.height)),
                                                 side.crop((half, 0, side.width, side.height)))]
    return [filled(im, "9ccdf4") for im in out[:2]] + out[2:] if name == "160" else out


def row(ims):
    """The frames in 32 x 32 cells: the first stands on the bottom line, the rest lie where they match it best."""
    base = Image.new("RGBA", (32, 32))
    base.paste(ims[0], ((33 - ims[0].width) // 2, 32 - ims[0].height))
    out, ref = [base], np.asarray(base).astype(int)
    for im in ims[1:]:
        best = None
        for x in range(0, 33 - im.width):
            for y in range(0, 33 - im.height):
                c = Image.new("RGBA", (32, 32))
                c.paste(im, (x, y))
                same = ((np.abs(np.asarray(c).astype(int) - ref).sum(2) < 12) & (ref[..., 3] > 0)).sum()
                if best is None or same > best[0]:
                    best = same, c
        out.append(best[1])
    return out


def sheet(ims):
    n = len(ims) // 4 if len(ims) == 12 else 2   # (Greninja's sheet has its right side too: ours is the left, mirrored)
    order = (0, 1, 0, 2) if n == 3 else (0, 1, 0, 1)
    down, up, left = (row(ims[i * n:i * n + n]) for i in range(3))
    out = Image.new("RGBA", (128, 128))
    for r, cells in enumerate((down, left, [ImageOps.mirror(c) for c in left], up)):
        for c, k in enumerate(order):
            out.paste(cells[k], (c * 32, r * 32))
    return out.resize((256, 256), Image.NEAREST)


def recoloured(im, table):
    table = {rgb(a): rgb(b) for a, b in table.items()}
    out = Image.new("RGBA", im.size)
    out.putdata([table.get(p[:3], p[:3]) + (255,) if p[3] else (0, 0, 0, 0) for p in im.convert("RGBA").get_flattened_data()])
    return out


def main():
    args = sys.argv[1:]
    out, only = args.pop(0) if args and not args[0].isdigit() else OUT, args
    os.makedirs(os.path.join(out, "shiny"), exist_ok=True)
    page = np.asarray(Image.open(SRC).convert("RGB")).astype(float)
    for dex in only or ("154", "160", "658"):
        own = sheet(frames(page, dex))
        own.save(os.path.join(out, f"{dex}_mega.png"))
        (recoloured(own, SHINY[dex]) if dex in SHINY else sheet(frames(page, dex + " shiny"))).save(os.path.join(out, "shiny", f"{dex}_mega.png"))
        print(f"{dex}: normal and shiny")


if __name__ == "__main__":
    main()
