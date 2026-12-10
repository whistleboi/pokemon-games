"""python -I dev/builders/galar_fx/ballonlea_pitch.py   (12-10, Jordan: Opal's pitch, "fix turf")

Ballonlea Stadium's pitch, from Shield's own file (a_t0601_g0110). Its turf is a two-layer material ("_bld"): the teal
grass01 underneath and the ground02 mandala over it on the mesh's second uv, the layer mask full - so the pitch shows
the pink-teal-purple mandala, not the teal. Our first export drew only the first layer. swexport3d.LAYER1_AREAS (12-10)
has it draw the second where the mask is full; this re-exports the room's scene -> assets/3d/galar/G_BALLONLEA_PITCH.npz.
bake(): Opal's battle background from that scene (assets/graphics/battle_bg/GALAR/g_ballonlea_pitch.jpg, the index's BALLONLEA
"leader"): Shield battles each Leader on their own stadium's pitch. The camera stands behind your end of the centre
line (south), up and to the side, looking north at Opal's - as swbattlebg's stages are seen. Drawn twice as big, shrunk.
    python dev/builders/galar_fx/ballonlea_pitch.py bake     (game python: needs pygame)
Needs Shield's romfs extracted (kanto_handoff/galar_rom_tools/cache/romfs). POKEMATH_GAME is set to this checkout."""
import os, sys

GAME = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.environ["POKEMATH_GAME"] = GAME   # (swexport3d writes into this checkout, not the main one)
TOOLS = r"C:/Users/Dad/Games/Python Games/pokemon-games/kanto_handoff/galar_rom_tools"
sys.path.insert(0, os.path.join(TOOLS, "..", "hisui_rom_tools"))
sys.path.insert(0, TOOLS)
import swexport3d   # noqa: E402

X, Z = 103.0, 73.0   # (the centre spot, tiles = metres)
CAM = {"eye": (X + 8.0, 7.0, Z + 22.0), "target": (X - 2.0, 1.0, Z - 10.0), "fov": 46.0, "clip": (0.3, 400.0), "indoor": False}
OUT = os.path.join(GAME, "assets", "graphics", "battle_bg", "GALAR", "g_ballonlea_pitch.jpg")


def bake():
    sys.path.insert(0, GAME)
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    import numpy as np
    import pygame
    from PIL import Image
    from src.dungeon import live3d
    pygame.init()
    pygame.display.set_mode((8, 8))
    sc = live3d.Scene(os.path.join(GAME, "assets", "3d", "galar", "G_BALLONLEA_PITCH.npz"))
    surf = sc.render((2560, 1080), CAM, sky=(24, 22, 34))   # (the roof's dark, where the model has none)
    img = pygame.surfarray.array3d(surf).swapaxes(0, 1).copy()
    Image.fromarray(img).resize((1280, 540), Image.LANCZOS).save(OUT, quality=90)
    print("wrote", OUT)


if __name__ == "__main__":
    if sys.argv[1:] == ["bake"]:
        bake()
    else:
        assert "a_t0601_g0110" in swexport3d.LAYER1_AREAS
        import galar_import
        galar_import.room("BALLONLEA_PITCH", scenes=True)
