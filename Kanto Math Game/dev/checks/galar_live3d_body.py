# Galar's live 3D (12-06, step 0, the helper): Shield's own ground and models in the game's live3d format, drawn live.
# The exporter is kanto_handoff/galar_rom_tools/swexport3d.py (compact parts, 256 px pictures, bdhc = the floor in
# tiles, 2 m a tile outdoors) and its scenes go to assets/sw_3d once Jordan OKs the block-outs; until then this draws
# the preview export in the tools' cache (cache/sw_3d_preview/G_POSTWICK_TEST.npz, Postwick's crop 85,248-132,284) and
# skips (said, not failed) on a PC without it. Camera B: 58 down, 28 back, 30 view. Screenshot:
# dev/checks/out/galar_postwick_camB.png. Glue after harness_head.py:
#   bash dev/checks/run.sh galar_live3d
import numpy as _np
from src.dungeon import live3d as _l3

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def _handoff():
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return os.path.join(os.getcwd(), "..", "..", "kanto_handoff")


_P = os.path.join(_handoff(), "galar_rom_tools", "cache", "sw_3d_preview", "G_POSTWICK_TEST.npz")
if not os.path.exists(_P):
    print("   (no Galar preview export on this PC: swexport3d.py a_0101 G_POSTWICK_TEST 85,248,132,284 2.0 "
          "cache/sw_3d_preview first - skipped)")
else:
    print("1) the scene file")
    _d = _np.load(_P)
    _parts = sum(1 for k in _d.files if k[0] == "q" and k[1:].isdigit())
    check(_d["bdhc"].shape[:2] == (36, 47) and _parts > 50, f"Postwick's crop: 47 x 36 tiles, {_parts} parts")
    _open = int(_np.isfinite(_d["bdhc"][:, :, 0]).sum())
    check(_open > 150, f"the floor (bdhc) stands on {_open} tiles")
    check(tuple(_d["cam"][:3]) == (58, 28, 30), f"the scene carries camera B ({tuple(_d['cam'][:3])})")

    print("2) drawn live")
    _sc = _l3.Scene(_P)
    _gy = float(_sc.bdhc[13, 36, 0])
    _cam = _l3.follow(36.5, _gy, 13.5, 58.0, 28.0, 0.0, 30.0)
    _cam["clip"] = (0.5, 400.0)
    _pic = _sc.render((640, 360), _cam)
    os.makedirs("dev/checks/out", exist_ok=True)
    pygame.image.save(_pic, "dev/checks/out/galar_postwick_camB.png")
    _a = pygame.surfarray.array3d(_pic).reshape(-1, 3)
    _sky = float((_np.abs(_a - _np.array([150, 190, 235])).sum(1) < 30).mean())
    _green = float(((_a[:, 1] > _a[:, 0]) & (_a[:, 1] > _a[:, 2])).mean())
    check(_sky < 0.2 and _green > 0.3, f"camera B at Hop's house draws ground, not sky ({_green:.0%} green, {_sky:.0%} sky)")

print(f"\n##### {len(fails)} failures")
