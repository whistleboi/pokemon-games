"""python -I dev/builders/galar_fx/hulbury_water.py <romfs>   (12-09, Galar's Gym puzzles; Jordan: "there should be animated
water in the files, that pours out of the pipes")

Hulbury Gym's falling water from Shield's own effect files: bin/field/effect/particle/03/ef_03_water_down.ptcl (the
column: its flow masks fxpt_3_flow016_m / fxpt_3_flow010_m) and ef_03_water_splash.ptcl (the splash: fxpt_2_smoke704_o's
puffs). The game draws them as particles over the pipes; here they become a walking-sheet style picture,
assets/graphics/dungeon/characters/gl_hu_water2/3/4.png (a grill 3 or 4 tiles across the view, 2 for one running away from it: 4 x 4 frames of
32 / 48 / 64 x 96, each row the same four frames, the flow scrolling down a quarter each): one column over every running grill,
six tiles tall (the room's "barred" look on the grill's middle tile, "flow": the frames in turn, "see_through": blended
by the 3D view as Shield's is - src/dungeon/live3d.py see_through). Textures read with
kanto_handoff/hisui_rom_tools/bntx.py."""
import os, sys
import numpy as np
from PIL import Image

TOOLS = r"C:/Users/Dad/Games/Python Games/pokemon-games/kanto_handoff/hisui_rom_tools"
sys.path.insert(0, TOOLS)
import bntx   # noqa: E402

FH = 96


def _tex(path, name):
    d = open(path, "rb").read()
    for t in bntx.read(d[d.find(b"BNTX"):]):
        if t["name"] == name:
            return t["rgba"][..., 0].astype(float) / 255.0
    raise KeyError(name)


def make(romfs, FW, out):
    fx = os.path.join(romfs, "bin", "field", "effect", "particle", "03")
    flow = _tex(os.path.join(fx, "ef_03_water_down.ptcl"), "fxpt_3_flow016_m")
    glint = _tex(os.path.join(fx, "ef_03_water_down.ptcl"), "fxpt_3_flow010_m")
    puff = _tex(os.path.join(fx, "ef_03_water_splash.ptcl"), "fxpt_2_smoke704_o")[:512, :512]   # (the sheet's first puff)
    # a strip of the flow, squeezed to the column's width, tall enough to scroll through
    col = np.array(Image.fromarray((flow[:, :128] * 255).astype(np.uint8)).resize((FW, FH * 2)), float) / 255
    hi = np.array(Image.fromarray((glint[:, :128] * 255).astype(np.uint8)).resize((FW, FH * 2)), float) / 255
    sp = np.array(Image.fromarray((puff * 255).astype(np.uint8)).resize((FW + 8, 26)), float) / 255
    yy, xx = np.mgrid[0:FH, 0:FW]
    edge = np.clip(np.minimum(xx + 1, FW - xx) / 6.0, 0, 1)          # (the column's soft sides)
    frames = []
    for k in range(4):
        off = (FH * 2 - k * FH // 2) % (FH * 2)                         # (the water falls: the texture moves down)
        c = np.roll(col, off, axis=0)[:FH]
        h = np.roll(hi, off, axis=0)[:FH]
        a = np.clip((0.55 + 0.45 * c + 0.3 * h) * edge, 0, 1)
        w = np.clip(c * 0.9 + h * 1.1 - 0.25, 0, 1)                     # (white where the flow and its glints meet)
        rgb = np.stack([150 + 105 * w, 205 + 50 * w, 245 + 10 * w], -1)
        foam = np.zeros((FH, FW))
        foam[FH - 26:, :] = np.clip(np.roll(sp, k * 3, axis=1)[:, 4:4 + FW] * 1.8, 0, 1)
        a = np.maximum(a, foam)
        rgb = rgb * (1 - foam[..., None]) + 255 * foam[..., None]
        img = np.zeros((FH, FW, 4), np.uint8)
        img[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
        img[..., 3] = np.clip(a * 255, 3, 255).astype(np.uint8)   # (never 0: the frame keeps its full width)
        frames.append(Image.fromarray(img))
    sheet = Image.new("RGBA", (FW * 4, FH * 4))
    for r in range(4):
        for k, f in enumerate(frames):
            sheet.paste(f, (k * FW, r * FH))
    sheet.save(out)
    print("saved", out)


def main(romfs):
    for tiles in (2, 3, 4):
        make(romfs, 16 * tiles, "assets/graphics/dungeon/characters/gl_hu_water%d.png" % tiles)


if __name__ == "__main__":
    main(sys.argv[1])
