"""Where a walking sheet is on disk (Sprites branch, 12-09; kanto_handoff/ROADMAP_SPRITES.md Part 3a).

Every sheet is named by its bare file name everywhere (dungeon_sprites.json, town_maps.json, the code): "b2_c10.png".
char_sheet(where, name) finds it in assets/graphics/dungeon/characters/ or in any folder under it, so sheets can be sorted into
folders (shared/, one per region) without changing a single name. Names must stay unique across those folders.

- A sheet straight in characters/ is found first, without looking further (today every sheet is there).
- Otherwise an index of the folders under characters/ (made once, remade once for each name it lacks).
- A name still not found gives the plain characters/<name> path, so a caller sees the same missing-file error as before.
- A name with a folder in it ("orre_garden/x.png") is taken as a path under characters/.

`where` is the game, its assets (anything with assets_dir), or the assets folder itself.

SWAP: an old sheet drawn again in a newer style is asked for by its old name everywhere and served the new one (char_sheet;
the overworld's person size reads swapped(name) too, so the new sheet is sized by its own set). The old sheet
is removed (Jordan 12-10: Hoenn's 50 em_<n> files, once their Gen 5 ones were in); its name stays here as the key.
"""
import os
import time

# Hoenn's people in the Black 2 style (Jordan 12-10): WesleyFG's sheets for Emerald's own (dev/builders/import_hoenn_bw_sheets.py).
# The trainer classes Emerald drew with a shared sheet get theirs in dungeon_sprites.json trainers_HOENN instead. The player's
# own Brendan and May (em_0, em_89) stay: their Bike / Surf / field-move sheets are scaled by the walking sheet's set.
_HOENN_BW = {100: "brendan", 105: "may", 6: "twins", 15: "rich_boy", 18: "pokefan_f", 21: "expert_m",
             22: "expert_f", 25: "pokefan_m", 27: "cook", 31: "camper", 32: "picnicker", 35: "youngster", 36: "bug_catcher",
             37: "psychic_m", 38: "school_kid_m", 40: "hex_maniac", 42: "swimmer_m", 43: "swimmer_f", 44: "black_belt",
             45: "beauty", 48: "gentleman", 49: "sailor", 50: "fisherman", 51: "runner_m", 54: "tuber_m", 55: "hiker",
             56: "cyclist_m", 57: "cyclist_f", 110: "cameraman", 117: "aqua_grunt_m", 118: "aqua_grunt_f", 119: "magma_grunt_m",
             120: "magma_grunt_f", 121: "sidney", 122: "phoebe", 123: "glacia", 124: "drake", 125: "roxanne", 126: "brawly",
             127: "wattson", 128: "flannery", 129: "norman", 130: "winona", 131: "liza", 132: "tate", 133: "wallace",
             134: "steven", 135: "wally", 195: "archie", 196: "maxie"}
SWAP = {f"em_{n}.png": f"g5_hoenn_{w}.png" for n, w in _HOENN_BW.items()}
SWAP["em_33.png"] = "g5_hoenn_ace_trainer_m.png"   # (Emerald's Cooltrainer M: a Gen 5 page Jordan found, 12-10)
# Kanto's people in the Black 2 style (Jordan 12-10): RegentOfRaios's sheets (dev/builders/import_kanto_regent_sheets.py), for
# FireRed's, SoulSilver's and Pokemon Journeys' sheets of the same person, wherever they stand (Kanto, Sevii, Johto).
# SoulSilver's shared Rocket Executive sheet (hg_rkanbum: Archer, Proton, Petrel) isn't swapped: they're by name in
# dungeon_sprites.json trainers_JOHTO. The Orange Islands' own (oi_) stay.
SWAP.update({
    "fr_72.png": "g5_kanto_blue.png", "fr_74.png": "g5_kanto_lance.png", "hg_wataru.png": "g5_kanto_lance.png",
    "fr_75.png": "g5_kanto_agatha.png", "fr_77.png": "g5_kanto_lorelei.png", "fr_79.png": "g5_kanto_bruno.png",
    "hg_gsbigfour3.png": "g5_kanto_bruno.png", "fr_87.png": "g5_kanto_giovanni.png", "trchar031.png": "g5_kanto_giovanni.png",
    "hg_rkanbuw.png": "g5_kanto_ariana.png", "trchar029.png": "g5_kanto_ariana.png", "trchar030.png": "g5_kanto_archer.png",
    "trchar027.png": "g5_kanto_proton.png",
    "fr_80.png": "g5_kantohd_brock.png", "fr_81.png": "g5_kantohd_misty.png", "fr_82.png": "g5_kantohd_surge.png",
    "fr_83.png": "g5_kantohd_erika.png", "fr_85.png": "g5_kantohd_sabrina.png", "fr_86.png": "g5_kantohd_blaine.png"})
# Alola's named people in the Black 2 style (Jordan 12-10, RegentOfRaios): for the fan sheets they wore before.
SWAP.update({"al_%s.png" % w: "g5_alola_%s.png" % w for w in ("acerola", "mina", "ilima", "kahili", "wicke", "lusamine")})
# Kalos's in the Black 2 style (Jordan 12-10): Gen 5 versions of the fan sheets (kx_) they wore, wherever they're used.
SWAP.update({"kx_%s.png" % w: "g5_kalos_%s.png" % w for w in (
    "breeder_m", "waitress", "ramos", "breeder_f", "backpacker", "ranger_m", "ranger_f", "swimmer_f", "furisode_1",
    "valerie", "clemont", "grant", "swimmer_m")})
# Kalos's X / Y people in the Black 2 style (Jordan 12-13): TOBALCR's sheets for Taiga's they wore
# (dev/builders/import_kalos_tobalcr_sheets.py; kxz_ size - the Z-A cast's own kxz_ sheets are already tobalcr's).
SWAP.update({"kx_%s.png" % w: "kxz_xy_%s.png" % w for w in (
    "wulfric", "az", "gurkinn", "olympia", "bryony", "celosia", "aliana", "mable", "lysandre", "xerosic", "flare_f",
    "drasna", "malva", "siebold", "wikstrom", "diantha", "dexio", "sina", "emma", "viola", "calem", "serena",
    "shauna", "tierno", "trevor")})
# Calem's and Serena's outfits and hair colours (Kalos G8, 12-15: dev/builders/kalos_hero_outfits.py), by the names Kalos uses.
SWAP.update({"kx_%s_%s.png" % (w, v): "kxz_xy_%s_%s.png" % (w, v) for w in ("calem", "serena")
             for v in ("o1", "o2", "o3", "o4", "o5", "h1", "h2", "h3", "h4")
             + tuple("o%d_h%d" % (o, h) for o in range(1, 6) for h in range(1, 5))})


def swapped(name):
    """The sheet served for `name` (SWAP), else `name` itself."""
    return SWAP.get(str(name), name)

_INDEX = {}   # characters folder -> {name: full path}
_SCANNED = {}   # (characters folder -> when it was last walked)
RESCAN_S = 600.0   # (a sheet added while the game runs: the dev tools)
_MISSED = set()   # (root, name) already looked for after a rescan: not rescanned again


def char_dir(where):
    """The characters folder for the game, its assets, or an assets folder."""
    assets = getattr(where, "assets", where)
    assets = getattr(assets, "assets_dir", assets)
    return os.path.join(assets if isinstance(assets, str) and assets else "assets", "graphics", "dungeon", "characters")


def _scan(root):
    found = {}
    for here, dirs, files in os.walk(root):
        if here == root:
            continue   # (the sheets straight in characters/ are found by the fast path)
        dirs.sort()
        for f in files:
            found.setdefault(f, os.path.join(here, f))
    _INDEX[root] = found
    _SCANNED[root] = time.monotonic()
    return found


def scan_ahead(where):
    """The characters folder's index made on a worker thread before a town first needs it (12-18, "cut pauses")."""
    root = char_dir(where)
    if root not in _INDEX:
        _scan(root)


def char_sheet(where, name):
    """The full path of the walking sheet `name` (see the module's note)."""
    root = char_dir(where)
    name = str(swapped(name))
    flat = os.path.join(root, *name.replace("\\", "/").split("/"))
    if "/" in name or "\\" in name or os.path.exists(flat):
        return flat
    idx = _INDEX.get(root)
    if idx is None or (name not in idx and (root, name) not in _MISSED
                       and time.monotonic() - _SCANNED.get(root, 0.0) > RESCAN_S):   # (12-18, Jordan "cut pauses": a folder
        idx = _scan(root)                                                         #  walk for each missing name, at most every RESCAN_S)
        if name not in idx:
            _MISSED.add((root, name))
    return idx.get(name, flat)


def in_chars(where, path):
    """True if `path` is a sheet in the characters folder or a folder under it."""
    root = os.path.abspath(char_dir(where))
    return os.path.abspath(path).startswith(root + os.sep)


def char_at(folder, name):
    """os.path.join(folder, name), except when `folder` is a characters folder: then the sheet wherever it is under it
    (char_sheet). For the dev builders and checks, which kept a characters-folder variable: reading or rewriting a sheet
    finds it where it is; a new sheet is written straight in characters/ (Sprites branch, 12-09)."""
    full = os.path.abspath(folder)
    if os.path.normcase(full).endswith(os.path.normcase(os.path.join("graphics", "dungeon", "characters"))):
        return char_sheet(os.path.dirname(os.path.dirname(os.path.dirname(full))), name)   # (assets/graphics/dungeon/characters)
    return os.path.join(folder, name)
