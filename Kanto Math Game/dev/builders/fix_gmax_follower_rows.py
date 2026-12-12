"""The Gigantamax walking sheets' rows put in the game's order (Jordan 12-12).

They were drawn down, up, left, right; the game reads down, left, right, up (FACING_ROW), so one walking left showed its back.
Charizard, Butterfree and Pikachu were already right. The sheets are read as they were at SOURCE, so a rerun is safe.
Three shinies are drawn a few pixels off their normal sheet, feet into the next row: moved to line up with it. Kingler's claw tips sat in the row above: put back on top of their own row.
Run from the game folder: python dev/builders/fix_gmax_follower_rows.py
"""
import io
import os
import subprocess

from PIL import Image

F = "assets/graphics/dungeon/followers"
SOURCE = "a4c888066"
RIGHT_ALREADY = {"6_gmax", "12_gmax", "12_pinkan_gmax", "12_valencia_gmax", "25_gmax"}
SHIFT = {"809_gmax": (0, -6), "844_gmax": (-4, 0), "892_gmax": (-4, -6)}   # (shinies only)
ORDER = (0, 2, 3, 1)   # (the old row for each new one)


def original(path):
    return Image.open(io.BytesIO(subprocess.run(["git", "show", f"{SOURCE}:./{path}"], capture_output=True, check=True).stdout)).convert("RGBA")


def spill(cell):
    """How many pixel lines at a cell's bottom belong to the next row (a gap above them); 0 if none."""
    a = cell.getchannel("A")
    used = [a.crop((0, y, cell.width, y + 1)).getbbox() is not None for y in range(cell.height)]
    k = 0
    while k < 5 and used[cell.height - 1 - k]:
        k += 1
    return k if 0 < k < 5 else 0


def rows_of(im, claws):
    w, h = im.width, im.height // 4
    rows = [im.crop((0, r * h, w, r * h + h)) for r in range(4)]
    for r in range(3) if claws else ():
        k = spill(rows[r])
        if k:
            tips, low = rows[r].crop((0, h - k, w, h)), rows[r + 1].getbbox()[3]
            rows[r].paste((0, 0, 0, 0), (0, h - k, w, h))
            if low + k <= h:
                moved = Image.new("RGBA", (w, h))
                moved.paste(rows[r + 1].crop((0, 0, w, h - k)), (0, k))
                moved.paste(tips, (0, 0))
                rows[r + 1] = moved
            print("   spill", r, k, "moved" if low + k <= h else "dropped")
    return rows


def main():
    n = 0
    for folder in (F, F + "/shiny"):
        for name in sorted(os.listdir(folder)):
            if not name.endswith("_gmax.png") or name[:-4] in RIGHT_ALREADY:
                continue
            im = original(f"{folder}/{name}")
            if folder.endswith("shiny") and name[:-4] in SHIFT:
                moved = Image.new("RGBA", im.size)
                moved.paste(im, SHIFT[name[:-4]])
                im = moved
                if name == "844_gmax.png":   # (Sandaconda's has a stray grey blob under two steps)
                    im.paste((0, 0, 0, 0), (0, 0), original(f"{F}/{name}").getchannel("A").point(lambda v: 0 if v else 255))
            rows = rows_of(im, name == "99_gmax.png")
            out = Image.new("RGBA", im.size)
            for r, old in enumerate(ORDER):
                out.paste(rows[old], (0, r * (im.height // 4)))
            out.save(f"{folder}/{name}")
            n += 1
    print("sheets reordered:", n)


if __name__ == "__main__":
    main()
