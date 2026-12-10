r"""Legends: Z-A's Megas, the rest (11-30; import_za_megas.py added their forms, stats and stones on 11-06):
- each Mega's own ability -> mega_forms.json "ability" (forms.apply_form switches to it while Mega Evolved). Checked on
  Bulbapedia's species pages (abilitym / Floette's abilityold) and PokeAPI; Mega Zygarde's is given nowhere yet: left out.
- battle sprites (front, back, shiny) from Pokemon Orre 2.1.1 (fan game, sources\orre): <SPECIES>_1.png, 192 -> 96 like
  the other Megas -> assets/graphics/sprites/pokemon/mega/[back/][shiny/]<dex>_mega.png. Only 8 of the 26 have one there.

    python dev/builders/za_mega_extras.py
"""
import json
import os
import pygame

ABILITY = {36: "MAGICBOUNCE", 71: "INNARDSOUT", 121: "HUGEPOWER", 149: "MULTISCALE", 154: "MEGASOL", 160: "DRAGONIZE",
           227: "STALWART", 478: "SNOWWARNING", 500: "MOLDBREAKER", 530: "PIERCINGDRILL", 545: "SHELLARMOR",
           560: "INTIMIDATE", 604: "EELEVATE", 609: "INFILTRATOR", 652: "BULLETPROOF", 655: "LEVITATE", 658: "PROTEAN",
           668: "FIREMANE", 670: "FAIRYAURA", 687: "CONTRARY", 689: "TOUGHCLAWS", 691: "REGENERATOR", 701: "NOGUARD",
           780: "BERSERK", 870: "DEFIANT"}   # (718 Mega Zygarde: unconfirmed, left out)
ORRE = os.path.join("..", "..", "..", "..", "..", "sources", "orre", "Pokemon_Orre_2.1.1", "Pokemon_Orre_2.1.1_reupload",
                    "Graphics", "Pokemon")
SPRITES = {36: "CLEFABLE", 71: "VICTREEBEL", 121: "STARMIE", 149: "DRAGONITE", 154: "MEGANIUM", 160: "FERALIGATR",
           227: "SKARMORY", 478: "FROSLASS"}
OUT = os.path.join("assets", "graphics", "sprites", "pokemon", "mega")


def main():
    path = os.path.join("assets", "data", "mega_forms.json")
    raw = open(path, encoding="utf-8", newline="").read()
    forms = json.loads(raw)
    for pid, ab in ABILITY.items():
        for e in forms[str(pid)]:
            if e.get("source") == "Legends: Z-A":
                e["ability"] = ab
    text = json.dumps(forms, indent=1, ensure_ascii=False)
    if "\r\n" in raw:
        text = text.replace("\n", "\r\n")
    open(path, "w", encoding="utf-8", newline="").write(text + ("\r\n" if raw.endswith("\r\n") else ""))
    root = os.environ.get("ORRE_POKEMON", ORRE)
    for pid, name in SPRITES.items():
        for src, dst in (("Front", ""), ("Front shiny", "shiny"), ("Back", "back"), ("Back shiny", os.path.join("back", "shiny"))):
            img = pygame.image.load(os.path.join(root, src, f"{name}_1.png"))
            out = pygame.transform.scale(img.convert(32, pygame.SRCALPHA) if img.get_bitsize() < 24 else img, (96, 96))
            os.makedirs(os.path.join(OUT, dst), exist_ok=True)
            pygame.image.save(out, os.path.join(OUT, dst, f"{pid}_mega.png"))
    print(len(ABILITY), "abilities,", len(SPRITES), "sprites")


if __name__ == "__main__":
    main()
