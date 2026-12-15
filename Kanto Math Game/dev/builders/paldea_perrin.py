"""Perrin's walking sheet (The Teal Mask), cut from the fan sheet in Jordan's sources/paldea/carmine-perrin.png (Perrin on
its right half, 32x32 frames: down, left, up, and a right row seen from behind - her left row mirrored is used instead).
    python dev/builders/paldea_perrin.py <that picture>
Writes assets/graphics/dungeon/characters/paldea/pd_perrin.png: 4x4 frames as the other fan sheets there."""
import sys

import pygame

OUT = "assets/graphics/dungeon/characters/paldea/pd_perrin.png"
src = pygame.image.load(sys.argv[1])
size = pygame.image.load("assets/graphics/dungeon/characters/paldea/pd_nemona.png").get_size()
fw, fh = size[0] // 4, size[1] // 4
out = pygame.Surface(size, pygame.SRCALPHA)
frame = {(r, c): src.subsurface((128 + c * 32, r * 32, 32, 32)) for r in range(3) for c in range(3)}
k = max(1, fw // 32) if fw % 32 == 0 else 1
for row, (r, flip) in enumerate(((0, False), (1, False), (1, True), (2, False))):   # (down, left, right, up)
    for col, c in enumerate((0, 1, 0, 2)):
        im = pygame.transform.flip(frame[r, c], flip, False)
        im = pygame.transform.scale(im, (32 * k, 32 * k))
        out.blit(im, (col * fw + (fw - im.get_width()) // 2, row * fh + fh - im.get_height()))
pygame.image.save(out, OUT)
print(OUT, size)
