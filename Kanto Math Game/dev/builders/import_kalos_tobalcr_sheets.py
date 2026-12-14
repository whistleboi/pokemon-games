"""Kalos's named people (X and Y, Legends: Z-A) in the Black 2 style (Jordan 12-13): TOBALCR's DeviantArt walking sheets
(deviantart.com/tobalcr, folders "Pokemon XY" and "Pokemon ZA"), saved unedited in pokemon-games/sources/sprite_packs/tobalcr/kalos,
copied here as assets/graphics/dungeon/characters/kalos/kxz_xy_<who>.png. src/core/sprite_paths.SWAP serves each for the
fan sheet (kx_, Taiga's) the person wore, wherever it's used. Named kxz_ because they're drawn as big as the Z-A cast
(an adult about 58 px in 64 px cells: dungeon.py SET_ADULT "kxz_") - and the Z-A cast's own kxz_ sheets (Jordan 12-01) are
already tobalcr's, so they aren't copied again.

Kept as they were: Ramos, Grant, Clemont and Valerie (12-10's Black 2 style sheets by another artist). Not used: tobalcr's
Clemont with backpack, masked Dexio and Sina, Z-A's Sycamore and Korrina, Paxton, Harmony, X's Mable in Z-A (no one in our game wears them yet).

    python dev/builders/import_kalos_tobalcr_sheets.py
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(GAME, "assets", "graphics", "dungeon", "characters", "kalos")

# kxz_xy_<who> <- tobalcr file stem (after "tobalcr_"), and the old sheets it stands for
SHEETS = {
    # X and Y
    "wulfric": ("WULFRIC-EDEL-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_wulfric"]),
    "az": ("AZ-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_az"]),
    "gurkinn": ("GURKINN-CORNELIO-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_gurkinn"]),
    "olympia": ("OLYMPIA-ASTRID-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_olympia"]),
    "bryony": ("BRYONY-BEGONIA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_bryony"]),
    "celosia": ("CELOSIA-CALENDULA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_celosia"]),
    "aliana": ("ALIANA-AMAPOLA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_aliana"]),
    "mable": ("MABLE-MELIA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_mable"]),
    "lysandre": ("LYSSANDRE-LYSSON-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_lysandre"]),
    "xerosic": ("XEROSIC-XERO-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_xerosic"]),
    "flare_f": ("FEMALE-GRUNT-FLARE-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_flare_f"]),
    "drasna": ("DRASNA-DRACENA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_drasna"]),
    "malva": ("MALVA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_malva"]),
    "siebold": ("SIEBOLD-NARCISO-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_siebold"]),
    "wikstrom": ("WIKSTROM-TILEO-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_wikstrom"]),
    "diantha": ("DIANTHA-DIANTA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_diantha"]),
    "dexio": ("DEXIO-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_dexio"]),
    "sina": ("SINA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_sina"]),
    "emma": ("EMMA-MATIERE-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_emma"]),
    "viola": ("VIOLA-VIOLETA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_viola"]),
    "calem": ("CALEM-KALM-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_calem"]),
    "serena": ("SERENA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_serena"]),
    "shauna": ("SHAUNA-XANA-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_shauna"]),
    "tierno": ("TIERNO-BENIGNO-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_tierno"]),
    "trevor": ("TREVOR-TROVATO-FROM-POKEMON-XY-OVERWORLD-BW", ["kx_trevor"]),
}


def _sources():
    d = GAME
    for _ in range(8):
        cand = os.path.join(d, "sources", "sprite_packs", "tobalcr", "kalos")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    raise SystemExit("sources/sprite_packs/tobalcr/kalos not found above " + GAME)


def main():
    src = _sources()
    for who, (stem, _old) in SHEETS.items():
        shutil.copyfile(os.path.join(src, "tobalcr_%s.png" % stem), os.path.join(OUT, "kxz_xy_%s.png" % who))
    print(len(SHEETS), "sheets ->", OUT)


if __name__ == "__main__":
    main()
