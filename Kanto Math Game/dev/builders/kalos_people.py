"""Kalos's people (Jordan 11-29: fan-made 2D sprites standing in Pokemon X's 3D towns): copies the walking sheets Jordan
saved in pokemon-games/sources/kalos into assets/dungeon/characters as kx_<name>.png. All are Essentials 4 x 4 sheets of
64 px cells (rows down, left, right, up), an adult about 48 px tall.

Sources (credited in CREDITS.md): Taiga's Trainer Collection (X/Y) 1.0 (Eevee Expo resource 1125; sources/kalos/taiga/XY),
wergan's DeviantArt "Kalos" gallery (sources/kalos/wergan). A person X uses but no source has yet is listed in MISSING
(and stands in the game as the sheet named there till one is found).

    python dev/builders/kalos_people.py
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))


def _sources():
    d = GAME
    for _ in range(8):
        cand = os.path.join(d, "sources", "kalos")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    raise SystemExit("sources/kalos not found above " + GAME)


# kx name -> (source folder under sources/kalos, file)
SHEETS = {
    "shauna": ("taiga/XY", "trRivalShauna.png"), "tierno": ("taiga/XY", "trRivalTierno.png"),
    "trevor": ("taiga/XY", "trRivalTrevor.png"), "calem": ("taiga/XY", "trPlayerCalem.png"),
    "serena": ("taiga/XY", "trPlayerSerena.png"), "youngster": ("taiga/XY", "trYoungster.png"),
    "lass": ("taiga/XY", "trLass.png"), "clerk": ("taiga/XY", "NPCClerk.png"), "woman": ("taiga/XY", "NPCWoman.png"),
    "woman_1": ("taiga/XY", "NPCWoman_1.png"), "man": ("taiga/XY", "NPCMan.png"), "man_1": ("taiga/XY", "NPCMan_1.png"),
    "man_2": ("taiga/XY", "NPCMan_2.png"), "gardener": ("taiga/XY", "trGardener.png"),
    "schoolboy": ("taiga/XY", "NPCSchoolBoy.png"), "schoolgirl": ("taiga/XY", "NPCSchoolgirl.png"),
    "teenager": ("taiga/XY", "NPCTeenager.png"), "preschooler": ("taiga/XY", "NPCPreeschooler.png"),
    "backpacker": ("taiga/XY", "NPCBackpacker.png"), "stylist": ("taiga/XY", "NPCStylist.png"),
    "pokefan_f": ("taiga/XY", "trPokefan_F.png"),
}

# Who X has that no saved source draws yet (11-29), and the stand-in used meanwhile (Jordan: "let me know")
MISSING = {}   # (11-29: Mom is pm_mom.png, the player's Mom in every region - Jordan; not one of these)


def main():
    src = _sources()
    out = os.path.join(GAME, "assets", "dungeon", "characters")
    for name, (folder, f) in SHEETS.items():
        shutil.copyfile(os.path.join(src, folder, f), os.path.join(out, "kx_%s.png" % name))
    for name, (_who, stand_in) in MISSING.items():
        shutil.copyfile(os.path.join(out, "kx_%s.png" % stand_in), os.path.join(out, "kx_%s.png" % name))
    print("wrote %d sheets (%d stand-ins: %s)" % (len(SHEETS) + len(MISSING), len(MISSING), ", ".join(w for w, _ in MISSING.values())))


if __name__ == "__main__":
    main()
