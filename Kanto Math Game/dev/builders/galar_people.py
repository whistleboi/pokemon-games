"""Galar's people (ROADMAP_GALAR pilot, 12-06): fan-made 2D walking sheets for the live 3D Galar, as Hisui. Writes
assets/dungeon/characters/gl_<name>.png: Essentials 4 x 4 sheets of 64 px cells, an adult about 54 px tall (Hisui's
size: the engine sizes gl_ people by SET_ADULT ("gl_", 54)).

Sources (credited in CREDITS.md): Zender1752's DeviantArt Sword / Shield overworld sheets saved by Jordan in
pokemon-games/sources/galar ("free use, credit appreciated"), cut by hisui_people.zender (big 3 x 4 grid on a flat colour).
Bea's JPEG (269 x 417) is laid out differently - the cutter misreads it: cut by hand for batch 6.
The trainer-class PNGs there (trCafemaster ...) are added when a batch needs them. Who still needs a sheet:
kanto_handoff/galar_check/PEOPLE_LOOKS.md (Jordan gathers; stand-ins until close).

    python dev/builders/galar_people.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import alola_people as ap    # noqa: E402
import hisui_people as hp    # noqa: E402  (the Zender cutter, 54 px adults)

ZENDER = {
    "victor": "pokemon_sword_shield_male_mc_overworld_sprite_by_zender1752_ddfgneo-fullview.jpg",
    "gloria": "pokemon_sword_shield_female_mc_overworld_sprite_by_zender1752_dd0xauu-fullview.jpg",
    "hop": "pokemon_sword_shield_hop_overworld_sprite_by_zender1752_ddfyhnz-fullview.jpg",
    "leon": "poekmon_sw_sh_leon_overworld_sprite_commission__by_zender1752_df8qnn0-fullview.jpg",
    "sonia": "pokemon_sword_shield_sonia_overworld_sprite_by_zender1752_ddf8w6c-fullview.jpg",
    "sonia_prof": "pokemon_swsh_sonia_pofessor_overworld_sprite_by_zender1752_de7ulnr-fullview.jpg",
    "marnie": "pokemon_sword_shield_marnie_overworld_sprite_by_zender1752_ddl0zk0-fullview.jpg",
    "nessa": "pokemon_swsh_nessa_overworld_sprite_by_zender1752_ddw2cts-fullview.jpg",
    "klara": "pokemon_sword_shield_klara_overworld_sprite_by_zender1752_de60ezk-fullview.jpg",
    "rose": "pokemon_swsh_chairman_rose_overworld_sprite_by_zender1752_ddyn5o3-fullview.jpg",
    "oleana": "pokemon_swsh_oleana_overworld_sprite_by_zender1752_ddyq9d4-fullview.jpg",
    "lass": "pokemon_sword_shield_lass_tranier_overworld_sprite_by_zender1752_dd110v0-fullview.jpg",
}


def main():
    src = os.path.join(os.path.dirname(ap._sources()), "galar")
    out = os.path.join(GAME, "assets", "dungeon", "characters")
    bad = []
    for name, f in ZENDER.items():
        try:
            hp.zender(os.path.join(src, f), os.path.join(out, "gl_%s.png" % name))
        except (ValueError, FileNotFoundError) as e:
            bad.append("%s: %s" % (name, e))
    print("wrote %d gl_ sheets%s" % (len(ZENDER) - len(bad), ("; failed: " + "; ".join(bad)) if bad else ""))


if __name__ == "__main__":
    main()
