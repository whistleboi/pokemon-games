"""Legends: Arceus's own space-time distortion art (12-09, Jordan: "does the game have its own art for that distortion?
we should use it"). The game draws a distortion with particle effects (bin/effect/field/particle/warp_area/*.ptcl,
Nintendo VFXB); their textures, decoded by kanto_handoff/hisui_rom_tools/plwarp.py into its cache/warp_area/, are
copied here at game size to assets/graphics/hisui_fx/warp_<part>.png for src/world/hisui_distortion_fx.py:

  outside (ef_warp_area_dome01_lo):  the dome's surface - flow0024 x flow0702, faded by mask0005; its rainbow sheen -
      flow0025 x flow0017sml read through the colour ramp color0202 (dome_omote_mult_04_re); the line round its foot -
      color0202 / color0301 with flow0017 (line); motes - circle0001 (ue_base01_emitter_grain) and circle0201 in
      color0202's colours (tri_color_grain_ring); the glow up its middle - blur0001 (ue_base01_ybill)
  inside (ef_warp_area_dome01_lo_rev):  the shell seen from in it - flow0002, iridescent (dome_omote_mult_01); its
      shading - mask0001 / flow0025 (sph_map_kagesuke); grains - smoke0701 (tubu01_maru); the little lightning bits -
      thunder0201 (tubu03_kami: a 4 x 4 sheet, each row one bolt's four frames)

The emitters' own numbers (colours over life, speeds, sizes) aren't decoded; colours come from the game's colour
textures, timings from Jordan's reference shots (12-03).

    python dev/builders/hisui_warp_fx.py
"""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, "assets", "graphics", "hisui_fx")

# part: (texture, size on disk, grey: one channel)
PARTS = {
    "shell_a": ("cpt_3_flow0024", 256, True),
    "shell_b": ("cpt_3_flow0702", 256, True),
    "fade": ("cpt_0_mask0005", 128, True),
    "sheen_a": ("cpt_3_flow0025", 256, True),
    "sheen_b": ("cpt_3_flow0017sml", 128, True),
    "ramp": ("cpt_3_color0202", None, False),
    "ramp_warm": ("cpt_3_color0301", None, False),
    "line": ("cpt_3_flow0017", 256, True),
    "mote": ("cpt_1_circle0001", 64, True),
    "grain": ("cpt_0_circle0201", 64, True),
    "glow": ("cpt_0_blur0001", 64, True),
    "inside": ("cpt_4_flow0002", 256, False),
    "spark": ("cpt_2_thunder0201", 256, True),
    "puff": ("cpt_0_smoke0701", 64, True),
}


def _cache():
    d = GAME
    for _ in range(8):
        c = os.path.join(d, "kanto_handoff", "hisui_rom_tools", "cache", "warp_area")
        if os.path.isdir(c):
            return c
        d = os.path.dirname(d)
    raise FileNotFoundError("kanto_handoff/hisui_rom_tools/cache/warp_area (run plwarp.py first)")


def main():
    src = _cache()
    os.makedirs(OUT, exist_ok=True)
    for part, (tex, size, grey) in PARTS.items():
        im = Image.open(os.path.join(src, tex + ".png")).convert("RGBA")
        if size and max(im.size) > size:
            k = size / max(im.size)
            im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        if part == "mote":   # (circle0001 is a quarter of a soft dot, mirrored by the game's UVs: made whole here)
            q = im.getchannel("R")
            im = Image.new("RGBA", (q.width * 2, q.height * 2))
            for flip, at in ((None, (0, 0)), (Image.FLIP_LEFT_RIGHT, (q.width, 0)), (Image.FLIP_TOP_BOTTOM, (0, q.height)),
                             (Image.ROTATE_180, (q.width, q.height))):
                im.paste((q.transpose(flip) if flip is not None else q).convert("RGBA"), at)
        (im.getchannel("R") if grey else im.convert("RGB")).save(os.path.join(OUT, "warp_%s.png" % part), optimize=True)
    return list(PARTS)


if __name__ == "__main__":
    print("wrote", main())
