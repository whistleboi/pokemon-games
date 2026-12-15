# Galar G9 (12-15): the player's Gym Challenge uniforms on the male / female walkers, one per Gym type + the Champion's
# (dev/builders/galar_uniforms.py; dungeon_sprites.json "players_uniform"). Each loads, matches its walker's frame
# layout, differs from the plain sheet and from the others, and changes no pixel above the shoulders. Glue after
# harness_head.py:   bash dev/checks/run.sh galar_uniforms
import os
import pygame
from src.core.sprite_paths import char_sheet
from src.states.overworld.dungeon import sprite_map

fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def _px(s, x, y):
    c = s.get_at((x, y))
    return tuple(c) if c.a else 0   # (a clear pixel is clear whatever colour it keeps)


sm = sprite_map(g)
uni, players = sm.get("players_uniform") or {}, sm.get("players") or {}
TYPES = ("grass", "water", "fire", "fighting", "ghost", "fairy", "rock", "ice", "dark", "dragon", "champion")
for who in ("male", "female"):
    base = pygame.image.load(char_sheet(g, players[who])).convert_alpha()
    have = uni.get(who) or {}
    check(sorted(have) == sorted(TYPES), f"{who}: a uniform for each of {len(TYPES)}")
    seen = set()
    for t in TYPES:
        p = char_sheet(g, have.get(t, ""))
        ok = os.path.isfile(p)
        im = pygame.image.load(p).convert_alpha() if ok else None
        tag = ok and pygame.image.tostring(im, "RGBA")
        head = ok and all(_px(im, x, cy * 48 + y) == _px(base, x, cy * 48 + y)
                          for cy in range(4) for y in range(0, 26) for x in range(128))
        check(ok and im.get_size() == base.get_size() and tag != pygame.image.tostring(base, "RGBA") and tag not in seen and head,
              f"{who} {t}: {os.path.basename(p) if ok else 'missing'}")
        seen.add(tag)
print(f"##### {fails} failures")
