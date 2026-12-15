# Cosplay Pikachu's six costumes (Hoenn forms 2260-2265, 12-14): each has its own battle picture, front and back,
# normal and shiny (dev/builders/import_cosplay_pikachu.py), found by id and by species + form. Glue after harness_head.py:
#   bash dev/checks/run.sh cosplay_pics
import os
import pygame

fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


a = g.assets
base = pygame.image.tostring(a.get_pokemon_image(25, "normal", False), "RGBA")
seen = set()
for fid, form in ((2260, "rock_star"), (2261, "belle"), (2262, "pop_star"), (2263, "phd"), (2264, "libre"), (2265, "cosplay")):
    for sh in (False, True):
        by_id = pygame.image.tostring(a.get_pokemon_image(fid, "normal", sh), "RGBA")
        by_form = pygame.image.tostring(a.get_pokemon_image(25, form, sh), "RGBA")
        check(by_id == by_form and by_id != base and by_id not in seen, f"{fid} {form} shiny={sh}: its own picture")
        seen.add(by_id)
    for sub in ("back", os.path.join("back", "shiny")):
        check(os.path.isfile(os.path.join(a.pokemon_sprites_dir, sub, f"{fid}.png")), f"{fid} {sub}")
print(f"##### {fails} failures")
