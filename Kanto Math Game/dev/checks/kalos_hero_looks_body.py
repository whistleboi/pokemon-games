# Calem and Serena walk as the player, with X / Y's boutique outfits and salon hair colours (Kalos G8, 12-15;
# dev/builders/kalos_hero_outfits.py): each name Kalos uses finds its own sheet, drawn at the base sheet's size; outfits
# leave the face and hair as drawn, hair colours leave the clothes. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_hero_looks
import os
import pygame
from src.core.sprite_paths import char_sheet
from src.states.overworld.dungeon import person_scale
from src.states.overworld.dungeon import sprite_map

fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


players = sprite_map(g).get("players") or {}
check(players.get("calem") == "kx_calem.png" and players.get("serena") == "kx_serena.png" and "serena" in players.get("girls", []),
      "Calem and Serena walk as the player")
check(players.get("sd_urbain") == "kxz_urbain.png" and players.get("sd_taunie") == "kxz_taunie.png" and "sd_taunie" in players.get("girls", [])
      and all(os.path.isfile(char_sheet(g, players[w])) for w in ("sd_urbain", "sd_taunie")), "Urbain and Taunie (Z-A) walk as the player")
bases = {}
for who in ("calem", "serena"):
    base_p = char_sheet(g, f"kx_{who}.png")
    base = bases[who] = pygame.image.load(base_p)
    k = person_scale(f"kx_{who}.png", 64, 64)
    seen = set()
    for v in ("o1", "o2", "o3", "o4", "o5", "h1", "h2", "h3", "h4"):
        p = char_sheet(g, f"kx_{who}_{v}.png")
        ok = os.path.isfile(p)
        im = pygame.image.load(p) if ok else None
        diff = ok and pygame.image.tostring(im, "RGBA") != pygame.image.tostring(base, "RGBA")
        same_size = ok and im.get_size() == base.get_size() and person_scale(f"kx_{who}_{v}.png", 64, 64) == k
        # the face (skin) pixels are unchanged
        skin = (255, 214, 189)
        face = ok and all(im.get_at((x, y))[:3] == skin for x in range(64) for y in range(64) if base.get_at((x, y))[:3] == skin and base.get_at((x, y))[3])
        tag = pygame.image.tostring(im, "RGBA") if ok else None
        check(ok and diff and same_size and face and tag not in seen, f"kx_{who}_{v}: {os.path.basename(p) if ok else 'missing'}")
        seen.add(tag)
# every outfit with every hair colour: the outfit's clothes and the hair colour's hair, pixel for pixel
for who in ("calem", "serena"):
    base, bad = bases[who], []
    for o in range(1, 6):
        O = pygame.image.load(char_sheet(g, f"kx_{who}_o{o}.png"))
        for h in range(1, 5):
            p = char_sheet(g, f"kx_{who}_o{o}_h{h}.png")
            if not os.path.isfile(p):
                bad.append(f"o{o}_h{h} missing")
                continue
            C, H = pygame.image.load(p), pygame.image.load(char_sheet(g, f"kx_{who}_h{h}.png"))
            ok = all(C.get_at((x, y)) == (H.get_at((x, y)) if H.get_at((x, y)) != base.get_at((x, y)) else O.get_at((x, y)))
                     for x in range(0, 256, 1) for y in range(0, 256, 2))
            if not ok:
                bad.append(f"o{o}_h{h}")
    check(not bad, f"{who}: 20 outfit + hair sheets {bad[:4]}")
print(f"##### {fails} failures")
