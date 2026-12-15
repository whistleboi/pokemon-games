"""School Form Wishiwashi's walking sheets from the model in Jordan's Ultra Moon file:
python dev/builders/draw_school_wishiwashi_walk.py [out folder]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "model_walks"))
from make import make
from usum import unpack

INKS = {   # the model's colour, normal shades, shiny shades, lines, weight
    "l": ((82, 138, 204), ["2c5c9c", "4478bc", "5a94d8", "8cbcf0"], ["00588c", "0078b8", "1c94d4", "64c0f0"], "102848", "002438", 1),
    "m": ((36, 98, 158), ["18447c", "205c98", "2c74b8", "4c94d4"], ["004468", "006090", "0a7cb0", "3098c8"], "0c2038", "001c2c", 1),
    "d": ((26, 76, 126), ["123458", "1a4a7c", "226098", "3878b0"], ["003048", "004c6c", "086488", "2480a4"], "081828", "001420", 1),
    "n": ((18, 54, 78), ["0a1e30", "10304a", "183f60", "245478"], ["001824", "002a3e", "003c54", "0c506c"], "040c14", "000a10", 1),
    "w": ((242, 242, 242), ["a8b8cc", "d8e0e8", "fcfcfc", "ffffff"], ["c08020", "f0a838", "ffc860", "ffe0a0"], "", "", 1.5),
    "c": ((100, 200, 235), ["7ce0fc"] * 4, ["ffc454"] * 4, "", "", 2.2),
}


def mouth(o, view, step):
    """The open mouth has nothing behind it in the model: dark there."""
    if view == "front":                                                       # (its grin, lit teeth and all)
        for x, c in zip(range(28, 36), "nncnncnn"):
            o[x, 41] = (c, 1)
    if view in ("left", "right"):
        for x in range(64):
            for y in range(32, 46):
                if (x, y) not in o and x in (range(18) if view == "left" else range(46, 64)) and \
                        all(any((x + i * n, y + j * n) in o for n in range(1, 8)) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    o[x, y] = ("n", 0)


if __name__ == "__main__":
    make("746_school", "", "wishiwashi_shoot.py", 64, INKS, sys.argv[1:], unpack=unpack(746, 1), jump=.25, same=.2, touch=mouth)
