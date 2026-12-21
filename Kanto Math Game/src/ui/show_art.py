"""Platinum's own contest stage and Poffin kitchen pictures (assets/graphics/contest, poffin; from the game file by
kanto_handoff/sinnoh_map_tools/contest_export.py), scaled by whole numbers and kept."""
import os

import pygame

_kept = {}


def pic(game, name, scale=1):
    """A picture by its path under assets/graphics ("contest/star"), or None."""
    key = (name, scale)
    if key not in _kept:
        try:
            img = pygame.image.load(os.path.join(game.assets.assets_dir or "assets", "graphics", *name.split("/")) + ".png").convert_alpha()
            _kept[key] = pygame.transform.scale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
        except (pygame.error, OSError):
            _kept[key] = None
    return _kept[key]


def blit(surface, img, **at):
    if img is not None:
        surface.blit(img, img.get_rect(**at))


def castanet(game, step, scale=1):
    """One of the four dance castanets: JUMP red, FRONT blue, LEFT green, RIGHT yellow."""
    key = ("castanet", step, scale)
    if key not in _kept:
        sheet = pic(game, "contest/castanets", scale)
        if sheet is None:
            _kept[key] = None
        else:
            w, h = sheet.get_size()
            box = {"JUMP": (w // 3, 0, w // 3, int(h * 0.46)), "FRONT": (w // 3, int(h * 0.53), w // 3, h - int(h * 0.53)),
                   "LEFT": (0, int(h * 0.21), w // 3, int(h * 0.5)), "RIGHT": (w - w // 3, int(h * 0.21), w // 3, int(h * 0.5))}[step]
            part = sheet.subsurface(box)
            _kept[key] = part.subsurface(part.get_bounding_rect()).copy()
    return _kept[key]
