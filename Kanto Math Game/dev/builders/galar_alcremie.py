"""Alcremie's 63 looks (Galar G8, 12-15): FORM_MAP 8101-8162 in galar_area_data.json and their art.

Form n = cream * 7 + sweet (src/world/galar_sweets.py's CREAMS / SWEETS, Essentials' own order - Everlasting X Devastating
Y's PBS/Gen 8/pokemon_forms.txt [ALCREMIE,n]); n = 0 is plain Alcremie (869). Art from Everlasting X Devastating Y (our
869 follower is that game's file already): EBDX/Battlers Front / Back / FrontShiny / BackShiny -> sprites/pokemon/<id>.png,
back/, shiny/, back/shiny/ and shiny/back/; Pokemon/Icons (+ shiny) -> sprites/icons/; Characters/Followers (+ shiny) ->
dungeon/followers/. Run again: it replaces its own entries and files.

    python -I dev/builders/galar_alcremie.py
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
_EX = os.path.join("kalos", "(Beta v1.5) Pokemon Everlasting X Devastating Y", "(Beta v1.5) Pokemon Everlasting X Devastating Y",
                   "Graphics")
SRC, _up = "", GAME
for _ in range(8):   # (pokemon-games/sources, from the main checkout or a worktree inside it)
    _up = os.path.dirname(_up)
    if os.path.isdir(os.path.join(_up, "sources", _EX)):
        SRC = os.path.join(_up, "sources", _EX)
        break
AREA = os.path.join(GAME, "assets", "data", "galar_area_data.json")
G = os.path.join(GAME, "assets", "graphics")
CREAMS = ["VANILLA_CREAM", "RUBY_CREAM", "MATCHA_CREAM", "MINT_CREAM", "LEMON_CREAM", "SALTED_CREAM", "RUBY_SWIRL",
          "CARAMEL_SWIRL", "RAINBOW_SWIRL"]
SWEETS = ["STRAWBERRY", "BERRY", "LOVE", "STAR", "CLOVER", "FLOWER", "RIBBON"]
COPY = [("EBDX/Battlers/Front", "sprites/pokemon"), ("EBDX/Battlers/Back", "sprites/pokemon/back"),
        ("EBDX/Battlers/FrontShiny", "sprites/pokemon/shiny"), ("EBDX/Battlers/BackShiny", "sprites/pokemon/back/shiny"),
        ("EBDX/Battlers/BackShiny", "sprites/pokemon/shiny/back"), ("Pokemon/Icons", "sprites/icons"),
        ("Pokemon/Icons shiny", "sprites/icons/shiny"), ("Characters/Followers", "dungeon/followers"),
        ("Characters/Followers shiny", "dungeon/followers/shiny")]


def entries():
    out = {}
    for n in range(1, 63):
        c, s = divmod(n, 7)
        name = "Alcremie - %s, %s Sweet" % (CREAMS[c].replace("_", " ").title(), SWEETS[s].title())
        out[str(8100 + n)] = {"id": 869, "form": "%s_%s" % (CREAMS[c].lower(), SWEETS[s].lower()), "name": name,
                              "plain": True}
    return out


def write_form_map():
    raw = open(AREA, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.replace("\r\n", "\n").split("\n")
    a = next(i for i, s in enumerate(lines) if s.strip() == '"FORM_MAP": {')
    e = next(i for i in range(a, len(lines)) if lines[i].strip() in ("},", "}"))
    keep = [s for s in lines[a + 1:e] if not s.strip().startswith('"81')]
    keep = [s.rstrip(",") for s in keep]
    new = keep + ['    "%s": %s' % (k, json.dumps(v, ensure_ascii=False)) for k, v in entries().items()]
    lines[a + 1:e] = [s + ("," if i < len(new) - 1 else "") for i, s in enumerate(new)]
    out = "\n".join(lines)
    json.loads(out)
    open(AREA, "w", encoding="utf-8", newline="").write(out.replace("\n", nl))


def copy_art():
    n_files = 0
    for sub, dest in COPY:
        d = os.path.join(G, dest)
        if not os.path.isdir(d):
            continue
        for n in range(1, 63):
            src = os.path.join(SRC, sub, "ALCREMIE_%d.png" % n)
            if os.path.exists(src):
                shutil.copyfile(src, os.path.join(d, "%d.png" % (8100 + n)))
                n_files += 1
    return n_files


if __name__ == "__main__":
    if not os.path.isdir(SRC):
        sys.exit("Everlasting X's Graphics not found: " + SRC)
    write_form_map()
    print("FORM_MAP: 62 Alcremie looks (8101-8162); %d art files copied" % copy_art())
