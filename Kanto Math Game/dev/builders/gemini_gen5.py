"""Gemini walking sheets cut down to Gen 5 (Black 2 / White 2) size (Jordan 12-08: every overworld sheet we make is
Gen 5 style: 128x192, a 4x4 grid of 32x48 frames, rows down / left / right / up).

gen5(path, out) takes a Gemini sheet of any size laid out 4x4 on Gemini's mottled backdrop (the backdrop, unless the file has
it cut out already, is lifted the same way as galar_people.gemini, which cuts Galar's to 64 px frames), shrinks every figure by one factor for the
whole sheet so the tallest frame is HEIGHT px, and stands it in its 32x48 frame with its feet on row 46, as Black 2's
people stand (b2_c10.png).

Every sheet made here is named g5_<who>.png (dungeon.SET_ADULT draws a g5_ adult PERSON_H tall). Sheets made here (python dev/builders/gemini_gen5.py writes them all):
  g5_james.png, g5_jessie.png  - Kanto / Sevii's Jessie and James, Jordan's own Gemini sheets
                                 (sources/kanto_gemini/gemini_james.png, gemini_jessie.png)
  g5_rust_grunt_m.png, g5_rust_grunt_f.png, g5_rintaro.png, g5_alain.png
                               - Kalos's Rust Syndicate grunts (man, woman), Waiter Rintaro and Alain, Jordan's own
                                 Gemini sheets (sources/kalos/gemini/gemini_batch1_1..4)
  g5_marina.png                - Orange's Marina (Route 57), Jordan's own Gemini sheet (sources/orange_gemini/gemini_marina.png)
  g5_honey.png, g5_hops_mum.png, g5_hops_grandad.png, g5_ball_guy.png
                               - Galar's Honey, Hop's mum and grandad, the Ball Guy, Jordan's own Gemini sheets
                                 (sources/galar/gemini_<who>.png, 12-08)
  g5_rr_grunt_m.png, g5_rr_grunt_f.png, g5_rr_giovanni.png, g5_rr_maxie.png, g5_rr_archie.png, g5_rr_cyrus.png,
  g5_rr_lysandre.png, g5_rr_ghetsis.png
                               - Alola's Team Rainbow Rocket (Ultra Moon): the grunts (man, woman) and the six bosses,
                                 Jordan's own Gemini sheets (sources/alola/gemini/gemini_rr_<who>.png, 12-09)
  g5_hops_gran.png, g5_cara_liss.png, g5_peonia.png
                               - Galar's Hop's gran, Cara Liss and Peonia, Jordan's own Gemini sheets
                                 (sources/galar/gemini_<who>.png, 12-09)
  g5_burnet.png, g5_ryuki.png, g5_rita.png
                               - Alola's Professor Burnet, Ryuki and Reporter Rita, Jordan's own Gemini sheets
                                 (sources/alola/gemini/gemini_<who>.png, 12-09)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import galar_people as gp   # noqa: E402  (the backdrop lifter's helpers)

FW, FH, FEET, HEIGHT = 32, 48, 46, 28   # (28: Black 2's adult, as dungeon.SET_ADULT sizes g5_ sheets)

SHEETS = {"g5_james.png": ("kanto_gemini", "gemini_james.png"),
          "g5_jessie.png": ("kanto_gemini", "gemini_jessie.png"),
          "g5_rust_grunt_m.png": ("kalos/gemini", "gemini_batch1_1_rust_grunt_m.png"),
          "g5_rust_grunt_f.png": ("kalos/gemini", "gemini_batch1_2_rust_grunt_f.png"),
          "g5_rintaro.png": ("kalos/gemini", "gemini_batch1_3_rintaro.png"),
          "g5_alain.png": ("kalos/gemini", "gemini_batch1_4_alain.png"),
          "g5_marina.png": ("orange_gemini", "gemini_marina.png"),
          "g5_honey.png": ("galar", "gemini_honey.png"),
          "g5_hops_mum.png": ("galar", "gemini_hops_mum.png"),
          "g5_hops_grandad.png": ("galar", "gemini_hops_grandad.png"),
          "g5_ball_guy.png": ("galar", "gemini_ball_guy.png"),
          "g5_hops_gran.png": ("galar", "gemini_hops_gran.png"),
          "g5_cara_liss.png": ("galar", "gemini_cara_liss.png"),
          "g5_peonia.png": ("galar", "gemini_peonia.png"),
          **{"g5_rr_%s.png" % w: ("alola/gemini", "gemini_rr_%s.png" % w)
             for w in ("grunt_m", "grunt_f", "giovanni", "maxie", "archie", "cyrus", "lysandre", "ghetsis")},
          **{"g5_%s.png" % w: ("alola/gemini", "gemini_%s.png" % w) for w in ("burnet", "ryuki", "rita")}}


def _mask(cell, dark=95, gap=3):
    import numpy as np
    dist = np.sqrt(((cell - gp._plane(cell)) ** 2).sum(2))
    lum = cell.mean(2)
    rim = np.r_[dist[:6].ravel(), dist[-6:].ravel(), dist[:, :6].ravel(), dist[:, -6:].ravel()]
    near = max(22.0, np.percentile(rim, 99) + 6)
    fg = ~gp._edge_reached(~gp._grow((lum < dark) & (dist >= near), gap))
    fg |= ~gp._edge_reached((lum >= 70) & (dist < near))
    for _ in range(gap + 3):
        p = np.pad(fg, 1)
        rimpx = fg & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
        fg &= ~(rimpx & ((dist < near) | (lum < dark) & (dist < near * 1.8)))
    lab, n = gp._label(fg)
    if n:
        size = np.bincount(lab.ravel())[1:]
        fg = np.isin(lab, [i + 1 for i, s in enumerate(size) if s >= size.max() * 0.03])
    return fg


def gen5(path, out, height=HEIGHT):
    import numpy as np
    from PIL import Image
    im = Image.open(path)
    rgba = np.asarray(im.convert("RGBA"))
    a = rgba[..., :3].astype(float)
    cut = rgba[..., 3] < 128
    cut = cut if cut.mean() > 0.2 else None   # (the backdrop already lifted, as Jordan's Kanto pair come: its own outline; None: an opaque sheet, 12-09)
    ch, cw = a.shape[0] // 4, a.shape[1] // 4
    cells = {}
    for r in range(4):
        for c in range(4):
            cell = a[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw]
            m = ~cut[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] if cut is not None else _mask(cell)
            ys, xs = np.nonzero(m)
            cells[r, c] = (cell, m, ys.min(), ys.max(), xs.min(), xs.max())
    k = height / max(y1 - y0 + 1 for (_, _, y0, y1, _, _) in cells.values())   # one factor, the whole sheet
    sheet = np.zeros((FH * 4, FW * 4, 4), np.uint8)
    for (r, c), (cell, m, y0, y1, x0, x1) in cells.items():
        cx = (x0 + x1) / 2.0
        w, h = max(1, round(cw * k)), max(1, round(ch * k))
        col = np.asarray(Image.fromarray(cell.astype(np.uint8)).resize((w, h), Image.BOX)).astype(float)
        al = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.BOX)) >= 128
        # colour from the figure only (the backdrop bleeding in at the edge makes a grey rim)
        wt = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((w, h), Image.BOX)).astype(float)[..., None]
        num = np.asarray(Image.fromarray((cell * m[..., None]).astype(np.uint8)).resize((w, h), Image.BOX)).astype(float)
        col = np.where(wt > 0, np.clip(num * 255.0 / np.maximum(wt, 1), 0, 255), col)
        ys, xs = np.nonzero(al)
        if not len(ys):
            continue
        dy = FEET - ys.max()
        dx = int(round(FW / 2.0 - cx * k))
        frame = np.zeros((FH, FW, 4), np.uint8)
        for y, x in zip(ys, xs):
            ty, tx = y + dy, x + dx
            if 0 <= ty < FH and 0 <= tx < FW:
                frame[ty, tx, :3] = col[y, x]
                frame[ty, tx, 3] = 255
        sheet[r * FH:(r + 1) * FH, c * FW:(c + 1) * FW] = frame
    Image.fromarray(sheet).save(out)
    return k


def main():
    src = os.path.dirname(gp.ap._sources())
    out = os.path.join(GAME, "assets", "dungeon", "characters")
    for name, (folder, f) in SHEETS.items():
        k = gen5(os.path.join(src, folder, f), os.path.join(out, name))
        print("%s from %s/%s (shrunk x%.3f)" % (name, folder, f, k))


if __name__ == "__main__":
    main()
