"""Kaminko's Robo Groudon and Robo Kyogre (Orre R5, 11-29): their own looks on the maps, made from Groudon's and Kyogre's
following-Pokemon sheets recoloured as bare steel - each pixel's brightness laid on a cold grey-blue metal ramp, a little
brighter at the top so the plates catch the light (the way shadow_overworld.py makes the Shadow forms' looks).

    assets/graphics/dungeon/followers/<dex>_robo.png      a map figure {"pokemon": dex, "form": "robo"} (assets/data/dungeon_sprites.json)

Run from the game folder:  python dev/builders/robo_overworld.py"""
import os

import pygame

FOLLOW = os.path.join("assets", "graphics", "dungeon", "followers")
ROBOTS = (383, 382)   # Groudon, Kyogre
RAMP = [(28, 32, 42), (62, 70, 86), (104, 114, 132), (150, 160, 176), (196, 204, 216), (236, 240, 246)]


def steel(lum):
    """A brightness 0-1 on the metal ramp."""
    t = max(0.0, min(1.0, lum)) * (len(RAMP) - 1)
    i = min(int(t), len(RAMP) - 2)
    f = t - i
    a, b = RAMP[i], RAMP[i + 1]
    return tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))


def recolour(src, dst):
    img = pygame.image.load(src)
    img = img.convert_alpha() if pygame.display.get_surface() else img
    out = img.copy()
    w, h = img.get_size()
    for y in range(h):
        for x in range(w):
            c = img.get_at((x, y))
            if c.a == 0:
                continue
            lum = (0.3 * c.r + 0.59 * c.g + 0.11 * c.b) / 255
            if c.r < 40 and c.g < 40 and c.b < 40:   # (the outline stays dark)
                out.set_at((x, y), (18, 20, 26, c.a))
                continue
            r, g, b = steel(min(1.0, lum * 1.15 + 0.08))
            out.set_at((x, y), (r, g, b, c.a))
    pygame.image.save(out, dst)


def main():
    pygame.init()
    pygame.display.set_mode((1, 1))
    made = 0
    for d in ROBOTS:
        src, dst = os.path.join(FOLLOW, f"{d}.png"), os.path.join(FOLLOW, f"{d}_robo.png")
        if os.path.exists(src):
            recolour(src, dst)
            made += 1
    print(f"{made} Robo looks made")


if __name__ == "__main__":
    main()
