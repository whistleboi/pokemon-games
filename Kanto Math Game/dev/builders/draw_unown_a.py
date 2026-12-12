"""Unown's walking sheets: the pack's plain sheet is really its K (so it's 201_k now); the A is drawn here on the I's
body: python dev/builders/draw_unown_a.py [followers folder]   (201_k.png must be there already)"""
import os, sys

from PIL import Image

F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/graphics/dungeon/followers")
LEGS = [".##ddd##.",     # (under the body: # line, d dark; the eye's middle is column 4)
        ".#d...d#.",
        ".#######.",
        "##.....##",
        "##.....##"]

if __name__ == "__main__":
    for sub in ("", "shiny/"):
        a = Image.open(f"{F}/{sub}201_i.png").convert("RGBA").resize((128, 128), 0)
        line, dark = a.getpixel((15, 15)), a.getpixel((15, 25))
        for row in (0, 3):
            for step in range(4):
                x0, y0 = step * 32, row * 32
                x, y, _, y2 = a.crop((x0, y0, x0 + 32, y0 + 32)).getbbox()
                cell = a.crop((x0 + x, y0 + y, x0 + x + 9, y0 + y2)); top = cell.crop((0, 0, 9, 10))
                a.paste((0, 0, 0, 0), (x0, y0, x0 + 32, y0 + 32)); a.paste(top, (x0 + x, y0 + y))
                for j, r in enumerate(LEGS):
                    for i, c in enumerate(r):
                        if c != ".":
                            a.putpixel((x0 + x + i, y0 + y + 10 + j), line if c == "#" else dark)
        a.resize((256, 256), 0).save(f"{F}/{sub}201.png")
    print("201: normal and shiny")
