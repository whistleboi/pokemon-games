"""python dev/builders/hoenn_pair_portraits.py : Hoenn's two pair classes' battle pictures in the Gen 5 look (SP2, 12-13).

ORAS draws Brains & Brawn as a Black Belt with a male Psychic, and the Mysterious Sisters as a Fairy Tale Girl with a Hex Maniac
(Bulbapedia's XY / ORAS pictures). Each pair is laid out as one picture from Gen 5-style singles, the one behind first: Black 2's
own Black Belt and Psychic; the Hex Maniac (hex_maniac.png) and a Fairy Tale Girl repainted here from Black 2's Lady (blonde, a
pink dress, the hat she holds a pink one). 112 x 80, so the people keep the 80 x 80 pictures' pixel size (the battle screen
scales a trainer picture by its height). Writes assets/graphics/sprites/trainers/g5_brains_brawn.png, g5_mysterious_sisters.png,
g5_fairy_tale_girl.png."""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, "assets", "graphics", "sprites", "trainers")


def pic(name):
    return Image.open(os.path.join(T, name + ".png")).convert("RGBA")


def recolour(im, mapping, where=lambda x, y: True):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3] and p[:3] in mapping and where(x, y):
                px[x, y] = mapping[p[:3]] + (p[3],)
    return im


def fairy_tale_girl():
    im = pic("b2_lady")
    HAIR = {(82, 49, 41): (150, 100, 34), (123, 74, 90): (214, 166, 70), (156, 115, 90): (246, 212, 120)}
    DRESS = {(255, 255, 255): (255, 220, 234), (230, 205, 230): (248, 168, 200), (213, 156, 230): (230, 110, 160),
             (164, 131, 156): (186, 72, 122), (98, 57, 98): (124, 38, 80), (82, 74, 106): (124, 38, 80)}
    recolour(im, HAIR)
    face = (28, 14, 46, 30)            # (the eyes' whites stay white)
    recolour(im, DRESS, lambda x, y: not (face[0] <= x <= face[2] and face[1] <= y <= face[3]))
    return im


def pair(back, front, dx_back, dx_front, w=112):
    out = Image.new("RGBA", (w, 80))
    out.alpha_composite(back, (dx_back, 0))
    out.alpha_composite(front, (dx_front, 0))
    return out


def main():
    ftg = fairy_tale_girl()
    ftg.save(os.path.join(T, "g5_fairy_tale_girl.png"))
    pair(pic("b2_psychic_m"), pic("b2_black_belt"), 34, -10).save(os.path.join(T, "g5_brains_brawn.png"))
    pair(pic("hex_maniac"), ftg, 34, -6).save(os.path.join(T, "g5_mysterious_sisters.png"))
    print("written")


if __name__ == "__main__":
    main()
