"""Ultra Necrozma's walking sheets from the model in Jordan's Ultra Moon file, its gold from the battle picture:
python dev/builders/draw_ultra_necrozma_walk.py [out folder]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_walks"))
from make import make
from usum import unpack

GOLD, BLUE = ["8e6924", "dcb92c", "fcf167", "fefac2"], ["0c2a60", "2460b4", "3c94e4", "9cd8ff"]
INKS = {   # the model's colour, normal shades, shiny shades, lines, weight
    "b": ((232, 226, 200), ["a08f6d", "dacf8f", "faf9ef", "ffffff"], ["7c8cac", "b4c4dc", "e8f2f6", "ffffff"], "6c5c3c", "4c5c80", 1),
    "B": ((248, 232, 150), ["bc912c", "fcf167", "fefac2", "ffffff"], ["7c8cac", "b4c4dc", "e8f2f6", "ffffff"], "6c5c3c", "4c5c80", 1),
    "k": ((58, 60, 66), GOLD, BLUE, "4c3410", "061838", 1.25),
    "K": ((120, 122, 128), GOLD, BLUE, "4c3410", "061838", 1),
    "e": ((255, 120, 40), ["fd2b2b"] * 4, ["fd2b2b"] * 4, "", "", .01),
}


def eyes(o, view, step):
    """By hand: its red eyes, too small to survive."""
    for x, y in {"front": ((29, 22), (30, 23), (34, 22), (33, 23)), "left": ((22, 22), (21, 23)), "right": ((41, 22), (42, 23))}.get(view, ()):
        o[x, y] = ("e", 2)


if __name__ == "__main__":
    make("800_ultra", "", "necrozma_shoot.py", 64, INKS, sys.argv[1:], unpack=unpack(800, 3), jump=.35, same=.3, step=(100, 182, 240), touch=eyes)
