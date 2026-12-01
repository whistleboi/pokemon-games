"""An iridescent sheen over a map's view (Jordan 12-01, Hyperspace Lumiose's rifts): slow rainbow bands that lean and drift
across the floor and everyone on it, with a gently pulsing see-through-ness. A strip of hues is drawn once per view size and
tint, cut diagonally, and blitted at a moving offset - cheap enough for every frame.

    sheen.draw(owner, screen, view, tint=None)   (owner keeps the cached strip; tint (r, g, b) pulls the hues towards a
                                                  colour: a rift's donut colour)"""
import colorsys
import math

import pygame

PERIOD = 360   # (px: one full rainbow)
SPEED = 40     # (px a second the bands drift)


def _strip(view_w, view_h, tint):
    surf = pygame.Surface((view_w + PERIOD * 2, view_h))
    row = pygame.Surface((view_w + PERIOD * 2, 1))
    for x in range(PERIOD):
        r, g, b = colorsys.hsv_to_rgb(x / PERIOD, 0.65, 1.0)
        c = (r * 255, g * 255, b * 255)
        if tint:
            c = tuple(0.3 * v + 0.7 * t for v, t in zip(c, tint))   # (the rift's own colour, its bands still shifting)
        c = tuple(int(max(0, min(255, v))) for v in c)
        for i in range(x, view_w + PERIOD * 2, PERIOD):
            row.set_at((i, 0), c)
    for y in range(view_h):   # (each row a little further along: the bands lean)
        surf.blit(row, (-(y // 2) % PERIOD - PERIOD, y))
    return surf.convert()


def draw(owner, screen, view, tint=None, strength=1.0):
    key = (view.w, view.h, tuple(tint) if tint else None)
    if getattr(owner, "_sheen_key", None) != key:
        owner._sheen_surf, owner._sheen_key = _strip(view.w, view.h, tint), key
    t = pygame.time.get_ticks() / 1000.0
    owner._sheen_surf.set_alpha(int((72 + 22 * math.sin(t * 1.3)) * strength))
    off = int(t * SPEED) % PERIOD
    clip = screen.get_clip()
    screen.set_clip(view)
    screen.blit(owner._sheen_surf, view.topleft, pygame.Rect(off, 0, view.w, view.h))
    screen.set_clip(clip)
