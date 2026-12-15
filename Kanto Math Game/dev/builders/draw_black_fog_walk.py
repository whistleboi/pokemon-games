"""The Black Fog's walking sheets, Haunter's own body (the model in Jordan's Ultra Moon file)
made monstrous after two pictures Jordan sent (12-12):
python dev/builders/draw_black_fog_walk.py [out folder]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_walks"))
from make import make
from usum import unpack

B, L = ["120a1a", "24162f", "3a2550", "57397c"], ["2a1a38", "452c5e", "664690", "9070bc"]
E, M = ["c4c0d0", "ece8f0", "ffffff", "ffffff"], ["050308"] * 4
INKS = {   # the colour here, normal shades, shiny (the same: it has no shiny), lines, weight
    "b": ((77, 51, 102), B, B, "0e0814", "0e0814", 1), "l": ((153, 115, 204), L, L, "140c1e", "140c1e", 1),
    "e": ((255, 255, 230), E, E, "", "", 1.4), "m": ((26, 0, 0), M, M, "", "", 1), "p": ((1, 2, 3), ["08060c"] * 4, ["08060c"] * 4, "", "", .01),
}


def hollow(o, reach):
    """The mouth: nothing inside it but black, its torn rim a little lighter so it shows on the dark body."""
    m = {p for p in o if o[p][0] == "m"}; side = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for x, y in [p for p in o if o[p][0] in "bl"]:
        if all(any((x + i * n, y + j * n) in m for n in range(1, reach)) for i, j in side):
            o[x, y] = ("m", 0)
        elif any((x + i, y + j) in m for i, j in side[:2] + side[3:]):
            o[x, y] = ("b", 3)


def eyes(o, view, step):
    """By hand: its eyes and the hollow."""
    hollow(o, 9)
    for lo, hi in ((0, 32), (32, 64)):           # (one black pinprick in each)
        eye = [p for p in o if o[p][0] == "e" and lo <= p[0] < hi]
        if eye:
            n = len(eye); o[round(sum(x for x, _ in eye) / n), round(sum(y for _, y in eye) / n)] = ("p", 0)


if __name__ == "__main__":
    make("93_black_fog", "", "fog_shoot.py", 64, INKS, sys.argv[1:], unpack=unpack(93, 0), jump=.25, same=.35, touch=eyes)
