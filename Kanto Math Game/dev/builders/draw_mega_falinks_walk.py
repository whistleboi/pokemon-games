"""Mega Falinks's walking sheets from its Legends: Z-A model (Jordan 12-12): python dev/builders/draw_mega_falinks_walk.py [out folder]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_walks"))
from make import make

MODEL = "shared/za_models/Nintendo Switch - Pokemon Legends_ Z-A - Pokemon (8th Generation) - #0870 Mega Falinks.zip"
INKS = {   # the model's colour, normal shades, shiny shades, lines, weight
    "y": ((255, 205, 40), ["a8701c", "dc9c20", "ffce38", "ffe88c"], ["4c2c24", "7a4a3c", "a06a58", "c08c78"], "5c3810", "2c1814", 1),
    "r": ((240, 30, 20), ["781814", "b42018", "ee2c20", "ff7060"], ["a89028", "d4bc3c", "f8ec70", "fffab4"], "480c0c", "5c4c14", 1.15),
    "k": ((72, 68, 66), ["242222", "363232", "4a4644", "5c5856"], ["242222", "363232", "4a4644", "5c5856"], "101010", "101010", 1),
    "w": ((240, 238, 236), ["a09ca8", "ccc8d0", "f8f8f8", "ffffff"], ["a09ca8", "ccc8d0", "f8f8f8", "ffffff"], "5c5860", "5c5860", 1.1),
    "b": ((90, 180, 230), ["58b0f0"] * 4, ["58b0f0"] * 4, "", "", 2),
}


def visor(o, view, step):
    """By hand: the dark visor and its two lit eyes, too small to survive."""
    if view == "front":
        for y in (23, 24):
            for x in range(21, 28):
                o[x, y] = ("k", 1)
            for x in (23, 26):
                o[x, y] = ("w", 2) if y == 23 else ("b", 2)


if __name__ == "__main__":
    make("870_mega", MODEL, "falinks_shoot.py", 48, INKS, sys.argv[1:], jump=.12, same=.2, touch=visor)
